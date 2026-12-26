import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

plt.rcParams["font.family"] = "DejaVu Sans"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(OUT, exist_ok=True)

NAVY = "#12234A"
BLUE_E = "#1F3864"
LINE = "#33415C"


def box(ax, x0, y0, x1, y1, title, body=None, fc="#EAF0F8", ec=BLUE_E,
        tsize=11.4, bsize=10.0, lw=1.5, tc=NAVY):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0,
                                boxstyle="round,pad=0,rounding_size=0.12",
                                linewidth=lw, edgecolor=ec, facecolor=fc, zorder=2))
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    lines = body.split("\n") if body else []
    n = len(lines)
    title_h = 0.50
    body_h = 0.32 * n
    total = title_h + body_h
    top = cy + total / 2.0
    ax.text(cx, top - title_h / 2.0, title, ha="center", va="center",
            fontsize=tsize, fontweight="bold", color=tc, zorder=3)
    for i, ln in enumerate(lines):
        ax.text(cx, top - title_h - 0.16 - 0.32 * i, ln, ha="center", va="center",
                fontsize=bsize, color="#1B1B1B", zorder=3)


def arrow(ax, p0, p1, label=None, ls="-", rad=0.0, color=LINE, lw=1.4,
          lpos=0.5, loff=(0, 0), fs=9.2, lcolor=None):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=13,
                                 linewidth=lw, color=color, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=1, shrinkB=1, zorder=1))
    if label:
        mx = p0[0] + (p1[0] - p0[0]) * lpos + loff[0]
        my = p0[1] + (p1[1] - p0[1]) * lpos + loff[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=fs,
                color=lcolor or color, zorder=4,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.95))


