"""Подключение настоящей модели (diffusers). Пока модели нет — используется заглушка.

Включение:
    set BEADLAB_MODEL=C:\\path\\to\\sd-turbo      (или repo id из HF)
    set BEADLAB_STEPS=4
    set BEADLAB_GUIDANCE=1.0
    set BEADLAB_MODEL_VERSION=v1
После этого /v1/generations начнёт отдавать кадры реальной модели, а заглушка
останется резервом (если модель не загрузилась).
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


def model_info() -> dict[str, Any]:
    mid = model_id()
    if not mid:
        return {"id": "stub-v0", "version": "0.1.0", "lora": None, "precision": "n/a",
                "runtime": "pil-stub", "steps": 0}
    return {
        "id": os.path.basename(mid.replace("\\", "/").rstrip("/")) or mid,
        "version": os.environ.get("BEADLAB_MODEL_VERSION", "local"),
        "lora": os.environ.get("BEADLAB_LORA"),
        "precision": os.environ.get("BEADLAB_PRECISION", "fp32"),
        "runtime": os.environ.get("BEADLAB_RUNTIME", "diffusers-cpu"),
        "steps": int(os.environ.get("BEADLAB_STEPS", "4")),
    }


def _load() -> Any:
    global _pipe
    with _lock:
        if _pipe is not None:
            return _pipe
        import torch
        from diffusers import AutoPipelineForText2Image

        dtype = torch.float16 if os.environ.get("BEADLAB_FP16") == "1" else torch.float32
        pipe = AutoPipelineForText2Image.from_pretrained(model_id(), torch_dtype=dtype, safety_checker=None)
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
    steps = int(os.environ.get("BEADLAB_STEPS", "4"))
    guidance = float(os.environ.get("BEADLAB_GUIDANCE", "1.0"))
    g = torch.Generator("cpu").manual_seed(int(seed))
    out = pipe(
        prompt=prompt,
        negative_prompt=negative,
        num_inference_steps=steps,
        guidance_scale=guidance,
        width=int(size),
        height=int(size),
        generator=g,
    )
    return out.images[0]
