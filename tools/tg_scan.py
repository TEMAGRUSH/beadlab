"""Быстрый обзор публичных каналов через t.me/s/<name>: посты, фото, видео, заголовок."""
import re, sys, json, urllib.request, time

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def probe(name):
    out = {"channel": name}
    try:
        html = get(f"https://t.me/s/{name}")
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {str(e)[:60]}"
        return out
    out["bytes"] = len(html)
    t = re.search(r'<meta property="og:title" content="([^"]*)"', html)
    d = re.search(r'<meta property="og:description" content="([^"]*)"', html)
    out["title"] = t.group(1) if t else ""
    out["desc"] = (d.group(1)[:140] if d else "")
    posts = sorted(set(int(x) for x in re.findall(r'data-post="%s/(\d+)"' % re.escape(name), html)))
    out["posts_first_page"] = len(posts)
    out["id_range"] = [posts[0], posts[-1]] if posts else None
    out["photos_first_page"] = html.count("tgme_widget_message_photo_wrap")
    out["videos_first_page"] = html.count("tgme_widget_message_video")
    out["subscribers"] = (re.search(r'tgme_channel_info_counter[^>]*><span class="counter_value">([^<]+)', html) or [None, ""])[1] if "counter_value" in html else ""
    return out


if __name__ == "__main__":
    names = sys.argv[1:]
    res = []
    for n in names:
        r = probe(n)
        res.append(r)
        print(json.dumps(r, ensure_ascii=False))
        time.sleep(1.2)
    print("\nSUMMARY")
    for r in res:
        if "error" in r:
            print(f"{r['channel']:<28} ERROR {r['error']}")
        else:
            print(f"{r['channel']:<28} posts~{r['posts_first_page']:<3} photos~{r['photos_first_page']:<3} videos~{r['videos_first_page']:<3} | {r['title'][:50]}")