# ---------------------------------------------------------------- Figure 1
def fig_arch():
    fig, ax = plt.subplots(figsize=(9.6, 6.9), dpi=220)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10.6)
    ax.axis("off")

    # row 1
    box(ax, 0.20, 8.95, 5.05, 10.35, "Браузер · React SPA",
        "конфигуратор, превью,\nпрогресс задачи, история", fc="#E8EEF8")
    box(ax, 6.20, 8.95, 11.20, 10.35, "API · FastAPI",
        "валидация, сессии, rate limit,\nсборка payload задачи", fc="#E8EEF8")
    box(ax, 12.05, 8.95, 15.85, 10.35, "Компилятор промпта",
        "DSL → prompt + negative\n+ seed + маска силуэта", fc="#F2F5FA")

    # row 2
    box(ax, 6.20, 6.55, 10.05, 7.95, "Redis · кэш",
        "sha256(параметры + версии),\nTTL 30 дней, single-flight", fc="#FFF4DE", ec="#9C6B10")
    box(ax, 11.30, 6.55, 15.85, 7.95, "PostgreSQL",
        "история, пресеты, реестр,\nпрогоны экспериментов", fc="#F0F0F0", ec="#4A4A4A")

    # row 3
    box(ax, 6.20, 4.15, 10.05, 5.55, "Очередь · Celery",
        "приоритеты, лимиты, ретраи,\ndead-letter", fc="#FFF4DE", ec="#9C6B10")
    box(ax, 11.30, 4.15, 15.85, 5.55, "S3 / MinIO + CDN",
        "изображения и версии,\nподписанные URL", fc="#F0F0F0", ec="#4A4A4A")

    # row 4
    box(ax, 5.30, 1.15, 10.95, 3.05, "GPU-воркер",
        "ONNX Runtime / TensorRT · INT8\nLoRA (материал) + LCM/Turbo, 1–4 шага\nControlNet (маска) · батчинг",
        fc="#FBE7E2", ec="#8E3325")
    box(ax, 11.80, 1.45, 15.85, 2.85, "Реестр моделей",
        "model_id, версии LoRA,\nпрофили качества", fc="#F0F0F0", ec="#4A4A4A")

    arrow(ax, (5.05, 9.65), (6.20, 9.65), "HTTPS / JSON", loff=(0, 0.30), fs=9)
    arrow(ax, (11.20, 9.65), (12.05, 9.65))
    arrow(ax, (8.20, 8.95), (8.20, 7.95), "get / set", loff=(0.62, 0), fs=9)
    arrow(ax, (10.85, 8.95), (13.10, 7.95), "запись истории", loff=(0.50, 0.28), fs=9, lpos=0.55)
    arrow(ax, (8.10, 6.55), (8.10, 5.55), "miss → enqueue", loff=(0.95, 0), fs=9)
    arrow(ax, (8.10, 4.15), (8.10, 3.05), "задача + prompt", loff=(-0.95, 0), fs=9)
    arrow(ax, (10.60, 3.05), (12.10, 4.15), "результат", loff=(-0.20, 0.22), fs=9)
    arrow(ax, (11.80, 2.15), (10.95, 2.15), "веса", loff=(0, 0.28), fs=9)
    arrow(ax, (5.30, 1.95), (6.20, 6.72), "запись в кэш", ls=(0, (4, 3)), rad=-0.30,
          loff=(-1.05, -0.35), fs=9, lpos=0.50)
    arrow(ax, (6.60, 7.95), (3.70, 8.95), "hit: ≤ 150 мс", ls=(0, (4, 3)), rad=0.18,
          loff=(-1.45, 0.30), fs=9)

    ax.text(0.20, 0.52, "Сплошная линия — путь запроса; пунктир — возврат артефактов и запись в кэш.",
            fontsize=8.8, color="#3A3A3A", ha="left")
    ax.text(0.20, 0.14, "S3/CDN отдаёт готовое изображение браузеру по подписанной ссылке.",
            fontsize=8.8, color="#3A3A3A", ha="left")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(os.path.join(OUT, "fig1_architecture.png"), dpi=220, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 2
def fig_budget():
    fig, ax = plt.subplots(figsize=(9.6, 3.6), dpi=220)
    stages = [
        ("Сеть + препроцессинг", 50, "#B9C7E2"),
        ("Инференс GPU (1–4 шага, INT8)", 500, "#E0A48F"),
        ("Постобработка (WebP, метаданные)", 50, "#B9C7E2"),
        ("Передача изображения (CDN)", 100, "#9FB4D8"),
        ("Накладные расходы оркестрации", 30, "#D8D8D8"),
    ]
    n = len(stages)
    left = 0
    for i, (name, val, col) in enumerate(stages):
        y = n - i - 1
        ax.barh(y, val, left=left, height=0.58, color=col, edgecolor="white", linewidth=1.2)
        ax.text(left + val + 12, y, f"{val} мс", ha="left", va="center", fontsize=10.0,
                fontweight="bold", color=NAVY)
        left += val
    total = left
    ax.axvline(total, color=NAVY, linewidth=1.8)
    ax.text(total - 10, n - 0.36, f"итого {total} мс ≈ 0,73 с  ·  запас до порога 70 мс", ha="right", va="center",
            fontsize=10.2, color=NAVY, fontweight="bold")
    ax.axvline(800, color="#B03A2E", linewidth=1.6, linestyle=(0, (5, 3)))
    ax.text(806, n - 0.36, "порог приёмки\np95 = 0,8 с", ha="left", va="center", fontsize=9.2, color="#B03A2E")
    ax.set_xlim(0, 940)
    ax.set_ylim(-0.6, n - 0.05)
    ax.set_yticks(range(n))
    ax.set_yticklabels([s[0] for s in reversed(stages)], fontsize=9.6, color="#1B1B1B")
    ax.tick_params(axis="y", length=0)
    ax.set_xticks([0, 100, 200, 300, 400, 500, 600, 700, 800, 900])
    ax.tick_params(axis="x", labelsize=9, colors="#3A3A3A")
    ax.set_xlabel("время от нажатия «Сгенерировать» до отрисованного превью, мс", fontsize=9.6, color="#3A3A3A")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#7A7A7A")
    ax.grid(axis="x", color="#E3E3E3", lw=0.7)
    ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.335, right=0.985, top=0.97, bottom=0.19)
    fig.savefig(os.path.join(OUT, "fig2_budget.png"), dpi=220, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 3
def fig_states():
    fig, ax = plt.subplots(figsize=(9.6, 4.5), dpi=220)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8.9)
    ax.axis("off")

    # entry + decision
    box(ax, 0.10, 5.30, 2.40, 6.50, "POST /v1/\ngenerations", None, fc="#E8EEF8", tsize=10.0)

    cx, cy, hw, hh = 4.20, 5.90, 1.05, 0.95
    ax.add_patch(Polygon([(cx - hw, cy), (cx, cy + hh), (cx + hw, cy), (cx, cy - hh)],
                         closed=True, facecolor="#FFF4DE", edgecolor="#9C6B10", lw=1.5, zorder=2))
    ax.text(cx, cy, "cache\nhit?", ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY, zorder=3)

    # cached branch (top-right)
    box(ax, 3.00, 7.45, 7.60, 8.62, "200 OK · cached: true",
        "≤ 150 мс, изображение из CDN", fc="#E4F1E4", ec="#2E6B34", tsize=10.5, bsize=9.2)

    # main flow
    box(ax, 7.60, 5.30, 10.10, 6.50, "QUEUED", "ожидает слот GPU", fc="#E8EEF8", tsize=10.5, bsize=9.2)
    box(ax, 11.10, 5.30, 13.70, 6.50, "RUNNING", "инференс на воркере", fc="#E8EEF8", tsize=10.5, bsize=9.2)
    box(ax, 10.10, 0.55, 15.90, 2.35, "SUCCEEDED",
        "артефакт в S3, запись history и кэша,\nответ 200 (или 202 → SSE), замер latency",
        fc="#E4F1E4", ec="#2E6B34", tsize=10.5, bsize=9.2)

    # failure / rejection (left-bottom)
    box(ax, 5.20, 0.55, 9.30, 2.05, "FAILED", "OOM, таймаут, ошибка рантайма",
        fc="#FBE7E2", ec="#8E3325", tsize=10.5, bsize=9.2)
    box(ax, 0.20, 1.15, 3.80, 2.75, "REJECTED",
        "429 queue_full / rate_limited,\nзаголовок Retry-After", fc="#FBE7E2", ec="#8E3325", tsize=10.5, bsize=9.0)

    arrow(ax, (2.40, 5.90), (3.15, 5.90))
    arrow(ax, (4.20, 6.85), (4.20, 7.45), "hit", loff=(0.40, 0.0), fs=9.2)
    arrow(ax, (5.25, 5.90), (7.60, 5.90), "miss", loff=(0, 0.28), fs=9.2)
    arrow(ax, (10.10, 5.90), (11.10, 5.90), "слот свободен", loff=(0.0, 0.32), fs=9.2)
    arrow(ax, (12.60, 5.30), (12.60, 2.35), "успех", loff=(0.55, 0), fs=9.2)
    arrow(ax, (11.40, 5.30), (8.90, 2.05), "ошибка рантайма", loff=(0.75, 0.45), fs=9.2)
    # retry back to QUEUED (dashed)
    arrow(ax, (8.60, 2.05), (9.65, 5.30), "", ls=(0, (4, 3)), rad=0.0)
    ax.text(9.95, 3.30, "повтор,\nне более 2 попыток", ha="left", va="center", fontsize=8.8, color=LINE,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.95), zorder=4)
    # queue rejected
    arrow(ax, (7.60, 5.45), (3.80, 2.60), "очередь переполнена\nили превышен лимит", loff=(-0.70, -0.35), fs=8.8, lpos=0.55)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(os.path.join(OUT, "fig3_states.png"), dpi=220, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 4
def fig_gantt():
    fig, ax = plt.subplots(figsize=(9.6, 4.6), dpi=220)
    tasks = [
        ("Обзор литературы, постановка", 1, 2),                       # 1-2
        ("Датасет и параметрическая разметка", 2, 4),                 # 2-4
        ("Базовая модель, LoRA, базовая линия", 3, 5),                # 3-5
        ("Ускорение (LCM/Turbo, INT8, рантаймы), ablation", 4, 8),    # 4-8
        ("Каркас сервиса: API, конфигуратор, кэш", 6, 7),             # 6-7
        ("GPU-воркер, интеграция модели, история", 7, 8),             # 7-8
        ("MVP: очередь, лимиты, админ-панель, демо", 8, 9),           # 8-9
        ("Нагрузочные испытания, отчёт по деградации", 9, 10),         # 9-10
        ("Текст диссертации, подготовка защиты", 10, 12),             # 10-12
    ]
    cols = ["#B9C7E2"] * 4 + ["#E0A48F"] * 4 + ["#B9C7E2"]
    n = len(tasks)
    for i, (name, s, e) in enumerate(tasks):
        y = n - i - 1
        ax.barh(y, e - s + 1, left=s - 0.5, height=0.56, color=cols[i], edgecolor="white", linewidth=1.0)
    # milestones
    ax.scatter([6], [5 + 0.45], marker="D", s=34, color="#B03A2E", zorder=5)
    ax.text(6.18, 5 + 0.46, "критическая точка (мес. 6)", fontsize=8.6, color="#B03A2E", va="center")
    ax.scatter([9], [2 + 0.45], marker="*", s=110, color="#1F3864", zorder=5)
    ax.text(9.18, 2 + 0.46, "MVP (мес. 9)", fontsize=8.6, color="#1F3864", va="center")
    # article milestones on top axis
    ax.axvline(8, color="#1F3864", lw=0.9, ls=(0, (3, 3)))
    ax.axvline(10, color="#1F3864", lw=0.9, ls=(0, (3, 3)))
    ax.text(8, n - 0.10, "Статья 1", ha="center", va="bottom", fontsize=9.2, color="#1F3864", fontweight="bold")
    ax.text(10, n - 0.10, "Статья 2", ha="center", va="bottom", fontsize=9.2, color="#1F3864", fontweight="bold")
    ax.set_xlim(0.4, 12.6)
    ax.set_ylim(-0.6, n + 0.55)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels([f"{m}" for m in range(1, 13)], fontsize=9.5)
    ax.set_yticks(range(n))
    ax.set_yticklabels([t[0] for t in reversed(tasks)], fontsize=8.8, color="#1B1B1B")
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", colors="#3A3A3A", length=3)
    ax.set_xlabel("месяц", fontsize=9.6, color="#3A3A3A")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#7A7A7A")
    ax.grid(axis="x", color="#D9D9D9", lw=0.7)
    ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.335, right=0.985, top=0.94, bottom=0.14)
    fig.savefig(os.path.join(OUT, "fig4_gantt.png"), dpi=220, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 5 (graph?)
fig_arch()
fig_budget()
fig_states()
fig_gantt()
print("done", os.listdir(OUT))
