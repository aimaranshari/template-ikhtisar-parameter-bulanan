"""Bangun aset template dari file sumber di folder tools/.

Dijalankan sekali (atau saat peta/infografis sumber berganti):
    python tools/build_assets.py

Menghasilkan:
  assets/peta_gaya.webp   peta yang sama persis dengan peta asli, diberi warna, bayangan tepi, dan glow
  assets/logo_bmkg.png    logo BMKG (bulat, transparan di luar lingkaran)
  assets/icons/*.png      ikon parameter yang sudah dibersihkan
  assets/peta.json        ukuran peta, padding, dan kalibrasi lat/lon -> piksel
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PAD = 240  # ruang kosong di sekeliling peta supaya glow tidak terpotong

# ---------------------------------------------------------------- peta bergaya
src = cv2.imread(str(ROOT / "tools/peta_asli.png"))
H, W = src.shape[:2]
mn = src.min(axis=2).astype(np.float32)
lum = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32)

land = 1.0 - np.clip((mn - 200.0) / 50.0, 0, 1)        # 1 = daratan (termasuk garis tepi)
outline = np.clip((150.0 - lum) / 110.0, 0, 1)          # 1 = garis hitam


def pad(a):
    return cv2.copyMakeBorder(a, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT, value=0)


land, outline = pad(land), pad(outline)

dist = cv2.distanceTransform((land > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
inner = np.exp(-dist / 16.0)                             # 1 di tepi pantai, 0 di dalam

base = np.array([226, 211, 166], np.float32)             # RGB krem pasir
edge = np.array([164, 146, 100], np.float32)             # RGB tepi lebih gelap
land_rgb = base[None, None, :] * (1 - inner[..., None] * 0.55) + edge[None, None, :] * (inner[..., None] * 0.55)
# gradasi halus dari atas (lebih terang) ke bawah
grad = np.linspace(1.04, 0.95, land.shape[0], dtype=np.float32)[:, None, None]
land_rgb = np.clip(land_rgb * grad, 0, 255)

g1 = cv2.GaussianBlur(land, (0, 0), 34)
g2 = cv2.GaussianBlur(land, (0, 0), 120)
glow_a = np.clip(g1 * 0.85 + g2 * 0.55, 0, 1) * (1 - land)
glow_rgb = np.array([76, 128, 255], np.float32)

out_rgb = np.zeros(land.shape + (3,), np.float32)
out_a = np.zeros(land.shape, np.float32)


def over(rgb, a):
    global out_rgb, out_a
    a3 = a[..., None]
    new_a = a + out_a * (1 - a)
    num = rgb * a3 + out_rgb * out_a[..., None] * (1 - a3)
    out_rgb = np.where(new_a[..., None] > 1e-6, num / np.maximum(new_a[..., None], 1e-6), 0)
    out_a = new_a


over(np.broadcast_to(glow_rgb, out_rgb.shape), glow_a * 0.9)
over(land_rgb, land)
over(np.broadcast_to(np.array([9, 22, 72], np.float32), out_rgb.shape), outline * 0.78)

rgba = np.dstack([np.clip(out_rgb, 0, 255), np.clip(out_a, 0, 1) * 255]).astype(np.uint8)
Image.fromarray(rgba, "RGBA").save(ROOT / "assets/peta_gaya.webp", quality=92, alpha_quality=92, method=4)

# ---------------------------------------------------------------- kalibrasi lat/lon
# Titik jangkar (lat, lon) dan posisi piksel pin di infografis BMKG (dicocokkan ke peta asli)
calib = json.loads((ROOT / "tools/_calib_dots.json").read_text())
anchors = {
    "minahasa": (1.25, 124.85), "banggai": (-0.95, 122.75), "palu": (-0.90, 119.87),
    "konawe_selatan": (-4.35, 122.05), "baubau": (-5.47, 122.62),
}
rows, ys = [], []
for k, (la, lo) in anchors.items():
    x, y = calib["dots"][k]
    rows += [[lo, 1, 0], [-la, 0, 1]]
    ys += [x * W, y * H]
(a, bx, cy), *_ = np.linalg.lstsq(np.array(rows), np.array(ys), rcond=None)
(ROOT / "assets/peta.json").write_text(json.dumps(
    {"w": W, "h": H, "pad": PAD, "px_per_deg": float(a), "bx": float(bx), "cy": float(cy),
     "file": "peta_gaya.webp"}, indent=2))

# ---------------------------------------------------------------- logo + ikon dari infografis
info = cv2.imread(str(ROOT / "tools/infografis_nov2026.png"))
F = info.shape[1] / 1932.0
cx, cy_, r = int(123 * F), int(127 * F), int(87 * F)
crop = info[cy_ - r - 30: cy_ + r + 30, cx - r - 30: cx + r + 30]
m = np.zeros(crop.shape[:2], np.float32)
c = crop.shape[0] // 2
cv2.circle(m, (c, c), int(r * 0.99), 1.0, -1, cv2.LINE_AA)
logo = np.dstack([crop[..., ::-1], (m * 255).astype(np.uint8)])
Image.fromarray(logo, "RGBA").crop((c - r - 4, c - r - 4, c + r + 4, c + r + 4)).save(ROOT / "assets/logo_bmkg.png")

BG = (232, 240, 241)  # BGR warna latar kartu infografis
icons = {"hujan": (88, 330, 300, 560), "suhu_min": (1385, 340, 1490, 595), "suhu_max": (1368, 1470, 1480, 1730),
         "kelembaban": (705, 1505, 860, 1710), "angin": (70, 1485, 250, 1700)}
erase = {"hujan": [(0.925, 0, 1, 1)], "kelembaban": [(0.905, 0, 1, 1), (0.55, 0, 1, 0.05)], "angin": [], "suhu_min": [], "suhu_max": []}
for k, (x0, y0, x1, y1) in icons.items():
    im = info[int(y0 * F): int(y1 * F), int(x0 * F): int(x1 * F)].copy()
    h, w = im.shape[:2]
    for (rx0, ry0, rx1, ry1) in erase[k]:
        im[int(ry0 * h): int(ry1 * h) + 1, int(rx0 * w): int(rx1 * w) + 1] = BG
    cv2.imwrite(str(ROOT / f"assets/icons/{k}.png"), im)
print("aset selesai:", W, H)
