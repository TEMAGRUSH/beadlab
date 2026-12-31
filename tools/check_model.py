"""Проверка локальной папки с моделью: файлы на месте, грузится ли, сколько идёт генерация.

Запуск:
    python tools/check_model.py C:\\models\\sd-turbo
    (или без аргумента — возьмёт BEADLAB_MODEL из окружения)
"""
import os
import sys
import time

REQUIRED = [
    "model_index.json",
    "scheduler/scheduler_config.json",
    "text_encoder/config.json",
    "unet/config.json",
    "vae/config.json",
    "tokenizer/tokenizer_config.json",
]
WEIGHTS = [
    ("unet", ["unet/diffusion_pytorch_model.fp16.safetensors", "unet/diffusion_pytorch_model.safetensors"]),
    ("text_encoder", ["text_encoder/model.fp16.safetensors", "text_encoder/model.safetensors"]),
    ("vae", ["vae/diffusion_pytorch_model.fp16.safetensors", "vae/diffusion_pytorch_model.safetensors"]),
]

path = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BEADLAB_MODEL", "")).strip()
if not path:
    sys.exit("укажи путь к модели: python tools/check_model.py C:\\models\\sd-turbo")
if not os.path.isdir(path):
    sys.exit(f"нет папки {path}")

missing = [f for f in REQUIRED if not os.path.exists(os.path.join(path, f))]
for name, variants in WEIGHTS:
    if not any(os.path.exists(os.path.join(path, v)) for v in variants):
        missing.append(f"{name}/*.safetensors")
print("missing:", missing or "нет")

if missing:
    sys.exit("модель неполная — проверь, что скачалось")

if os.path.exists(os.path.join(path, "unet/diffusion_pytorch_model.fp16.safetensors")):
    os.environ.setdefault("BEADLAB_VARIANT", "fp16")
os.environ.setdefault("BEADLAB_DTYPE", "float32")
os.environ.setdefault("BEADLAB_STEPS", "1" if "turbo" in path.lower() else "4")
os.environ.setdefault("BEADLAB_GUIDANCE", "0.0" if "turbo" in path.lower() else "1.5")
os.environ.setdefault("BEADLAB_MODEL", path)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "services", "api"))
from app import backends, compiler  # noqa: E402

PARAMS = {"silhouette": "trapezoid", "material": "crystal", "palette": "black",
          "weave": "dense", "handle": "short", "hardware": "gold"}

print("гружу модель…")
t0 = time.time()
c = compiler.compile_prompt(PARAMS, 7)
try:
    img = backends.generate(c["prompt"], c["negative_prompt"], 7, 512)
except Exception as e:  # noqa: BLE001
    sys.exit(f"не загрузилась: {type(e).__name__}: {e}")
print(f"загрузка {time.time() - t0:.0f} с")

t0 = time.time()
img = backends.generate(c["prompt"], c["negative_prompt"], 7, 512)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "generated", "check_real.jpg")
os.makedirs(os.path.dirname(out), exist_ok=True)
img.convert("RGB").save(out, quality=92)
print(f"генерация 512 px: {time.time() - t0:.1f} с → {out}")
print("prompt:", c["prompt"])
