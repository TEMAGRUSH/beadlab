"""Хранилище: SQLite для истории и кэша по cache_key (в проде — PostgreSQL + Redis)."""
from __future__ import annotations

import json
import os
import sqlite3
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DB_PATH = Path(os.environ.get("BEADLAB_DB", ROOT / "data" / "app.db"))
FILES_DIR = ROOT / "data" / "generated"

DDL = """
CREATE TABLE IF NOT EXISTS generations (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    params TEXT NOT NULL,
    seed INTEGER NOT NULL,
    prompt TEXT NOT NULL,
    negative TEXT NOT NULL,
    label_ru TEXT NOT NULL,
    profile TEXT NOT NULL,
    size INTEGER NOT NULL,
    model TEXT NOT NULL,
    cache_key TEXT NOT NULL,
    cached INTEGER NOT NULL DEFAULT 0,
    hits INTEGER NOT NULL DEFAULT 0,
    file TEXT NOT NULL,
    latency_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'succeeded'
);
CREATE INDEX IF NOT EXISTS ix_generations_cache_key ON generations(cache_key);
CREATE INDEX IF NOT EXISTS ix_generations_created ON generations(created_at);
"""


def _conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH, timeout=10)
    c.row_factory = sqlite3.Row
    return c


def init_db() -> None:
    with _conn() as c:
        c.executescript(DDL)


def _row(r: sqlite3.Row) -> dict:
    d = dict(r)
    d["params"] = json.loads(d["params"])
    d["model"] = json.loads(d["model"])
    d["latency"] = json.loads(d["latency_json"])
    d["cached"] = bool(d["cached"])
    return d


def find_cached(key: str) -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM generations WHERE cache_key = ? ORDER BY created_at LIMIT 1", (key,)).fetchone()
        if row:
            c.execute("UPDATE generations SET hits = hits + 1 WHERE id = ?", (row["id"],))
            return _row(row)
    return None


def insert(rec: dict) -> None:
    with _conn() as c:
        c.execute(
            """INSERT INTO generations
               (id, created_at, params, seed, prompt, negative, label_ru, profile, size, model,
                cache_key, cached, file, latency_json, status)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (rec["id"], rec["created_at"], json.dumps(rec["params"], ensure_ascii=False), rec["seed"],
             rec["prompt"], rec["negative"], rec["label_ru"], rec["profile"], rec["size"],
             json.dumps(rec["model"], ensure_ascii=False), rec["cache_key"], int(rec["cached"]),
             rec["file"], json.dumps(rec["latency"], ensure_ascii=False), rec.get("status", "succeeded")),
        )


def get(gen_id: str) -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM generations WHERE id = ?", (gen_id,)).fetchone()
        return _row(row) if row else None


def list_recent(limit: int = 20) -> list[dict]:
    with _conn() as c:
        rows = c.execute("SELECT * FROM generations ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [_row(r) for r in rows]


def stats() -> dict:
    with _conn() as c:
        total = c.execute("SELECT COUNT(*) FROM generations").fetchone()[0]
        hits = c.execute("SELECT COALESCE(SUM(hits),0) FROM generations").fetchone()[0]
        uniq = c.execute("SELECT COUNT(DISTINCT cache_key) FROM generations").fetchone()[0]
    return {"total": total, "unique": uniq, "cache_hits": hits}


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
