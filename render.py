"""Render template animasi menjadi MP4 (Playwright + ffmpeg).

Pemakaian dari terminal:
    python render.py data/2026-11/data.json --infografis data/2026-11/infografis.png --out output/video.mp4
    python render.py data/2026-11/data.json --stills 1,4,8   # cuplikan gambar saja (cepat)
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from core import ROOT, ASSETS, build_data

TEMPLATE = (ROOT / "template/index.html").as_uri()
FPS = 30


def _launch(pw):
    """Buka Chromium: bawaan Playwright, lalu Chromium sistem (Streamlit Cloud), lalu install otomatis."""
    args = ["--allow-file-access-from-files", "--no-sandbox", "--disable-dev-shm-usage"]
    try:
        return pw.chromium.launch(args=args)
    except Exception:
        exe = os.environ.get("CHROMIUM_PATH") or shutil.which("chromium") or shutil.which("chromium-browser")
        if exe:
            return pw.chromium.launch(args=args, executable_path=exe)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        return pw.chromium.launch(args=args)


def _open(p, data, scale):
    page = p.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=scale)
    page.add_init_script("window.__DATA__ = " + json.dumps(data, ensure_ascii=False))
    page.goto(TEMPLATE)
    page.wait_for_function("window.__ready === true", timeout=120000)
    return page


def schedule(data) -> dict:
    """Jadwal adegan (detik) dari template: {'S': {...}, 'total': ...}."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = _launch(pw)
        page = _open(b, data, 0.25)
        out = page.evaluate("({S: window.__SCHEDULE__, total: window.__TOTAL__})")
        b.close()
    return out


def total_seconds(data) -> float:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = _launch(pw)
        page = _open(b, data, 0.25)
        t = page.evaluate("window.__TOTAL__")
        b.close()
    return t


def _worker(args):
    data, frames, outdir, scale, fmt, quality = args
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = _launch(pw)
        page = _open(b, data, scale)
        for i in frames:
            page.evaluate(f"window.renderAt({i / FPS})")
            kw = dict(type=fmt)
            if fmt == "jpeg":
                kw["quality"] = quality
            page.screenshot(path=str(Path(outdir) / f"f_{i:05d}.{'jpg' if fmt == 'jpeg' else 'png'}"), **kw)
        b.close()
    return len(frames)


def render_stills(data, times, outdir, scale=0.5):
    from playwright.sync_api import sync_playwright
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    paths = []
    with sync_playwright() as pw:
        b = _launch(pw)
        page = _open(b, data, scale)
        for t in times:
            page.evaluate(f"window.renderAt({t})")
            p = outdir / f"still_{t:06.2f}.png"
            page.screenshot(path=str(p))
            paths.append(p)
        b.close()
    return paths


def render_video(data, out_mp4, width=1080, workers=2, music=True, progress=None, keep_frames=False, limit=None):
    """width: 1080 (final) atau 720/540 (pratinjau cepat). progress(frac, text) opsional."""
    out_mp4 = Path(out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    scale = width / 1080
    total = total_seconds(data)
    if limit:
        total = min(total, float(limit))
    n = int(round(total * FPS))
    tmp = Path(tempfile.mkdtemp(prefix="ikhtisar_"))
    try:
        chunks = [list(range(w, n, workers)) for w in range(workers)]
        with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as ex:
            futs = [ex.submit(_worker, (data, ch, str(tmp), scale, "jpeg", 93)) for ch in chunks]
            while not all(f.done() for f in futs):
                done = len(list(tmp.glob("f_*.jpg")))
                if progress:
                    progress(min(done / n, 0.98) * 0.9, f"Merender frame {done}/{n}")
                time.sleep(0.5)
            for f in futs:
                f.result()
        if progress:
            progress(0.92, "Menyusun video dan musik...")
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(tmp / "f_%05d.jpg")]
        mus = ASSETS / "musik_latar.m4a"
        if music and mus.exists():
            cmd += ["-stream_loop", "-1", "-i", str(mus)]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
        if music and mus.exists():
            cmd += ["-c:a", "aac", "-b:a", "160k", "-af", f"afade=t=out:st={total - 2:.2f}:d=2", "-t", f"{total:.3f}"]
        cmd += ["-movflags", "+faststart", str(out_mp4)]
        subprocess.run(cmd, check=True)
        if progress:
            progress(1.0, "Selesai")
    finally:
        if not keep_frames:
            shutil.rmtree(tmp, ignore_errors=True)
    return out_mp4


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--infografis")
    ap.add_argument("--out", default="output/video.mp4")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--stills", help="daftar detik dipisah koma, mis. 1,4,8")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--limit", type=float, help="batasi durasi (detik), untuk uji cepat")
    ap.add_argument("--stills-dir", default="output/stills")
    a = ap.parse_args()
    raw = json.loads(Path(a.data).read_text(encoding="utf-8"))
    info = a.infografis or (Path(a.data).parent / "infografis.png")
    info = info if Path(info).exists() else None
    d = build_data(raw, info)
    if a.stills:
        for p in render_stills(d, [float(x) for x in a.stills.split(",")], a.stills_dir, scale=a.width / 1080):
            print(p)
    else:
        print(render_video(d, a.out, a.width, a.workers, not a.no_music, lambda f, s: print(f"{f * 100:5.1f}% {s}") if int(f * 100) % 20 == 0 else None, limit=a.limit))
