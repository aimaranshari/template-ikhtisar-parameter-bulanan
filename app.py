"""Generator video "Ikhtisar Parameter Iklim" (BBMKG Wilayah IV) - antarmuka Streamlit."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import streamlit as st

from core import BULAN, PARAM_DEFS, URUTAN, ROOT, build_data, load_lokasi, save_lokasi, latlon_to_xy, peta_meta

st.set_page_config(page_title="Ikhtisar Parameter Iklim · Generator Video", page_icon="🎞️", layout="wide")

DATA_DIR = ROOT / "data"
TMP = ROOT / "output" / "_tmp"
TMP.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------ util
def bulan_tersedia() -> list[str]:
    return sorted([p.name for p in DATA_DIR.iterdir() if p.is_dir() and (p / "data.json").exists()], reverse=True)


def load_month(folder: str) -> dict:
    return json.loads((DATA_DIR / folder / "data.json").read_text(encoding="utf-8"))


def angka(v: float):
    return int(v) if float(v).is_integer() else float(v)


def nama_file(raw: dict) -> str:
    wil = re.sub(r"[^A-Za-z0-9]+", "_", raw.get("wilayah", "Wilayah")).strip("_").title()
    return f"Ikhtisar_Parameter_Iklim_{wil}_{BULAN[raw['periode']['bulan'] - 1]}_{raw['periode']['tahun']}.mp4"


# ------------------------------------------------------------------ sidebar: pilih bulan
months = bulan_tersedia()
st.sidebar.title("🎞️ Ikhtisar Parameter Iklim")
st.sidebar.caption("Generator video bulanan · BBMKG Wilayah IV")
pilihan = st.sidebar.selectbox("Data bulan", ["➕ Bulan baru"] + months, index=1 if months else 0)

if pilihan == "➕ Bulan baru":
    today = date.today()
    c1, c2 = st.sidebar.columns(2)
    tahun = c1.number_input("Tahun", 2024, 2100, today.year)
    bulan_no = c2.selectbox("Bulan", range(1, 13), index=today.month - 1, format_func=lambda i: BULAN[i - 1])
    folder = f"{int(tahun)}-{bulan_no:02d}"
    base = load_month(months[0]) if months else None  # salin dari bulan terakhir sebagai titik awal
    raw0 = json.loads(json.dumps(base)) if base else {"periode": {}, "parameter": []}
    raw0["periode"] = {"bulan": bulan_no, "tahun": int(tahun)}
    if base:
        st.sidebar.info(f"Nilai awal disalin dari {months[0]}. Ubah sesuai data bulan ini.")
else:
    folder = pilihan
    raw0 = load_month(folder)

lokasi_db = load_lokasi()
lok_ids = list(lokasi_db)
lok_label = lambda i: f"{lokasi_db[i]['nama']} · {lokasi_db[i]['provinsi']}"  # noqa: E731
info_path_saved = DATA_DIR / folder / "infografis.png"

tab_data, tab_prev, tab_render, tab_lok, tab_gh = st.tabs(
    ["1 · Data bulanan", "2 · Pratinjau", "3 · Render video", "4 · Lokasi", "5 · GitHub & panduan"])

# ------------------------------------------------------------------ 1. data
with tab_data:
    st.subheader(f"Data {BULAN[raw0['periode']['bulan'] - 1]} {raw0['periode']['tahun']}  ·  folder `data/{folder}`")
    ent = {p["id"]: p for p in raw0.get("parameter", [])}
    with st.form(f"form_{folder}"):
        a, b = st.columns(2)
        wilayah = a.text_input("Wilayah", raw0.get("wilayah", "SULAWESI - MALUKU"))
        sumber = b.text_area("Sumber data (satu baris per teks)", "\n".join(raw0.get("sumber", [
            "Sumber data: bmkgsatu.bmkg.go.id", "Data monitoring tanggal …"])), height=80)
        t1, t2 = st.columns(2)
        tag = raw0.get("tagline_peta", ["DARI SULAWESI HINGGA MALUKU", "MENYUSURI 5 CATATAN EKSTREM"])
        tag1 = t1.text_input("Teks bawah peta, baris 1", tag[0])
        tag2 = t2.text_input("Teks bawah peta, baris 2", tag[1])

        st.markdown("##### Lima catatan ekstrem")
        rows = {}
        for pid in URUTAN:
            d, e = PARAM_DEFS[pid], ent.get(pid, {})
            with st.expander(f"{d['label']}  ({d['unit']})", expanded=True):
                c1, c2, c3 = st.columns([1, 2, 3])
                nilai = c1.number_input("Nilai", value=float(e.get("nilai", 0)), step=0.1, format="%g", key=f"{folder}_{pid}_v")
                tgl = c2.text_input("Tanggal", e.get("tanggal", ""), key=f"{folder}_{pid}_t")
                idx = lok_ids.index(e["lokasi_id"]) if e.get("lokasi_id") in lok_ids else 0
                lid = c3.selectbox("Lokasi (daftar di tab Lokasi)", lok_ids, index=idx, format_func=lok_label, key=f"{folder}_{pid}_l")
                teks = st.text_input("Teks lokasi di kartu (kosongkan = otomatis)", e.get("lokasi", ""), key=f"{folder}_{pid}_o",
                                     placeholder=f"{lokasi_db[lid]['nama']}, {lokasi_db[lid]['provinsi']}")
                rows[pid] = dict(id=pid, nilai=angka(nilai), tanggal=tgl, lokasi_id=lid, **({"lokasi": teks} if teks.strip() else {}))
        up = st.file_uploader("Infografis bulan ini (PNG/JPG, opsional)", type=["png", "jpg", "jpeg"], key=f"{folder}_up")
        with st.expander("Teks penutup & footer"):
            pn = raw0.get("penutup", {})
            from core import PENUTUP_DEFAULT
            pen = {k: st.text_input(k, pn.get(k, v), key=f"{folder}_pen_{k}") for k, v in PENUTUP_DEFAULT.items()}
        simpan = st.form_submit_button("💾 Simpan data bulan ini", type="primary")

    raw = dict(raw0)
    raw.update(wilayah=wilayah, sumber=[s for s in sumber.splitlines() if s.strip()], tagline_peta=[tag1, tag2],
               parameter=[rows[p] for p in URUTAN], penutup=pen)
    if up is not None:
        (TMP / f"info_{folder}.png").write_bytes(up.getvalue())
        st.session_state[f"info_{folder}"] = str(TMP / f"info_{folder}.png")
    info_now = st.session_state.get(f"info_{folder}") or (str(info_path_saved) if info_path_saved.exists() else None)

    if simpan:
        (DATA_DIR / folder).mkdir(parents=True, exist_ok=True)
        (DATA_DIR / folder / "data.json").write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")
        if up is not None:
            info_path_saved.write_bytes(up.getvalue())
            info_now = str(info_path_saved)
        st.session_state[f"raw_{folder}"] = raw
        st.success(f"Tersimpan di data/{folder}/data.json. Lanjut ke tab Pratinjau.")
    st.session_state[f"raw_{folder}"] = raw
    st.session_state["cur"] = (folder, raw, info_now)

# ------------------------------------------------------------------ 2. pratinjau
with tab_prev:
    folder_c, raw_c, info_c = st.session_state.get("cur", (folder, raw0, None))
    st.write("Cuplikan gambar dari tiap adegan, supaya angka dan lokasi bisa dicek sebelum render penuh (±10 detik).")
    if st.button("🖼️ Buat cuplikan", type="primary"):
        from render import render_stills, schedule
        try:
            data = build_data(raw_c, info_c, lokasi_db)
            with st.spinner("Membuat cuplikan…"):
                S = schedule(data)["S"]
                times = [("Judul", S["title"][0] + 2.0)]
                if S["info"][1] > S["info"][0]:
                    times.append(("Infografis", S["info"][0] + 2.0))
                times.append(("Lima titik", S["titik"][1] - 1.0))
                times += [(PARAM_DEFS[p]["label"], S["p"][i][0] + 4.2) for i, p in enumerate(URUTAN)]
                times += [("Rangkuman", S["rang"][0] + 5.5), ("Penutup", S["outro"][0] + 5.0)]
                paths = render_stills(data, [t for _, t in times], TMP / "stills", scale=0.4)
            cols = st.columns(4)
            for i, ((lab, _), p) in enumerate(zip(times, paths)):
                cols[i % 4].image(str(p), caption=lab, width="stretch")
        except Exception as ex:  # tampilkan pesan yang bisa ditindaklanjuti
            st.error(f"Gagal membuat cuplikan: {ex}")

# ------------------------------------------------------------------ 3. render
with tab_render:
    folder_c, raw_c, info_c = st.session_state.get("cur", (folder, raw0, None))
    c1, c2, c3 = st.columns(3)
    kualitas = c1.radio("Kualitas", ["Pratinjau 540×960", "HD 720×1280", "Penuh 1080×1920"], index=1)
    workers = c2.slider("Proses paralel", 1, 4, 2, help="Lebih banyak = lebih cepat bila CPU cukup.")
    musik = c3.checkbox("Pakai musik latar", True)
    lebar = {"Pratinjau 540×960": 540, "HD 720×1280": 720, "Penuh 1080×1920": 1080}[kualitas]
    st.caption("Perkiraan waktu: 540p ±4 menit, 720p ±6 menit, 1080p ±10+ menit (tergantung CPU). Untuk 1080p di Streamlit Cloud, "
               "lebih nyaman memakai GitHub Actions (lihat tab GitHub).")
    if st.button("🎬 Render video", type="primary"):
        from render import render_video
        try:
            data = build_data(raw_c, info_c, lokasi_db)
            bar = st.progress(0.0, text="Menyiapkan…")
            out = ROOT / "output" / nama_file(raw_c)
            render_video(data, out, lebar, workers, musik, progress=lambda f, s: bar.progress(min(f, 1.0), text=s))
            bar.empty()
            st.session_state["video"] = str(out)
        except Exception as ex:
            st.error(f"Render gagal: {ex}")
    v = st.session_state.get("video")
    if v and Path(v).exists():
        st.success(f"Selesai: {Path(v).name}")
        st.video(v)
        st.download_button("⬇️ Unduh MP4", Path(v).read_bytes(), file_name=Path(v).name, mime="video/mp4")

# ------------------------------------------------------------------ 4. lokasi
with tab_lok:
    st.write("Daftar lokasi untuk pin di peta. Posisi dihitung dari lat/lon (perkiraan ±25 km) atau diklik langsung di peta.")
    meta = peta_meta()
    from PIL import Image, ImageDraw
    src = Image.open(ROOT / "tools/peta_asli.png").convert("RGB")
    scale = 900 / src.width
    img = src.resize((900, int(src.height * scale)))
    ed = st.selectbox("Ubah lokasi yang ada, atau pilih 'baru'", ["(baru)"] + lok_ids, format_func=lambda i: i if i == "(baru)" else lok_label(i))
    cur = lokasi_db.get(ed, {"id": "", "nama": "", "provinsi": "", "lat": 0.0, "lon": 120.0})
    a, b = st.columns(2)
    nama = a.text_input("Nama (mis. Kab. Poso)", cur["nama"], key=f"ln_{ed}")
    prov = b.text_input("Provinsi", cur["provinsi"], key=f"lp_{ed}")
    c1, c2, c3 = st.columns(3)
    lat = c1.number_input("Lintang (negatif = selatan)", value=float(cur["lat"]), format="%.4f", key=f"la_{ed}")
    lon = c2.number_input("Bujur", value=float(cur["lon"]), format="%.4f", key=f"lo_{ed}")
    pend = c3.text_input("Label pendek di peta 5 titik", cur.get("pendek", ""), key=f"lq_{ed}")
    klik = st.session_state.get(f"klik_{ed}")
    if klik:
        px, py = klik
    elif "x" in cur:
        px, py = cur["x"] * meta["w"], cur["y"] * meta["h"]
    else:
        px, py = latlon_to_xy(lat, lon, meta)
    dr = ImageDraw.Draw(img)
    for l in lokasi_db.values():  # semua lokasi sebagai titik kecil
        from core import lokasi_xy
        x, y = lokasi_xy(l, meta)
        dr.ellipse((x * scale - 4, y * scale - 4, x * scale + 4, y * scale + 4), fill=(40, 90, 220))
    dr.ellipse((px * scale - 10, py * scale - 10, px * scale + 10, py * scale + 10), outline=(230, 20, 20), width=4)
    try:
        from streamlit_image_coordinates import streamlit_image_coordinates
        st.caption("Klik di peta untuk menggeser posisi pin lokasi ini.")
        res = streamlit_image_coordinates(img, key=f"img_{ed}")
        if res and (res["x"], res["y"]) != st.session_state.get(f"last_{ed}"):
            st.session_state[f"last_{ed}"] = (res["x"], res["y"])
            st.session_state[f"klik_{ed}"] = (res["x"] / scale, res["y"] / scale)
            st.rerun()
    except ImportError:
        st.image(img)
    if st.button("💾 Simpan lokasi"):
        if not nama.strip():
            st.warning("Nama lokasi wajib diisi.")
        else:
            lid = ed if ed != "(baru)" else re.sub(r"[^a-z0-9]+", "_", nama.lower()).strip("_")
            item = dict(id=lid, nama=nama.strip(), provinsi=prov.strip(), lat=lat, lon=lon)
            if pend.strip():
                item["pendek"] = pend.strip().upper()
            if klik:
                item["x"], item["y"] = round(klik[0] / meta["w"], 4), round(klik[1] / meta["h"], 4)
            elif "x" in cur:
                item["x"], item["y"] = cur["x"], cur["y"]
            lokasi_db[lid] = item
            save_lokasi(lokasi_db)
            st.success(f"Lokasi '{nama}' tersimpan. Muat ulang halaman agar muncul di daftar data bulanan.")

# ------------------------------------------------------------------ 5. github
with tab_gh:
    st.markdown("""
