"""Download one approved MLX model at a pinned revision and verify every file's size and hash. No code from the repo runs.

python3.12 get_model.py gpt2|mistral
"""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
# Approved by the owner in chat on 18 December 2026. Revision pinned at approval time.
APPROVED = {
    "gpt2": ("mlx-community/gpt2-base-mlx", "f0846987cd"),
    "mistral": ("mlx-community/Mistral-7B-Instruct-v0.2-4bit", "64481e3a4a"),
}

name = sys.argv[1]
repo, prefix = APPROVED[name]
with urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}?blobs=true", timeout=30) as response:
    info = json.load(response)
assert info["id"] == repo and info["sha"].startswith(prefix), "Revision changed since approval"
folder = ROOT / name
folder.mkdir(exist_ok=True, mode=0o700)
for item in sorted(info["siblings"], key=lambda i: i["size"]):
    f = item["rfilename"]
    if not f.endswith((".json", ".safetensors", ".txt", ".model")) or "/" in f:
        continue
    dst = folder / f
    if not dst.exists():
        subprocess.run(["curl", "--proto", "=https", "--proto-redir", "=https", "--retry", "2", "--max-time", "900", "-fsSL",
                        f"https://huggingface.co/{repo}/resolve/{info['sha']}/{f}", "-o", str(dst) + ".partial"], check=True)
        os.replace(str(dst) + ".partial", dst)
    assert dst.stat().st_size == item["size"], f
    if "lfs" in item:
        with dst.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == item["lfs"]["sha256"], f
    else:
        assert hashlib.sha1(f'blob {item["size"]}\0'.encode() + dst.read_bytes()).hexdigest() == item["blobId"], f
    print(f, "verified", flush=True)
print(repo, info["sha"], "ready in", folder)
