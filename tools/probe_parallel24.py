import concurrent.futures as cf
import time

import requests

IDENT = "iaai-hf-stabilityai-sd-turbo"
PATH = "unet/diffusion_pytorch_model.fp16.safetensors"
URL = f"https://archive.org/download/{IDENT}/{PATH}"

# резолвим редирект один раз
r = requests.get(URL, stream=True, timeout=30)
final = r.url
r.close()
print("final host:", final.split("/")[2])


def chunk(i):
    start = i * 1_000_000
    end = start + 999_999
    t = time.time()
    rr = requests.get(final, headers={"Range": f"bytes={start}-{end}"}, timeout=30)
    return rr.status_code, len(rr.content), time.time() - t


t0 = time.time()
with cf.ThreadPoolExecutor(max_workers=24) as ex:
    res = list(ex.map(chunk, range(24)))
dt = time.time() - t0
total = sum(x[1] for x in res)
print(res[:3])
print("parallel: MB", round(total / 1e6, 1), "in", round(dt, 1), "s ->", round(total / 1e6 / dt, 2), "MB/s")

