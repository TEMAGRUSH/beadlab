import time
import requests

IDENT = "iaai-hf-stabilityai-sd-turbo"
r = requests.get(f"https://archive.org/metadata/{IDENT}", timeout=30)
j = r.json()
files = j.get("files", [])
print("files:", len(files))
for f in files:
    n = f.get("name", "")
    if n.endswith((".safetensors", ".json")) and ("unet" in n or "vae" in n or "text_encoder" in n or "model_index" in n or "scheduler" in n):
        print(f"  {n:60s} {round(int(f.get('size', 0))/1e6, 1):8} MB")

# speed probe on the unet fp16 file if present
target = None
for f in files:
    n = f.get("name", "")
    if n.endswith("unet/diffusion_pytorch_model.fp16.safetensors"):
        target = n
        break
print("target:", target)
if target:
    url = f"https://archive.org/download/{IDENT}/{target}"
    t = time.time()
    n = 0
    try:
        rr = requests.get(url, stream=True, timeout=30, allow_redirects=True)
        print("status", rr.status_code, rr.headers.get("content-length"))
        for c in rr.iter_content(1 << 20):
            n += len(c)
            if time.time() - t > 10:
                break
        print("MB", round(n / 1e6, 1), "in", round(time.time() - t, 1), "s ->", round(n / 1e6 / (time.time() - t), 2), "MB/s")
    except Exception as e:  # noqa: BLE001
        print("ERR", type(e).__name__, str(e)[:150])
