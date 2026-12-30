import re, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "ignore")

html = get("https://t.me/s/LuCrystalBag")
print("bytes:", len(html))
posts = re.findall(r'data-post="LuCrystalBag/(\d+)"', html)
print("posts on page:", len(set(posts)), "range:", min(map(int, posts)), max(map(int, posts)))
print("photo wraps:", html.count("tgme_widget_message_photo_wrap"))
print("video thumbs:", html.count("tgme_widget_message_video_thumb"))
print("round videos:", html.count("tgme_widget_message_roundvideo"))
m = re.findall(r"background-image:url\('([^']+)'\)", html)
print("bg images:", len(m))
for u in m[:3]:
    print(" ", u[:110])
print("sample photo url:", (m[0][:200] if m else "none"))
