# BeadLab — генеративный конфигуратор аксессуаров из бусин

Веб-сервис с интерактивным конфигуратором: пользователь выбирает шесть параметров изделия и получает изображение варианта за секунду. Основа — магистерская диссертация по теме № 20 «Исследование быстрых алгоритмов в задачах машинного зрения».

**Статус:** этап 0 (оформление) закрыт; сервис работает, и в нём уже настоящая модель: **sd-turbo** (1 шаг, 512 px) крутится локально на CPU — около 14 с на кадр.

**Демо в браузере:** https://temagrush.github.io/beadlab/ — статическая версия (промпт-компилятор и отрисовка работают прямо в браузере, без сервера).

**Настоящая модель:** как скачать sd-turbo и включить её в сервисе — `docs/model-download.md` (переменные `BEADLAB_MODEL`, `BEADLAB_STEPS`, `BEADLAB_GUIDANCE`).

![Конфигуратор BeadLab](docs/screenshots/ui.png)

## Быстрый старт

```bat
start_api.bat
```

или вручную:

```bash
cd services/api
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000
```

Конфигуратор — http://127.0.0.1:8000/, OpenAPI — http://127.0.0.1:8000/docs, тесты — `python -m pytest tests`.

## Что уже есть

| Артефакт | Где | Статус |
|---|---|---|
| Техническое задание, версия 1.1 (11 разделов, 4 приложения, 27 таблиц, 4 схемы) | [docs/tz/ТЗ_BeadLab_веб-сервис_v1.1.docx](docs/tz/ТЗ_BeadLab_веб-сервис_v1.1.docx) | готово |
| Решение по базовой модели (ADR-001) | [docs/adr/0001-base-model.md](docs/adr/0001-base-model.md) | принято |
| Конфиг обучения LoRA (SD 1.5) | [configs/lora_sd15.yaml](configs/lora_sd15.yaml) | черновик |
| Контрольные промпты для обучения | [configs/sample_prompts.txt](configs/sample_prompts.txt) | готово |
| Сборка ТЗ и схем | `tools/build_tz.js`, `tools/make_figs.py`, `tools/figs/` | готово |
| Каркас сервиса: компилятор промпта, API, кэш, история, конфигуратор (заглушка генератора) | `services/api/` | работает, 6 тестов |
| Сырьё датасета из Telegram-каналов | `data/raw/tg/` | 327 фото, разметка начата |

## Зафиксированные решения

- **База:** SD 1.5 (официальный чекпойнт), LoRA только в attention-слоях UNet, ранг 8, alpha 16, текстовый энкодер заморожен, триггер-токены не используются.
- **Разрешение:** 512 px — основное; 768 px — только ветка `quality` и фактор эксперимента.
- **Профили:** `fast` (LoRA + LCM-LoRA, 4 шага, INT8, ONNX Runtime / TensorRT), `quality` (25 шагов, FP16), `geometry` (`fast` + готовый ControlNet для SD 1.5 по маске силуэта, 4–8 шагов).
- **Нижняя граница:** cGAN/pix2pix. **Второй кандидат для RQ1:** SDXL-Turbo (вне продуктовых профилей).
- **Целевые пороги:** p95 ≤ 0,8 с, ΔFID ≤ 15 %, 10 RPS с деградацией p95 ≤ 20 %, p95 кэша ≤ 150 мс.

## Структура репозитория

```
.
├── README.md
├── .gitignore
├── configs/                  # конфиги обучения и инференса
│   ├── lora_sd15.yaml
│   └── sample_prompts.txt
├── docs/
│   ├── adr/                  # архитектурные решения (ADR)
│   │   └── 0001-base-model.md
│   └── tz/                   # техническое задание
│       └── ТЗ_BeadLab_веб-сервис_v1.1.docx
├── tools/                    # сборка документации и схем (не входит в рантайм)
│   ├── build_tz.js
│   ├── make_figs.py
│   └── figs/
├── services/
│   └── api/                  # FastAPI: компилятор, кэш, история, конфигуратор (static/index.html)
│       ├── app/compiler.py   # DSL -> prompt/negative/seed/маска, cache_key
│       ├── app/generator.py  # заглушка генератора (детерминированная картинка по seed)
│       ├── app/store.py      # SQLite: история и кэш
│       ├── app/main.py       # эндпоинты /v1/*
│       ├── app/static/index.html
│       └── tests/test_api.py
└── (планируется) services/worker, apps/web, bench, deploy, data/
```

Каталоги `apps/`, `services/`, `packages/`, `bench/`, `deploy/`, `data/` создаются по мере готовности этапов 2–7 (см. таблицу 21 ТЗ).

## Пересобрать ТЗ

```powershell
$env:NODE_PATH="C:\Users\mew_0\.accio\accounts\7102638923\agents\DID-82AD6B-1882AD6BU1797458-240982fab0cc9ae44a0f-FA97CC\agent-core\skills\docx\node_modules"
node tools/build_tz.js
```

Схемы: `python tools/make_figs.py` (matplotlib, PNG в `tools/figs/`).

## Ближайшие шаги

1. Закрыть разметку датасета (фильтр + ручная проверка), собрать сплит 80/10/10.
2. Обучение `beads-v1` по `configs/lora_sd15.yaml` (нужна GPU), выбор версии по CLIPScore.
3. Подключить реального генератора в `services/api/app/generator.py` вместо заглушки.

## Запуск каркаса сервиса

```powershell
python -m pip install -r services/api/requirements.txt
python -m uvicorn app.main:app --app-dir services/api --port 8000
# конфигуратор: http://127.0.0.1:8000/   OpenAPI: http://127.0.0.1:8000/docs
python -m pytest services/api/tests -q
```
