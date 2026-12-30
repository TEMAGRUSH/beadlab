"""Zero-shot фильтр CLIP: сумка / не сумка + материал, по собранному пулу."""
import json, os, csv
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pool = json.load(open(os.path.join(ROOT, "data", "processed", "pool.json"), encoding="utf-8"))

BAG = ["a product photo of a beaded handbag", "a handmade bag made of beads", "a pearl beaded purse",
       "a crystal beaded clutch bag", "a beaded bag with a chain strap"]
NOT = ["hands sewing fabric lining", "a screenshot of a messenger chat", "a price card with text",
       "a woman posing with a bag", "a photo of a dog", "a beaded phone charm", "a beaded necktie",
       "a Christmas tree decoration", "close-up of beads and fishing line", "a sewing pattern drawing"]
MAT = {
    "pearl": ["a bag made of white pearl beads", "a pearl beaded bag"],
    "crystal": ["a bag made of shiny faceted crystal beads", "a crystal beaded bag"],
    "acrylic": ["a bag made of matte plastic acrylic beads", "an acrylic beaded bag"],
    "faceted": ["a bag made of faceted glass beads"],
}

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
proc = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
model.eval()

def txt(prompts):
    t = proc(text=prompts, return_tensors="pt", padding=True)
    with torch.no_grad():
        f = model.get_text_features(**t).pooler_output
    return f / f.norm(dim=-1, keepdim=True)

f_bag, f_not = txt(BAG), txt(NOT)
f_mat = {k: txt(v) for k, v in MAT.items()}
logit_scale = model.logit_scale.exp().item()

rows = []
for i, it in enumerate(pool):
    img = Image.open(os.path.join(ROOT, it["path"])).convert("RGB")
    x = proc(images=img, return_tensors="pt")
    with torch.no_grad():
        f = model.get_image_features(**x).pooler_output
        f = f / f.norm(dim=-1, keepdim=True)
        s_bag = (logit_scale * f @ f_bag.T).max().item()
        s_not = (logit_scale * f @ f_not.T).max().item()
        p_bag = torch.softmax(torch.tensor([s_bag, s_not]), dim=0)[0].item()
        sm = {k: (logit_scale * f @ v.T).max().item() for k, v in f_mat.items()}
        pmat = torch.softmax(torch.tensor(list(sm.values())), dim=0)
        mat = {k: round(v, 3) for k, v in zip(sm.keys(), pmat.tolist())}
    rows.append({"id": it["id"], "channel": it["channel"], "file": it["file"], "p_bag": round(p_bag, 3),
                 "mat_top": max(mat, key=mat.get), "mat_p": max(mat.values())})
    if i % 20 == 0:
        print(i, rows[-1], flush=True)

out = os.path.join(ROOT, "data", "processed", "clip_scores.csv")
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
n_bag = sum(1 for r in rows if r["p_bag"] >= 0.5)
print("total", len(rows), "bag>=0.5:", n_bag)