**Alur kerja bulanan**
1. Isi tab **Data bulanan** lalu **Simpan** (atau edit `data/AAAA-BB/data.json` langsung di GitHub).
2. Unggah ke repo: tombol di bawah (butuh *secrets*), atau `git add data && git commit && git push`.
3. Streamlit Cloud otomatis memuat ulang aplikasi dari repo. GitHub Actions bisa merender video otomatis (`.github/workflows/render.yml`).
""")
    folder_c, raw_c, info_c = st.session_state.get("cur", (folder, raw0, None))
    try:
        ok = "GITHUB_TOKEN" in st.secrets and "GITHUB_REPO" in st.secrets
    except Exception:
        ok = False
    if not ok:
        st.info("Tombol unggah aktif setelah `GITHUB_TOKEN` dan `GITHUB_REPO` diisi di Secrets (lihat README).")
    if st.button("⬆️ Simpan data bulan ini ke GitHub", disabled=not ok):
        from github_sync import push_month
        files = {"data.json": json.dumps(raw_c, indent=1, ensure_ascii=False).encode()}
        if info_c and Path(info_c).exists():
            files["infografis.png"] = Path(info_c).read_bytes()
        files["data/lokasi.json"] = (ROOT / "data/lokasi.json").read_bytes()
        try:
            urls = push_month(folder_c, files, st.secrets)
            st.success("Terkirim ke GitHub:")
            for u in urls:
                st.write(u)
        except Exception as ex:
            st.error(f"Gagal mengirim ke GitHub: {ex}")
