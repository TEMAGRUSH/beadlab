"""Скачивание модели в формате diffusers на машине с рабочим интернетом.

Запуск:
    python tools/dl_model.py stabilityai/sd-turbo C:\\models\\sd-turbo fp16
    python tools/dl_model.py stable-diffusion-v1-5/stable-diffusion-v1-5 C:\\models\\sd15 fp16

После скачивания всю папку переносят на целевую машину (флешка, облако) и
указывают путь в BEADLAB_MODEL.
"""
import sys
import time

from huggingface_hub import snapshot_download

repo = sys.argv[1] if len(sys.argv) > 1 else "stabilityai/sd-turbo"
dest = sys.argv[2] if len(sys.argv) > 2 else None
variant = sys.argv[3] if len(sys.argv) > 3 else "fp16"

allow = ["*.json", "*.txt", "*/*.json", "*/*.txt", "tokenizer/*"]
ignore = ["*.png", "*.jpg", "*.md", "*.safetensors"]
if variant == "fp16":
    allow += ["*.fp16.safetensors", "*/*.fp16.safetensors"]
else:
    allow += ["*.safetensors", "*/*.safetensors"]
    ignore += ["*.fp16.safetensors"]

t0 = time.time()
path = snapshot_download(repo, allow_patterns=allow, ignore_patterns=ignore, local_dir=dest)
print(f"OK {repo} -> {path} ({time.time() - t0:.0f} s)")
