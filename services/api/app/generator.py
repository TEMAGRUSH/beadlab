"""Заглушка генератора: детерминированная картинка изделия по параметрам и seed.

Нужна, чтобы весь конвейер (компилятор -> кэш -> выдача -> история -> UI) работал
до подключения реальной модели. Интерфейс совпадает с будущим воркером:
generate(params, seed, size) -> PIL.Image.
"""
from __future__ import annotations

import math
import random
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

PALETTE_RGB = {
    "black": (34, 34, 40),
    "ivory": (238, 228, 204),
    "red": (176, 36, 44),
    "blue": (36, 68, 140),
    "green": (40, 112, 74),
    "gold": (196, 156, 70),
    "silver": (176, 182, 188),
    "multicolour": (120, 120, 160),
}
HARDWARE_RGB = {
    "gold": (198, 160, 74),
    "silver": (180, 186, 192),
    "gunmetal": (70, 74, 82),
    "rose_gold": (206, 152, 132),
}
MULTI = [(176, 36, 44), (36, 68, 140), (40, 112, 74), (196, 156, 70), (238, 228, 204), (34, 34, 40)]


def _shape(silhouette: str, s: int) -> list[tuple[float, float]]:
    """Контур изделия в координатах 0..1 (умножается на размер)."""
    if silhouette == "trapezoid":
        pts = [(0.30, 0.34), (0.70, 0.34), (0.78, 0.80), (0.22, 0.80)]
    elif silhouette == "tote":
        pts = [(0.25, 0.36), (0.75, 0.36), (0.75, 0.80), (0.25, 0.80)]
    elif silhouette == "bucket":
        pts = [(0.32, 0.32), (0.68, 0.32), (0.74, 0.80), (0.26, 0.80)]
    elif silhouette == "half_moon":
        pts = [(0.20, 0.46)]
        for i in range(0, 21):
            a = math.pi * i / 20
            pts.append((0.50 - 0.30 * math.cos(a), 0.46 + 0.34 * math.sin(a)))
        pts.append((0.80, 0.46))
    else:  # pouch
        pts = [(0.36, 0.34), (0.64, 0.34), (0.74, 0.52), (0.70, 0.78), (0.30, 0.78), (0.26, 0.52)]
    return [(x * s, y * s) for x, y in pts]


def _inside(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    n, inside = len(poly), False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def _bead(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, color: tuple[int, int, int],
          material: str, rnd: random.Random) -> None:
    if material == "faceted":
        pts = [(x + r * math.cos(a), y + r * math.sin(a)) for a in
               (math.pi / 6 + k * math.pi / 3 for k in range(6))]
        draw.polygon(pts, fill=color)
        draw.line(pts + [pts[0]], fill=tuple(max(0, c - 30) for c in color), width=1)
        return
    draw.ellipse([x - r, y - r, x + r, y + r], fill=color)
    if material == "pearl":
        draw.ellipse([x - r * 0.55, y - r * 0.6, x - r * 0.05, y - r * 0.1],
                     fill=tuple(min(255, c + 70) for c in color))
    elif material == "crystal":
        draw.ellipse([x - r * 0.5, y - r * 0.5, x - r * 0.1, y - r * 0.1], fill=(255, 255, 255))
        draw.arc([x - r, y - r, x + r, y + r], 200, 320, fill=(255, 255, 255), width=1)
    elif material == "acrylic":
        draw.ellipse([x - r * 0.75, y - r * 0.8, x + r * 0.05, y], fill=tuple(min(255, c + 45) for c in color))


def generate(params: dict[str, Any], seed: int, size: int = 512) -> Image.Image:
    # 1) настоящая модель, если сконфигурирована (BEADLAB_MODEL)
    try:
        from . import backends, compiler as _cmp

        if backends.available():
            c = _cmp.compile_prompt(params, seed)
            return backends.generate(c["prompt"], c["negative_prompt"], seed, size)
    except Exception as e:  # noqa: BLE001 — падаем в заглушку, но говорим об этом
        print(f"[generator] реальная модель недоступна ({type(e).__name__}: {e}) — рисую заглушку")

    rnd = random.Random(seed)
    s = size
    img = Image.new("RGB", (s, s), (238, 236, 232))
    # мягкий фон
    bg = ImageDraw.Draw(img)
    for i in range(s):
        k = 238 - int(10 * i / s)
        bg.line([(0, i), (s, i)], fill=(k, k - 1, k - 4))
    poly = _shape(params["silhouette"], s)

    # тень под изделием
    shadow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([0.18 * s, 0.80 * s, 0.82 * s, 0.88 * s], fill=(0, 0, 0, 60))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(12))).convert("RGB"), (0, 0))

    # ручка
    hw_color = HARDWARE_RGB[params["hardware"]]
    d = ImageDraw.Draw(img)
    if params["handle"] == "short":
        d.arc([0.33 * s, 0.17 * s, 0.67 * s, 0.52 * s], 180, 360, fill=hw_color, width=max(4, s // 90))
    elif params["handle"] == "long":
        d.arc([0.30 * s, 0.06 * s, 0.70 * s, 0.62 * s], 180, 360, fill=hw_color, width=max(3, s // 120))
    elif params["handle"] == "chain":
        for i in range(0, 24):
            a = math.pi + math.pi * i / 23
            cx = 0.5 * s + 0.22 * s * math.cos(a)
            cy = 0.36 * s + 0.24 * s * math.sin(a)
            r = max(1.6, s / 150)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hw_color)

    # бусины
    base = PALETTE_RGB[params["palette"]]
    material = params["material"]
    step = s / (19 if params["weave"] in ("dense", "brick") else 23)
    r = step * (0.46 if params["weave"] != "open" else 0.36)
    row = 0
    y = 0.0
    while y < s:
        x = step / 2 if row % 2 else 0.0
        while x < s:
            if _inside(x, y, poly):
                if params["palette"] == "multicolour":
                    col = MULTI[rnd.randrange(len(MULTI))]
                else:
                    jitter = rnd.randint(-12, 12)
                    col = tuple(max(0, min(255, c + jitter)) for c in base)
                _bead(d, x, y, r, col, material, rnd)
            x += step
        y += step * 0.9
        row += 1

    # фурнитура: кольца крепления ручки
    for fx in (0.33, 0.67):
        rr = max(3, s / 110)
        d.ellipse([fx * s - rr, 0.335 * s - rr, fx * s + rr, 0.335 * s + rr], outline=hw_color, width=max(2, s // 200))

    return img
