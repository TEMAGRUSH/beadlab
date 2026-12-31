"""Скачивание sd-turbo (fp16-файлы) с archive.org: параллельные range-запросы, докачка.

Запуск: python tools/dl_archive.py
Кладёт в data/models/sd-turbo.
"""
import concurrent.futures as cf
import os
import sys
import time

import requests

IDENT = "iaai-hf-stabilityai-sd-turbo"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "models", "sd-turbo")

FILES = [
    "model_index.json",
    "scheduler/scheduler_config.json",
    "tokenizer/merges.txt",
    "tokenizer/special_tokens_map.json",
    "tokenizer/tokenizer_config.json",
    "tokenizer/vocab.json",
    "text_encoder/config.json",
    "text_encoder/model.fp16.safetensors",
    "unet/config.json",
    "unet/diffusion_pytorch_model.fp16.safetensors",
    "vae/config.json",
    "vae/diffusion_pytorch_model.fp16.safetensors",
]

CHUNK = 1 << 20  # 1 MiB
WORKERS = 48
S = requests.Session()


def resolve(path: str) -> tuple[str, int]:
    url = f"https://archive.org/download/{IDENT}/{path}"
    r = S.get(url, stream=True, timeout=60, allow_redirects=True)
    r.close()
    size = int(r.headers.get("content-length", 0))
    return r.url, size


def fetch_range(url: str, start: int, end: int) -> bytes:
    for attempt in range(5):
        try:
            r = S.get(url, headers={"Range": f"bytes={start}-{end}"}, timeout=120)
            if r.status_code in (200, 206) and len(r.content) == end - start + 1:
                return r.content
        except Exception:  # noqa: BLE001
            pass
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"range failed {start}-{end}")


def download(path: str) -> None:
    dst = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    url, size = resolve(path)
    if os.path.exists(dst) and os.path.getsize(dst) == size and size > 0:
        print(f"skip {path} ({size/1e6:.1f} MB)")
        return
    if size == 0:  # мелкий файл без content-length
        r = S.get(url, timeout=120)
        open(dst, "wb").write(r.content)
        print(f"ok   {path} ({len(r.content)} B)")
        return
    t0 = time.time()
    with open(dst, "wb") as f:
        f.truncate(size)
    ranges = [(s, min(s + CHUNK - 1, size - 1)) for s in range(0, size, CHUNK)]
    done = 0
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(fetch_range, url, s, e): (s, e) for s, e in ranges}
        with open(dst, "r+b") as f:
            for fut in cf.as_completed(futs):
                s, e = futs[fut]
                f.seek(s)
                f.write(fut.result())
                done += e - s + 1
                if done % (100 << 20) < CHUNK:
                    print(f"  {path}: {done/1e6:.0f}/{size/1e6:.0f} MB, {done/1e6/(time.time()-t0):.1f} MB/s", flush=True)
    print(f"ok   {path} ({size/1e6:.1f} MB, {time.time()-t0:.0f} s)", flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:] or FILES
    for p in only:
        download(p)
    print("DONE")
