import csv, json, os, random
from PIL import Image, ImageDraw, ImageFont

rows = [r for r in csv.DictReader(open("data/processed/clip_scores.csv", encoding="utf-8")) if float(r["p_bag"]) >= 0.5]
pool = {p["id"]: p for p in json.load(open("data/processed/pool.json", encoding="utf-8"))}
os.makedirs("data/processed/candidates", exist_ok=True)
random.seed(7)
sample = random.sample(rows, 20)
TW = TH = 260
CAP = 22
COLS = 5
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
sheet = Image.new("RGB", (COLS * TW, 4 * (TH + CAP)), (245, 245, 245))
d = ImageDraw.Draw(sheet)
for i, r in enumerate(sample):
    p = pool[r["id"]]
    im = Image.open(p["path"]).convert("RGB")
    im.thumbnail((TW - 8, TH - 8))
    cx, cy = (i % COLS) * TW, (i // COLS) * (TH + CAP)
    sheet.paste(im, (cx + (TW - im.width) // 2, cy + (TH - im.height) // 2))
    d.text((cx + 6, cy + TH + 3), f"{r['id']} p={r['p_bag']} {r['mat_top']}", fill=(20, 20, 20), font=font)
sheet.save("data/processed/candidates/sample_20.jpg", quality=86)
print("candidates:", len(rows))
