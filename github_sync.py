"""Simpan data bulanan ke repo GitHub lewat Contents API (opsional).

Butuh secrets Streamlit (.streamlit/secrets.toml atau menu Secrets di Streamlit Cloud):
    GITHUB_TOKEN  = "ghp_..."        # fine-grained token, izin Contents: Read and write pada repo ini
    GITHUB_REPO   = "namauser/bmkg-ikhtisar-video"
    GITHUB_BRANCH = "main"
"""
from __future__ import annotations

import base64

import requests

API = "https://api.github.com"


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"}


def put_file(repo: str, branch: str, path: str, content: bytes, token: str, message: str) -> str:
    """Buat/perbarui satu file. Mengembalikan URL commit."""
    url = f"{API}/repos/{repo}/contents/{path}"
    r = requests.get(url, headers=_headers(token), params={"ref": branch}, timeout=30)
    sha = r.json().get("sha") if r.status_code == 200 else None
    payload = {"message": message, "content": base64.b64encode(content).decode(), "branch": branch}
    if sha:
        payload["sha"] = sha
    r = requests.put(url, headers=_headers(token), json=payload, timeout=60)
    r.raise_for_status()
    return r.json()["commit"]["html_url"]


def push_month(folder: str, files: dict[str, bytes], secrets) -> list[str]:
    """files: {nama_file_relatif_terhadap_data/<folder>: isi}. Mengembalikan daftar URL commit."""
    repo, branch, token = secrets["GITHUB_REPO"], secrets.get("GITHUB_BRANCH", "main"), secrets["GITHUB_TOKEN"]
    urls = []
    for name, content in files.items():
        path = name if name.startswith("data/") else f"data/{folder}/{name}"
        urls.append(put_file(repo, branch, path, content, token, f"Data ikhtisar {folder}: {name}"))
    return urls
