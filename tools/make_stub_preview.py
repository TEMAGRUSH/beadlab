import httpx, io
from PIL import Image, ImageDraw, ImageFont

B = "http://127.0.0.1:8000"
combos = [
    {"silhouette": "trapezoid", "material": "crystal", "palette": "black", "weave": "dense", "handle": "short", "hardware": "gold"},
    {"silhouette": "half_moon", "material": "pearl", "palette": "ivory", "weave": "open", "handle": "chain", "hardware": "silver"},
    {"silhouette": "tote", "material": "acrylic", "palette": "blue", "weave": "mosaic", "handle": "long", "hardware": "gunmetal"},
    {"silhouette": "pouch", "material": "faceted", "palette": "red", "weave": "brick", "handle": "short", "hardware": "rose_gold"},
]
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 15)
TW = 320
sheet = Image.new("RGB", (TW * 4, TW + 46), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for i, p in enumerate(combos):
    j = httpx.post(B + "/v1/generations", json={"params": p}, timeout=30).json()
    img = Image.open(io.BytesIO(httpx.get(B + j["image_url"], timeout=30).content)).convert("RGB").resize((TW, TW))
    sheet.paste(img, (i * TW, 0))
    d.text((i * TW + 8, TW + 6), j["label_ru"], fill=(20, 20, 20), font=font)
    d.text((i * TW + 8, TW + 24), f"seed {j['seed']} · {j['latency_ms']['total']} мс · cached={j['cached']}", fill=(110, 110, 110), font=font)
sheet.save("data/generated/_stub_preview.png")
print("saved", sheet.size)
print(httpx.get(B + "/v1/stats").json())
