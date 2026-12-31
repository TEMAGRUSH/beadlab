"""BeadLab API — каркас сервиса по ТЗ (разделы 3.1–3.6, 5.6).

Запуск:  uvicorn app.main:app --app-dir services/api --port 8000
Проверка: http://127.0.0.1:8000/  (конфигуратор), /docs (OpenAPI)
"""
from __future__ import annotations

import os
import threading
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from . import backends, compiler, generator, store

@asynccontextmanager
async def lifespan(_app: FastAPI):
    store.init_db()
    if backends.available() and os.environ.get("BEADLAB_WARMUP", "1") == "1":
        threading.Thread(target=backends.warmup, daemon=True).start()
    yield


app = FastAPI(title="BeadLab API", version="0.1.0", description="Генеративный конфигуратор аксессуаров из бусин", lifespan=lifespan)

STATIC_DIR = Path(__file__).parent / "static"

# версия "модели" — пока заглушка; в реестре будет sd15-lcm-lora и др. (ТЗ 3.8)
MODEL = backends.model_info()


# ------------------------------------------------------------------ схемы
class Params(BaseModel):
    model_config = ConfigDict(extra="forbid")
    silhouette: str
    material: str
    palette: str
    weave: str
    handle: str
    hardware: str


class GenerationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    params: Params
    seed: int | None = Field(default=None, ge=0, le=2_147_483_647)
    profile: str = Field(default="fast", pattern="^(fast|quality|geometry)$")
    size: int = Field(default=512)


store.init_db()  # идемпотентно: нужно и для TestClient без lifespan-контекста


# ------------------------------------------------------------------ служебные
@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok", "model": MODEL, "compiler_version": compiler.COMPILER_VERSION}


@app.get("/v1/catalog")
def catalog() -> dict:
    fields = {}
    for name, values in compiler.FIELDS.items():
        fields[name] = [
            {"value": v, "en": en, "ru": ru, "mvp": v in compiler.MVP_VALUES[name]}
            for v, (en, ru) in values.items()
        ]
    return {
        "compiler_version": compiler.COMPILER_VERSION,
        "fields": fields,
        "counts": compiler.counts(),
        "profiles": ["fast", "quality", "geometry"],
        "sizes": [512, 768],
        "presets": PRESETS,
    }


PRESETS = [
    {"name": "Классика", "params": {"silhouette": "trapezoid", "material": "pearl", "palette": "ivory", "weave": "dense", "handle": "short", "hardware": "gold"}},
    {"name": "Чёрный хрусталь", "params": {"silhouette": "trapezoid", "material": "crystal", "palette": "black", "weave": "dense", "handle": "short", "hardware": "gold"}},
    {"name": "Морской", "params": {"silhouette": "half_moon", "material": "pearl", "palette": "blue", "weave": "open", "handle": "chain", "hardware": "silver"}},
    {"name": "Алая ночь", "params": {"silhouette": "trapezoid", "material": "crystal", "palette": "red", "weave": "dense", "handle": "chain", "hardware": "silver"}},
    {"name": "Тоут-мозаика", "params": {"silhouette": "tote", "material": "acrylic", "palette": "blue", "weave": "mosaic", "handle": "long", "hardware": "gunmetal"}},
    {"name": "Минимал", "params": {"silhouette": "tote", "material": "acrylic", "palette": "black", "weave": "dense", "handle": "long", "hardware": "gunmetal"}},
    {"name": "Кисет-ажур", "params": {"silhouette": "pouch", "material": "acrylic", "palette": "ivory", "weave": "open", "handle": "chain", "hardware": "gold"}},
    {"name": "Сливочная классика", "params": {"silhouette": "half_moon", "material": "faceted", "palette": "ivory", "weave": "dense", "handle": "short", "hardware": "rose_gold"}},
]


def _public(rec: dict) -> dict:
    return {
        "id": rec["id"],
        "status": rec.get("status", "succeeded"),
        "cached": rec["cached"],
        "created_at": rec["created_at"],
        "seed": rec["seed"],
        "params": rec["params"],
        "label_ru": rec["label_ru"],
        "prompt": rec["prompt"],
        "negative_prompt": rec["negative"],
        "profile": rec["profile"],
        "size": rec["size"],
        "model": rec["model"],
        "image_url": f"/files/{rec['file']}",
        "latency_ms": rec["latency"],
        "hits": rec.get("hits", 0),
    }


# ------------------------------------------------------------------ генерация
@app.post("/v1/generations")
def create_generation(req: GenerationRequest) -> JSONResponse:
    t0 = time.perf_counter()
    params = req.params.model_dump()
    try:
        compiled = compiler.compile_prompt(params, req.seed)
    except ValueError as exc:
        return JSONResponse(status_code=422, content={"error": {"code": "validation_error", "message": str(exc)}})
    seed = compiled["seed"]
    t_compile = (time.perf_counter() - t0) * 1000

    t1 = time.perf_counter()
    key = compiler.cache_key(params, seed, req.size, req.profile, MODEL)
    hit = store.find_cached(key)
    t_cache = (time.perf_counter() - t1) * 1000

    if hit:
        out = _public(hit)
        out["cached"] = True
        out["latency_ms"] = {"compile": round(t_compile, 2), "cache_lookup": round(t_cache, 2),
                             "generate": 0.0, "postprocess": 0.0, "total": round(t_compile + t_cache, 2)}
        return JSONResponse(status_code=200, content=out)

    t2 = time.perf_counter()
    img = generator.generate(params, seed, req.size)
    t_gen = (time.perf_counter() - t2) * 1000

    t3 = time.perf_counter()
    gen_id = "gen_" + uuid.uuid4().hex[:12]
    fname = f"{gen_id}.webp"
    img.save(store.FILES_DIR / fname, "WEBP", quality=90)
    t_post = (time.perf_counter() - t3) * 1000

    rec = {
        "id": gen_id, "created_at": store.now_iso(), "params": params, "seed": seed,
        "prompt": compiled["prompt"], "negative": compiled["negative_prompt"],
        "label_ru": compiled["label_ru"], "profile": req.profile, "size": req.size,
        "model": MODEL, "cache_key": key, "cached": False, "file": fname,
        "latency": {"compile": round(t_compile, 2), "cache_lookup": round(t_cache, 2),
                    "generate": round(t_gen, 2), "postprocess": round(t_post, 2),
                    "total": round(t_compile + t_cache + t_gen + t_post, 2)},
    }
    store.insert(rec)
    return JSONResponse(status_code=200, content=_public(rec))


@app.get("/v1/generations")
def list_generations(limit: int = Query(default=12, ge=1, le=100)) -> dict:
    return {"items": [_public(r) for r in store.list_recent(limit)]}


@app.get("/v1/generations/{gen_id}")
def get_generation(gen_id: str) -> dict:
    rec = store.get(gen_id)
    if not rec:
        raise HTTPException(status_code=404, detail={"code": "not_found", "message": "generation not found"})
    return _public(rec)


@app.get("/v1/stats")
def stats() -> dict:
    return store.stats()


@app.get("/files/{name}")
def get_file(name: str) -> FileResponse:
    if "/" in name or "\\" in name or ".." in name:
        raise HTTPException(status_code=400, detail="bad name")
    path = store.FILES_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail="file not found")
    return FileResponse(path, media_type="image/webp")


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
