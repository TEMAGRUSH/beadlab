import os
import tempfile

_DB = os.path.join(tempfile.gettempdir(), "beadlab_test.db")
if os.path.exists(_DB):
    os.remove(_DB)  # чистая база на каждый прогон тестов
os.environ["BEADLAB_DB"] = _DB

from fastapi.testclient import TestClient  # noqa: E402

from app import compiler  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)

PARAMS = {"silhouette": "trapezoid", "material": "crystal", "palette": "black",
          "weave": "dense", "handle": "short", "hardware": "gold"}


def test_dictionary_counts():
    c = compiler.counts()
    assert c["mvp"] == 4096
    assert c["full"] == 12800


def test_compiler_is_deterministic():
    a = compiler.compile_prompt(PARAMS)
    b = compiler.compile_prompt(dict(PARAMS))
    assert a == b
    assert "black crystal beads" in a["prompt"]
    assert "dense bead weave" in a["prompt"]
    assert a["seed"] == b["seed"]


def test_compiler_rejects_unknown_value():
    bad = dict(PARAMS, material="gold")
    try:
        compiler.compile_prompt(bad)
        assert False, "expected ValueError"
    except ValueError as e:
        assert "material" in str(e)


def test_generation_and_cache_hit():
    r1 = client.post("/v1/generations", json={"params": PARAMS})
    assert r1.status_code == 200, r1.text
    j1 = r1.json()
    assert j1["cached"] is False
    assert j1["seed"] > 0
    assert j1["image_url"].endswith(".webp")

    r2 = client.post("/v1/generations", json={"params": PARAMS})
    j2 = r2.json()
    assert j2["cached"] is True
    assert j2["id"] == j1["id"]


def test_validation_error():
    bad = dict(PARAMS, palette="pink")
    r = client.post("/v1/generations", json={"params": bad})
    assert r.status_code == 422


def test_history_contains_item():
    r = client.get("/v1/generations?limit=5")
    assert r.status_code == 200
    assert len(r.json()["items"]) >= 1
