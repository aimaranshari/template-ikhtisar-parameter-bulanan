"""Logika data: mengubah data bulanan (JSON) menjadi objek yang dibaca template animasi."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
         "September", "Oktober", "November", "Desember"]

# Urutan parameter di video, ikon, warna, skala bar, dan teks caption.
# Ubah di sini bila ingin mengganti urutan/warna/teks untuk semua bulan.
PARAM_DEFS = {
    "suhu_min": dict(
        label="Suhu Minimum Terendah", judul=["Suhu Minimum", "Terendah"], unit="°C", skala=[10, 40],
        skala_label=["10°C", "40°C"], caption=("SUHU MINIMUM TERENDAH", "TERCATAT {v}°C"), ikon="suhu_min.png",
        warna=dict(border="#3db8ff", angka="#0a84c6", aksen="#38bdf8")),
    "hujan": dict(
        label="Curah Hujan Harian Tertinggi", judul=["Curah Hujan", "Harian Tertinggi"], unit="mm", skala=[0, 300],
        skala_label=["0", "300 mm"], caption=("CURAH HUJAN HARIAN", "TERTINGGI {v} MM"), ikon="hujan.png",
        warna=dict(border="#0b5d1e", angka="#0b5a1f", aksen="#4ade80")),
    "suhu_max": dict(
        label="Suhu Maksimum Tertinggi", judul=["Suhu Maksimum", "Tertinggi"], unit="°C", skala=[10, 40],
        skala_label=["10°C", "40°C"], caption=("SUHU MAKSIMUM", "TERTINGGI {v}°C"), ikon="suhu_max.png",
        warna=dict(border="#d40f0f", angka="#d11212", aksen="#ff5b5b")),
    "kelembaban": dict(
        label="Kelembaban Rata-Rata Terendah", judul=["Kelembaban Rata-Rata", "Terendah"], unit="%RH", skala=[0, 100],
        skala_label=["0%", "100%"], caption=("KELEMBABAN RATA-RATA", "TERENDAH {v} %RH"), ikon="kelembaban.png",
        warna=dict(border="#ff8a1f", angka="#f26b1d", aksen="#ffa24d")),
    "angin": dict(
        label="Kecepatan Angin Terbesar", judul=["Kecepatan Angin", "Terbesar"], unit="km/jam", skala=[0, 30],
        skala_label=["0", "{max} km/jam"], caption=("KECEPATAN ANGIN", "TERBESAR {v} KM/JAM"), ikon="angin.png",
        warna=dict(border="#12304d", angka="#17306a", aksen="#8da0ff")),
}
URUTAN = ["suhu_min", "hujan", "suhu_max", "kelembaban", "angin"]

PENUTUP_DEFAULT = dict(
    baris1="BBMKG IV MAKASSAR", baris2="CEPAT, TEPAT, AKURAT,", baris3="LUAS DAN MUDAH DIPAHAMI",
    info="Info lebih lanjut dapat diakses melalui media berikut", web="bbmkg4.com", sosmed="@bbmkgwilayah4")


def load_lokasi() -> dict:
    items = json.loads((ROOT / "data/lokasi.json").read_text(encoding="utf-8"))
    return {d["id"]: d for d in items}


def save_lokasi(db: dict) -> None:
    (ROOT / "data/lokasi.json").write_text(
        json.dumps(list(db.values()), indent=1, ensure_ascii=False), encoding="utf-8")


def peta_meta() -> dict:
    return json.loads((ASSETS / "peta.json").read_text())


def latlon_to_xy(lat: float, lon: float, meta: dict | None = None) -> tuple[float, float]:
    """Konversi lat/lon ke piksel pada peta asli (hasil kalibrasi build_assets.py)."""
    m = meta or peta_meta()
    return m["px_per_deg"] * lon + m["bx"], -m["px_per_deg"] * lat + m["cy"]


def lokasi_xy(loc: dict, meta: dict | None = None) -> tuple[float, float]:
    m = meta or peta_meta()
    if "x" in loc and "y" in loc:  # koordinat piksel ternormalisasi (0-1) bila ada
        return loc["x"] * m["w"], loc["y"] * m["h"]
    return latlon_to_xy(loc["lat"], loc["lon"], m)


def pendek(loc: dict) -> str:
    if loc.get("pendek"):
        return loc["pendek"]
    n = loc["nama"].upper()
    for p in ("KAB. ", "KOTA "):
        if n.startswith(p):
            n = n[len(p):]
    return n


def _desimal(v) -> int:
    s = repr(float(v)).rstrip("0").rstrip(".")
    return len(s.split(".")[1]) if "." in s else 0


def _nice_max(v: float, lo: float, hi: float) -> float:
    """Perlebar skala bar bila nilai melebihi batas bawaan."""
    if v <= hi * 0.92:
        return hi
    return float(math.ceil(v * 1.25 / 10.0) * 10)


def build_data(raw: dict, infografis: str | Path | None = None, lokasi_db: dict | None = None) -> dict:
    """raw = isi data.json bulanan. Mengembalikan dict untuk window.__DATA__."""
    db = lokasi_db or load_lokasi()
    meta = peta_meta()
    bln = BULAN[raw["periode"]["bulan"] - 1]
    wil = raw.get("wilayah", "SULAWESI - MALUKU")
    wil_judul = wil.replace(" - ", " – ")
    entries = {p["id"]: p for p in raw["parameter"]}

    params = []
    for pid in URUTAN:
        if pid not in entries:
            raise ValueError(f"Parameter '{pid}' belum diisi di data bulanan.")
        e, d = entries[pid], PARAM_DEFS[pid]
        loc = db[e["lokasi_id"]]
        x, y = lokasi_xy(loc, meta)
        nilai = float(e["nilai"])
        dec = e.get("desimal", _desimal(e["nilai"]))
        v = f"{nilai:.{dec}f}"
        lo, hi = d["skala"]
        hi = _nice_max(nilai, lo, hi) if pid in ("angin", "hujan") else hi
        sl = [s.replace("{max}", f"{hi:g}") for s in d["skala_label"]]
        if pid == "hujan":
            sl[1] = f"{hi:g} mm"
        lokasi_teks = e.get("lokasi") or f"{loc['nama']}, {loc['provinsi']}"
        params.append(dict(
            id=pid, judul=d["judul"], unit=d["unit"], nilai=nilai, desimal=dec, tampil=v,
            skala=[lo, hi], skala_label=sl, tanggal=e["tanggal"], lokasi=lokasi_teks,
            caption=[d["caption"][0], d["caption"][1].format(v=v)],
            ikon=(ASSETS / "icons" / d["ikon"]).as_uri(), warna=d["warna"],
            pin=dict(x=x, y=y, pendek=pendek(loc)),
        ))
    tanggal_mon = None
    return dict(
        periode=dict(bulan=bln.upper(), bulan_judul=bln, tahun=raw["periode"]["tahun"]),
        wilayah=wil, wilayah_judul=wil_judul,
        balai=raw.get("balai", "BALAI BESAR MKG WILAYAH IV"), tim=raw.get("tim", "TIM KERJA KLIMATOLOGI"),
        tagline_peta=raw.get("tagline_peta", ["DARI SULAWESI HINGGA MALUKU", "MENYUSURI 5 CATATAN EKSTREM"]),
        sumber=raw.get("sumber", []), footer=raw.get("footer", ["bbmkgwilayah4", "bbmkg4.com", "Tim Kerja Klimatologi"]),
        penutup={**PENUTUP_DEFAULT, **raw.get("penutup", {})},
        params=params,
        map=dict(w=meta["w"], h=meta["h"], pad=meta["pad"], url=(ASSETS / meta["file"]).as_uri()),
        assets=dict(logo=(ASSETS / "logo_bmkg.png").as_uri()),
        infografis=Path(infografis).resolve().as_uri() if infografis else None,
    )
