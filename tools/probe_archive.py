import time
import requests

t = time.time()
try:
    r = requests.get(
        "https://archive.org/advancedsearch.php",
        params={"q": 'sd-turbo OR "stable diffusion"', "fl[]": "identifier", "rows": 8, "output": "json"},
        timeout=25,
    )
    print("search", r.status_code, round(time.time() - t, 1), "s")
    print(r.text[:400])
except Exception as e:  # noqa: BLE001
    print("search ERR", type(e).__name__, round(time.time() - t, 1), "s", str(e)[:120])

t = time.time()
try:
    r = requests.get("https://archive.org/download/", timeout=15, stream=True)
    print("archive.org", r.status_code, round(time.time() - t, 1), "s")
except Exception as e:  # noqa: BLE001
    print("archive.org ERR", type(e).__name__, round(time.time() - t, 1), "s", str(e)[:120])
