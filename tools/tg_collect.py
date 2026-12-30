"""Сбор фотографий из публичного Telegram-канала через веб-превью t.me/s/<channel>.

Использование:
    python tools/tg_collect.py stats
    python tools/tg_collect.py download
"""
import json
import os
import re
import sys
import time
import urllib.request

CHANNEL = "LuCrystalBag"
BASE = f"https://t.me/s/{CHANNEL}"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw", "tg", CHANNEL)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read().decode("utf-8", "ignore")


def parse_page(html):
    """Возвращает список сообщений: id, text, photo (url, w, h) при наличии."""
    messages = []
    # режем по контейнерам сообщений
    parts = re.split(r'<div class="tgme_widget_message\b', html)[1:]
    for p in parts:
        m_id = re.search(r'data-post="%s/(\d+)"' % CHANNEL, p)
        if not m_id:
            continue
        mid = int(m_id.group(1))
        text_m = re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', p, re.S)
        text = re.sub(r"<[^>]+>", "", text_m.group(1)).replace("&quot;", '"').replace("&amp;", "&").replace("&#39;", "'") if text_m else ""
        photos = []
        for pm in re.finditer(r'tgme_widget_message_photo_wrap[^"]*"[^>]*style="width:(\d+)px;background-image:url\(\'([^\']+)\'\)"', p):
            w = int(pm.group(1))
            url = pm.group(2)
            photos.append({"url": url, "w": w})
        # соотношение сторон из padding-top
        ratios = re.findall(r'tgme_widget_message_photo" style="padding-top:([\d.]+)%"', p)
        for i, r in enumerate(ratios):
            if i < len(photos):
                photos[i]["h"] = int(round(photos[i]["w"] * float(r) / 100.0))
        has_video = "tgme_widget_message_video" in p or "tgme_widget_message_roundvideo" in p
        messages.append({"id": mid, "text": text.strip()[:300], "photos": photos, "video": has_video})
    return messages


def crawl():
    all_msgs = {}
    url = BASE
    seen = set()
    for page_no in range(200):
        html = get(url)
        msgs = parse_page(html)
        new = [m for m in msgs if m["id"] not in seen]
        for m in new:
            all_msgs[m["id"]] = m
            seen.add(m["id"])
        print(f"page {page_no}: +{len(new)} posts, total {len(all_msgs)}", flush=True)
        if not new:
            break
        before = min(m["id"] for m in new)
        if before <= 1:
            break
        url = f"{BASE}?before={before}"
        time.sleep(1.0)
    return [all_msgs[k] for k in sorted(all_msgs)]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "stats"
    msgs = crawl()
    photo_msgs = [m for m in msgs if m["photos"]]
    n_photos = sum(len(m["photos"]) for m in msgs)
    print(f"\nposts total: {len(msgs)}  (id {min(m['id'] for m in msgs)}..{max(m['id'] for m in msgs)})")
    print(f"posts with photos: {len(photo_msgs)}, photos total: {n_photos}")
    print(f"posts with video: {sum(1 for m in msgs if m['video'])}")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "posts.json"), "w", encoding="utf-8") as f:
        json.dump(msgs, f, ensure_ascii=False, indent=1)
    if mode == "stats":
        for m in photo_msgs[:5]:
            print(m["id"], [p["w"] for p in m["photos"]], m["text"][:60].replace("\n", " "))
        return
    # download
    n_ok = 0
    for m in photo_msgs:
        for i, ph in enumerate(m["photos"]):
            fn = f"{m['id']}_{i}.jpg"
            path = os.path.join(OUT, fn)
            if os.path.exists(path) and os.path.getsize(path) > 10000:
                n_ok += 1
                continue
            try:
                req = urllib.request.Request(ph["url"], headers=UA)
                data = urllib.request.urlopen(req, timeout=60).read()
                with open(path, "wb") as f:
                    f.write(data)
                n_ok += 1
                time.sleep(0.7)
            except Exception as e:
                print("fail", fn, type(e).__name__, e)
        print(f"post {m['id']}: total saved {n_ok}", flush=True) if m["id"] % 25 == 0 else None
    print("saved:", n_ok)


if __name__ == "__main__":
    main()
