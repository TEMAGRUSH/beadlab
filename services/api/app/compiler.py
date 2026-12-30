"""Компилятор промпта: параметры изделия (DSL) -> positive/negative prompt, seed, маска.

Раздел ТЗ 3.2. Компилятор детерминирован: одинаковый вход + версия -> одинаковый выход.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

COMPILER_VERSION = "1.0.0"

# --- словарь DSL (Приложение А ТЗ) -------------------------------------------------
SILHOUETTE = {
    "trapezoid": ("trapezoid beaded bag", "трапеция"),
    "half_moon": ("half-moon beaded bag", "полумесяц"),
    "tote": ("rectangular tote beaded bag", "тоут"),
    "bucket": ("bucket beaded bag", "ведёрко"),
    "pouch": ("drawstring pouch beaded bag", "кисет"),
}
MATERIAL = {
    "pearl": ("pearl beads", "жемчуг"),
    "faceted": ("faceted glass beads", "гранёные"),
    "acrylic": ("acrylic beads", "акрил"),
    "crystal": ("crystal beads", "хрусталь"),
}
PALETTE = {
    "black": ("black", "чёрный"),
    "ivory": ("ivory", "слоновая кость"),
    "red": ("red", "красный"),
    "blue": ("blue", "синий"),
    "green": ("green", "зелёный"),
    "gold": ("gold", "золотой"),
    "silver": ("silver", "серебряный"),
    "multicolour": ("multicolour", "микс"),
}
WEAVE = {
    "dense": ("dense bead weave", "плотное"),
    "open": ("open work bead weave", "ажурное"),
    "mosaic": ("mosaic bead weave", "мозаичное"),
    "brick": ("brick stitch bead weave", "кирпичное"),
    "checkered": ("checkered bead weave", "шахматное"),
}
HANDLE = {
    "short": ("short top handle", "короткая ручка"),
    "long": ("long shoulder strap", "длинная ручка"),
    "chain": ("chain strap", "цепочка"),
    "none": ("no handle", "без ручки"),
}
HARDWARE = {
    "gold": ("gold-tone hardware", "золото"),
    "silver": ("silver-tone hardware", "серебро"),
    "gunmetal": ("gunmetal hardware", "чёрный металл"),
    "rose_gold": ("rose-gold hardware", "розовое золото"),
}

FIELDS = {
    "silhouette": SILHOUETTE,
    "material": MATERIAL,
    "palette": PALETTE,
    "weave": WEAVE,
    "handle": HANDLE,
    "hardware": HARDWARE,
}

# MVP: по 4 значения в каждом параметре (4096 комбинаций); полный словарь — 12 800
MVP_VALUES = {
    "silhouette": ["trapezoid", "half_moon", "tote", "pouch"],
    "material": ["pearl", "faceted", "acrylic", "crystal"],
    "palette": ["black", "ivory", "red", "blue"],
    "weave": ["dense", "open", "mosaic", "brick"],
    "handle": ["short", "long", "chain", "none"],
    "hardware": ["gold", "silver", "gunmetal", "rose_gold"],
}

NEGATIVE_PROMPT = (
    "blurry, melted beads, fused beads, deformed silhouette, asymmetric straps, "
    "text, watermark, logo, extra handles, low detail, oversaturated, plastic look, cropped"
)
STYLE_TAIL = "studio lighting, plain neutral background, product photography, sharp focus, high detail"


def counts() -> dict[str, int]:
    total = 1
    for f in FIELDS.values():
        total *= len(f)
    mvp = 1
    for v in MVP_VALUES.values():
        mvp *= len(v)
    return {"full": total, "mvp": mvp}


def _canonical(params: dict[str, Any]) -> str:
    return json.dumps(params, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def default_seed(params: dict[str, Any]) -> int:
    """Seed по умолчанию выводится из параметров: одинаковый набор -> одинаковый результат."""
    h = hashlib.sha256(_canonical(params).encode("utf-8")).digest()
    return int.from_bytes(h[:4], "big") % 2_147_483_647


def compile_prompt(params: dict[str, Any], seed: int | None = None) -> dict[str, Any]:
    for field, values in FIELDS.items():
        if field not in params:
            raise ValueError(f"missing field: {field}")
        if params[field] not in values:
            raise ValueError(f"unknown value for {field}: {params[field]}")
    seed = default_seed(params) if seed is None else int(seed)

    sil, sil_ru = SILHOUETTE[params["silhouette"]]
    mat, mat_ru = MATERIAL[params["material"]]
    pal, pal_ru = PALETTE[params["palette"]]
    wv, wv_ru = WEAVE[params["weave"]]
    hd, hd_ru = HANDLE[params["handle"]]
    hw, hw_ru = HARDWARE[params["hardware"]]

    prompt = f"{sil}, {wv}, {pal} {mat}, {hd}, {hw}, {STYLE_TAIL}"
    negative = NEGATIVE_PROMPT
    return {
        "compiler_version": COMPILER_VERSION,
        "prompt": prompt,
        "negative_prompt": negative,
        "seed": seed,
        "mask": f"masks/{params['silhouette']}.svg",
        "label_ru": f"{sil_ru} · {mat_ru} · {pal_ru} · {wv_ru} · {hd_ru} · {hw_ru}",
        "canonical_params": _canonical(params),
    }


def cache_key(params: dict[str, Any], seed: int, size: int, profile: str, model: dict[str, Any]) -> str:
    payload = {
        "params": params,
        "seed": seed,
        "size": size,
        "profile": profile,
        "compiler_version": COMPILER_VERSION,
        "model": model,
    }
    return hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()
