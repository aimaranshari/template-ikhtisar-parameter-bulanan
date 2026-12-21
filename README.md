# Ikhtisar Parameter Iklim · Generator video bulanan (BBMKG Wilayah IV)

Template video vertikal 1080×1920 (±72 detik) yang dibuat otomatis dari data bulanan:
intro, judul, infografis, peta 5 titik, 5 adegan parameter (suhu min, curah hujan, suhu maks,
kelembapan, angin), rangkuman, dan penutup, lengkap dengan musik latar.

```
data/AAAA-BB/data.json      data bulanan (nilai, tanggal, lokasi)  <- yang diisi tiap bulan
data/AAAA-BB/infografis.png infografis dari BMKG bulan itu (opsional)
data/lokasi.json            daftar lokasi + posisi pin di peta
template/                   animasi HTML/CSS/JS (dibaca data, tidak perlu diubah tiap bulan)
assets/                     peta bergaya, logo, ikon, font, musik latar
core.py  render.py  app.py  logika data, mesin render (Playwright + ffmpeg), antarmuka Streamlit
tools/build_assets.py       membangun ulang aset peta/logo/ikon dari file sumber di tools/
```

## Menjalankan di komputer
```bash
pip install -r requirements.txt
python -m playwright install chromium     # sekali saja; butuh ffmpeg terpasang
streamlit run app.py
```
Tanpa antarmuka:
```bash
python render.py data/2026-11/data.json --infografis data/2026-11/infografis.png --width 1080 --out output/video.mp4
python render.py data/2026-11/data.json --stills 5,20,45     # cuplikan gambar saja, beberapa detik
```

## Deploy di Streamlit Community Cloud
1. Push folder ini ke repo GitHub, lalu buat app dari `app.py` di https://share.streamlit.io.
2. `packages.txt` memasang Chromium dan ffmpeg; `requirements.txt` memasang paket Python.
3. (Opsional) tombol **Simpan ke GitHub**: di *Settings → Secrets* isi
```toml
GITHUB_TOKEN  = "github_pat_..."   # fine-grained token, izin Contents: Read and write, hanya untuk repo ini
GITHUB_REPO   = "namauser/nama-repo"
GITHUB_BRANCH = "main"
```
Streamlit Cloud punya CPU terbatas. Gunakan 540p/720p di sana; untuk 1080p pakai GitHub Actions
(`.github/workflows/render.yml`: Actions → *Render video bulanan* → Run workflow, video muncul di *Artifacts*).

## Alur tiap bulan
1. Buka tab **Data bulanan**, pilih *Bulan baru* (nilai awal disalin dari bulan terakhir), isi 5 nilai, tanggal, lokasi, unggah infografis, **Simpan**.
2. Tab **Pratinjau** untuk cek angka dan posisi pin, lalu tab **Render video** dan unduh MP4.
3. Lokasi baru (kabupaten/kota yang belum ada) ditambah di tab **Lokasi** (lat/lon atau klik langsung di peta).

## Menyesuaikan tampilan
- Warna, ikon, judul kartu, caption, skala bar: `PARAM_DEFS` di `core.py`.
- Durasi tiap adegan: kunci `durasi` pada `data.json`, mis. `"durasi": {"param": 8.5}` (bawaan di `template/app.js`).
- Teks penutup/footer: kunci `penutup` dan `footer` pada `data.json`.
- Musik: ganti `assets/musik_latar.m4a` (dipotong/diulang otomatis sesuai durasi video).
- Posisi pin dihitung dari lat/lon dengan kalibrasi ±25 km. Bila ada pin yang meleset, koreksi di tab Lokasi.
