"""Сводит собранные фото в единый пул: дедуп по md5, глобальные id, контактные листы для разметки."""
import glob, hashlib, json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "tg")
OUT = os.path.join(ROOT, "data", "processed")
SHEETS = os.path.join(OUT, "sheets")
os.makedirs(SHEETS, exist_ok=True)

CHANNELS = ["LuCrystalBag", "myhandmadebags"]
pool, seen = [], {}
for ch in CHANNELS:
    for f in sorted(glob.glob(os.path.join(RAW, ch, "*.jpg"))):
        h = hashlib.md5(open(f, "rb").read()).hexdigest()
        try:
            im = Image.open(f); w, hgt = im.size
        except Exception:
            continue
        if h in seen:
            seen[h]["dups"].append(os.path.basename(f))
            continue
        item = {"id": f"G{len(pool)+1:04d}", "channel": ch, "file": os.path.basename(f),
                "path": os.path.relpath(f, ROOT).replace("\\", "/"), "md5": h, "w": w, "h": hgt, "dups": []}
        seen[h] = item
        pool.append(item)

with open(os.path.join(OUT, "pool.json"), "w", encoding="utf-8") as fh:
    json.dump(pool, fh, ensure_ascii=False, indent=1)

print("unique images:", len(pool), "dups dropped:", sum(len(p["dups"]) for p in pool))
by_ch = {}
for p in pool:
    by_ch[p["channel"]] = by_ch.get(p["channel"], 0) + 1
print("by channel:", by_ch)

# контактные листы 5x4 = 20 плиток, подпись: G-id и файл
COLS, ROWS, TW, TH, CAP = 5, 4, 260, 260, 22
per = COLS * ROWS
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
sheets = []
for s in range(0, len(pool), per):
    chunk = pool[s:s + per]
    sheet = Image.new("RGB", (COLS * TW, ROWS * (TH + CAP)), (245, 245, 245))
    d = ImageDraw.Draw(sheet)
    for i, it in enumerate(chunk):
        im = Image.open(os.path.join(ROOT, it["path"])).convert("RGB")
        im.thumbnail((TW - 8, TH - 8))
        cx, cy = (i % COLS) * TW, (i // COLS) * (TH + CAP)
        sheet.paste(im, (cx + (TW - im.width) // 2, cy + (TH - im.height) // 2))
        d.text((cx + 6, cy + TH + 3), f"{it['id']}  {it['channel'][:6]}  {it['file']}", fill=(20, 20, 20), font=font)
    fn = os.path.join(SHEETS, f"sheet_{s//per+1:02d}.jpg")
    sheet.save(fn, quality=85)
    sheets.append(os.path.relpath(fn, ROOT).replace("\\", "/"))

print("sheets:", len(sheets), sheets[0], "...", sheets[-1])
