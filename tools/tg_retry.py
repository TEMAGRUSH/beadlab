import json, os, time, urllib.request, sys
CH = "LuCrystalBag"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
OUT = "data/raw/tg/LuCrystalBag"
msgs = json.load(open(os.path.join(OUT, "posts.json"), encoding="utf-8"))
todo = []
for m in msgs:
    for i, ph in enumerate(m["photos"]):
        fn = f"{m['id']}_{i}.jpg"
        p = os.path.join(OUT, fn)
        if not (os.path.exists(p) and os.path.getsize(p) > 10000):
            todo.append((fn, p, ph["url"]))
print("to fetch:", len(todo))
ok = 0
for fn, p, url in todo:
    for attempt in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            open(p, "wb").write(data)
            ok += 1
            print("ok", fn, len(data) // 1024, "KB", flush=True)
            break
        except Exception as e:
            print("retry", fn, attempt, type(e).__name__)
            time.sleep(3 + 3 * attempt)
    time.sleep(2.0)
print("fetched:", ok)
