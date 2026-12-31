"""Подключение настоящей модели (diffusers). Пока модели нет — используется заглушка.

Включение (пример для sd-turbo в fp16-файлах, но в fp32 на CPU):
    set BEADLAB_MODEL=C:\\models\\sd-turbo
    set BEADLAB_VARIANT=fp16        (файлы *.fp16.safetensors, по умолчанию)
    set BEADLAB_DTYPE=float32       (на CPU; float16 медленный)
    set BEADLAB_STEPS=1             (для turbo; для LCM — 4)
    set BEADLAB_GUIDANCE=0.0        (для turbo; для LCM 1.0–2.0)
После этого /v1/generations отдаёт кадры реальной модели; при любой ошибке
генератор молча откатывается на заглушку и пишет причину в лог.
"""
from __future__ import annotations

import os
import threading
from typing import Any

_lock = threading.Lock()
_pipe: Any = None


def model_id() -> str:
    return os.environ.get("BEADLAB_MODEL", "").strip()


def available() -> bool:
    return bool(model_id())


def _is_turbo() -> bool:
    return "turbo" in model_id().lower()


def model_info() -> dict[str, Any]:
    mid = model_id()
    if not mid:
        return {"id": "stub-v0", "version": "0.1.0", "lora": None, "precision": "n/a",
                "runtime": "pil-stub", "steps": 0}
    return {
        "id": os.path.basename(mid.replace("\\", "/").rstrip("/")) or mid,
        "version": os.environ.get("BEADLAB_MODEL_VERSION", "local"),
        "lora": os.environ.get("BEADLAB_LORA"),
        "precision": os.environ.get("BEADLAB_DTYPE", "float32"),
        "runtime": os.environ.get("BEADLAB_RUNTIME", "diffusers-cpu"),
        "steps": int(os.environ.get("BEADLAB_STEPS", "1" if _is_turbo() else "4")),
    }


def _load() -> Any:
    global _pipe
    with _lock:
        if _pipe is not None:
            return _pipe
        import torch
        from diffusers import AutoPipelineForText2Image

        dtype = getattr(torch, os.environ.get("BEADLAB_DTYPE", "float32"))
        variant = os.environ.get("BEADLAB_VARIANT", "fp16").strip() or None
        kw: dict[str, Any] = {"torch_dtype": dtype}
        if variant:
            kw["variant"] = variant
        pipe = AutoPipelineForText2Image.from_pretrained(model_id(), **kw)
        lora = os.environ.get("BEADLAB_LORA", "").strip()
        if lora:
            pipe.load_lora_weights(lora)
        pipe.set_progress_bar_config(disable=True)
        _pipe = pipe
        return _pipe


def generate(prompt: str, negative: str, seed: int, size: int) -> Any:
    """Возвращает PIL.Image. Бросает исключение, если модель недоступна."""
    import torch

    pipe = _load()
    steps = int(os.environ.get("BEADLAB_STEPS", "1" if _is_turbo() else "4"))
    guidance = float(os.environ.get("BEADLAB_GUIDANCE", "0.0" if _is_turbo() else "1.5"))
    g = torch.Generator("cpu").manual_seed(int(seed))
    out = pipe(
        prompt=prompt,
        negative_prompt=negative if guidance > 1.0 else None,
        num_inference_steps=steps,
        guidance_scale=guidance,
        width=int(size),
        height=int(size),
        generator=g,
    )
    return out.images[0]

def warmup() -> None:
    """Грузит модель и делает один прогон, чтобы первый запрос не ждал загрузку."""
    import time as _t

    try:
        t0 = _t.time()
        generate("a plain studio backdrop, empty scene", "", 1, 512)
        print(f"[backends] warmup ok, {_t.time() - t0:.0f} s", flush=True)
    except Exception as e:  # noqa: BLE001
        print(f"[backends] warmup failed: {type(e).__name__}: {e}", flush=True)
