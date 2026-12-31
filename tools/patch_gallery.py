import json

P = "services/api/app/static/index.html"
s = open(P, encoding="utf-8").read()

css = """
  .gallery{margin-top:18px}
  .gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin-top:10px}
  .gal figure{margin:0;background:var(--chip);border:1px solid var(--line);border-radius:16px;padding:8px}
  .gal img{width:100%;border-radius:12px;display:block}
  .gal figcaption{font-size:11.5px;color:var(--mut);margin-top:6px;line-height:1.3}
</style>"""
if ".gallery{" not in s:
    s = s.replace("</style>", css, 1)

if 'class="card gallery"' not in s:
    block = """
  <section class="card gallery">
    <h2>Настоящие кадры: sd-turbo, 1 шаг, 512 px, CPU ≈ 14 с</h2>
    <div class="gal">
      <figure><img src="gallery/01.jpg" alt="трапеция, хрусталь, чёрный"><figcaption>трапеция · хрусталь · чёрный · плотное · короткая ручка · золото</figcaption></figure>
      <figure><img src="gallery/02.jpg" alt="трапеция, жемчуг, слоновая кость"><figcaption>трапеция · жемчуг · слоновая кость · плотное · короткая ручка · золото</figcaption></figure>
      <figure><img src="gallery/03.jpg" alt="полумесяц, жемчуг, синий"><figcaption>полумесяц · жемчуг · синий · ажурное · цепочка · серебро</figcaption></figure>
      <figure><img src="gallery/04.jpg" alt="тоут, акрил, синий"><figcaption>тоут · акрил · синий · мозаичное · длинная ручка · чёрный металл</figcaption></figure>
      <figure><img src="gallery/05.jpg" alt="кисет, акрил, слоновая кость"><figcaption>кисет · акрил · слоновая кость · ажурное · цепочка · золото</figcaption></figure>
    </div>
  </section>
</main>"""
    s = s.replace("</main>", block, 1)

s = s.replace(
    "изображения синтезируются детерминированно (заглушка вместо нейросети)",
    "кадры ниже — sd-turbo (локально, CPU); в демо-режиме без сервера работает детерминированная отрисовка",
)

open(P, "w", encoding="utf-8").write(s)
open("docs/index.html", "w", encoding="utf-8").write(s)
print("patched", len(s))
