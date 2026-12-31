# Как получить настоящие кадры: модель sd-turbo на этой машине

На машине, где запускается сервис, CDN HuggingFace не отдаёт большие файлы (таймаут), поэтому
модель скачивается на любой машине с нормальным интернетом и переносится папкой. Дальше сервис
подхватывает её сам — код уже готов (`services/api/app/backends.py`).

## 1. Что скачать (≈ 2,58 ГБ, 12 файлов)

Со страницы https://huggingface.co/stabilityai/sd-turbo/tree/main :

| Файл | Размер |
|---|---|
| `model_index.json` | < 1 КБ |
| `scheduler/scheduler_config.json` | < 1 КБ |
| `tokenizer/merges.txt` | 0,5 МБ |
| `tokenizer/special_tokens_map.json` | < 1 КБ |
| `tokenizer/tokenizer_config.json` | < 1 КБ |
| `tokenizer/vocab.json` | 1,1 МБ |
| `text_encoder/config.json` | < 1 КБ |
| `text_encoder/model.fp16.safetensors` | 680,8 МБ |
| `unet/config.json` | < 1 КБ |
| `unet/diffusion_pytorch_model.fp16.safetensors` | 1731,9 МБ |
| `vae/config.json` | < 1 КБ |
| `vae/diffusion_pytorch_model.fp16.safetensors` | 167,3 МБ |

Структура папок должна сохраниться: `sd-turbo/unet/...`, `sd-turbo/vae/...` и т.д.

## 2. Как скачать

**Вариант A — скриптом (если на той машине есть Python):**

```bat
pip install huggingface_hub
python tools/dl_model.py stabilityai/sd-turbo C:\models\sd-turbo fp16
```

Скрипт лежит в репозитории (`tools/dl_model.py`), качает только нужные файлы и раскладывает по папкам.

**Вариант B — руками в браузере:** на странице файлов нажимать «Download» у каждого из 12 файлов,
сохраняя пути (`unet/`, `vae/`, `text_encoder/`, `tokenizer/`, `scheduler/`).

**Вариант C — git:**

```bat
git lfs install
git clone https://huggingface.co/stabilityai/sd-turbo
```

Скачает всё, включая fp32-веса и картинки (~7 ГБ) — тоже рабочий вариант.

## 3. Куда положить

`C:\models\sd-turbo` (лучше без пробелов и кириллицы в пути). Папку можно принести на флешке или через облако.

## 4. Проверить до запуска сайта

```bat
python tools/check_model.py C:\models\sd-turbo
```

Скрипт проверит наличие файлов, загрузит модель, сгенерирует один кадр 512 px и напечатает
время загрузки и генерации. Результат — `data/generated/check_real.jpg`.

## 5. Включить в сервисе

```bat
set BEADLAB_MODEL=C:\models\sd-turbo
set BEADLAB_STEPS=1
set BEADLAB_GUIDANCE=0.0
python -m uvicorn app.main:app --app-dir services/api --port 8000
```

или прописать эти три строки в `start_api.bat` перед запуском uvicorn.
В шапке конфигуратора бейдж сменится на «API · локальный сервер», а в `/healthz` будет
`model.id = sd-turbo`.

## 6. Чего ожидать по скорости

- sd-turbo, 1 шаг, 512 px, 16 ядер CPU: ориентировочно **15–60 с на кадр** (замер покажет `check_model.py`).
- Это в 20–70 раз медленнее цели ТЗ (0,5 с) — на CPU иначе не бывает; целевые p95 ≤ 0,8 с достигаются
  на GPU с INT8/TensorRT.
- Первая генерация дольше: модель грузится в память (~5 ГБ RAM в fp32).

## 7. Если хочется ровно как в ADR-001 (SD 1.5 + LCM-LoRA)

```bat
python tools/dl_model.py stable-diffusion-v1-5/stable-diffusion-v1-5 C:\models\sd15 fp16
python tools/dl_model.py latent-consistency/lcm-lora-sdv1-5 C:\models\lcm-lora fp32
set BEADLAB_MODEL=C:\models\sd15
set BEADLAB_LORA=C:\models\lcm-lora\pytorch_lora_weights.safetensors
set BEADLAB_STEPS=4
set BEADLAB_GUIDANCE=1.5
```

Файлы: ~2,1 ГБ (SD 1.5 fp16) + 135 МБ (LCM-LoRA).

## 8. Если HuggingFace не отдаёт файлы (как на этой машине)

Проверено: CDN HF и ModelScope режут соединения после ~15 КБ. Рабочий обход — зеркало на archive.org:

- слепок `stabilityai/sd-turbo`: https://archive.org/details/iaai-hf-stabilityai-sd-turbo
- скрипт качает нужные 12 файлов 48 потоками с докачкой: `python tools/dl_archive.py`
- результат: `data/models/sd-turbo`, скорость 2–8 МБ/с, вся загрузка ~17 минут

`start_api.bat` уже указывает на эту папку. Проверка: `python tools/check_model.py data/models/sd-turbo`.
