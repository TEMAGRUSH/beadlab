import json
import requests

queries = ['title:(sd-turbo) OR identifier:(sd-turbo)', 'identifier:(stable-diffusion*)', 'title:(stable diffusion model)']
for q in queries:
    try:
        r = requests.get(
            "https://archive.org/advancedsearch.php",
            params={"q": q, "fl[]": ["identifier", "title", "item_size"], "rows": 10, "output": "json", "sort[]": "item_size desc"},
            timeout=25,
        )
        d = r.json()["response"]
        print("Q:", q, "found", d["numFound"])
        for doc in d["docs"][:10]:
            print("   ", doc.get("identifier"), "|", str(doc.get("title"))[:60], "|", round((doc.get("item_size") or 0) / 1e9, 2), "GB")
    except Exception as e:  # noqa: BLE001
        print("ERR", q, type(e).__name__, str(e)[:100])
