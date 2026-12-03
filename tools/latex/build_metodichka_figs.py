#!/usr/bin/env python3
"""
Генератор векторных PDF-схем (Рис. 3, 4, 5, 6, 8) для методических указаний ГУАП (Кафедра № 3).

Выходные файлы (в zanyatiya/img/):
  - mu_fig3_pitch_closing.pdf  (172 x 66 мм) — Рис. 3. Семь минут защиты: восемь слайдов, время и критерии бланка жюри
  - mu_fig4_grants_budget.pdf  (172 x 74 мм) — Рис. 6. Карта грантовых программ и смета «Студенческий стартап»
  - mu_fig_pitch_wireframes.pdf (172 x 72 мм) — Рис. 4. Каркасы восьми слайдов защиты
  - mu_fig_slide_patterns.pdf  (172 x 56 мм) — Рис. 5. Десять приёмов организации информации на слайде
  - mu_fig6_pert_evm.pdf       (172 x 74 мм) — Рис. 8. Оценка PERT (пакет 1.1) и освоенный объём EVM (нед. 3)

Стандарты:
  - Палитра строго по tools/marp/guap-brand/BRAND.md (без accent3 #00BEF3 на белом).
  - Двойное кодирование для ч/б печати (штриховка, стиль линий, двойные рамки, маркеры).
  - Шрифт Arial (pdf.fonttype = 42), кегль 8–9.5 пт, точный физический размер bbox_inches=None.
  - Без календарных дат семестра — только номера недель и минут.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np

# ---------------------------------------------------------------------------
# Пути и фирменная палитра ГУАП (BRAND.md)
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
IMG_DIR = ROOT / "zanyatiya" / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)

DK1 = "#242834"      # базовый тёмный
DK2 = "#002C5F"      # основной текст / линии
WHITE = "#FFFFFF"
BLUE = "#005AAA"     # accent1 — фирменный синий
RED = "#E70F47"      # accent2 — акцент / риск / отклонение
ORANGE = "#FF6418"   # accent5 — предупреждение / переход
GREEN = "#009A49"    # accent6 — веха / норма / успех

MM = 1.0 / 25.4


def tint(hex_color: str, frac: float) -> str:
    """Разбеление цвета палитры ГУАП с белым (frac = доля исходного цвета, 0..1)."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    nr = round(255 * (1.0 - frac) + r * frac)
    ng = round(255 * (1.0 - frac) + g * frac)
    nb = round(255 * (1.0 - frac) + b * frac)
    return f"#{nr:02X}{ng:02X}{nb:02X}"


def configure_rc() -> None:
    plt.rcParams.update({
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans"],
        "axes.unicode_minus": True,
        "text.color": DK2,
        "axes.labelcolor": DK2,
        "xtick.color": DK2,
        "ytick.color": DK2,
        "axes.edgecolor": DK2,
        "axes.linewidth": 0.8,
        "hatch.linewidth": 0.55,
    })


def mm_rect(w_mm: float, h_mm: float, x0: float, y0: float, rw: float, rh: float) -> list[float]:
    """Преобразует [x0, y0, width, height] в мм в относительные координаты figure."""
    return [x0 / w_mm, y0 / h_mm, rw / w_mm, rh / h_mm]


def pchip_interp(x_k: np.ndarray, y_k: np.ndarray, x_eval: np.ndarray) -> np.ndarray:
    """Гладкая монотонная эрмитова интерполяция (Фрича-Карлсона) на чистом NumPy."""
    n = len(x_k)
    h = np.diff(x_k)
    delta = np.diff(y_k) / h
    m = np.zeros(n)
    for i in range(1, n - 1):
        if delta[i - 1] * delta[i] > 0:
            w1 = 2 * h[i] + h[i - 1]
            w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / delta[i - 1] + w2 / delta[i])
        else:
            m[i] = 0.0
    m[0] = delta[0]
    m[-1] = delta[-1]
    idx = np.clip(np.searchsorted(x_k, x_eval) - 1, 0, n - 2)
    s = (x_eval - x_k[idx]) / h[idx]
    h00 = 2 * s**3 - 3 * s**2 + 1
    h10 = s**3 - 2 * s**2 + s
    h01 = -2 * s**3 + 3 * s**2
    h11 = s**3 - s**2
    return h00 * y_k[idx] + h10 * h[idx] * m[idx] + h01 * y_k[idx + 1] + h11 * h[idx] * m[idx + 1]


# ===========================================================================
# РИС. 3. Семь минут защиты: восемь слайдов, время и критерии бланка жюри
# ===========================================================================
PITCH_SLIDES = [
    # (№, название, секунды, критерии бланка)
    (1, "Титул\nи команда", 20, "6"),
    (2, "Проблема\nи для кого", 40, "1"),
    (3, "Цель\nи границы", 45, "1 · 2"),
    (4, "Решение\nи аналоги", 50, "2"),
    (5, "Результат\nи проверка", 90, "3"),
    (6, "Проба\nна пользо-\nвателях", 40, "3"),
    (7, "Трудности:\nплан / факт", 60, "4"),
    (8, "Опыт\nи развитие", 45, "5"),
]
PITCH_TALK_S = 7 * 60


def build_fig3() -> Path:
    W, H = 172.0, 66.0
    fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    total = sum(s for _, _, s, _ in PITCH_SLIDES)
    assert total <= PITCH_TALK_S, "раскладка не помещается в регламент"

    ax.text(1.5, 63.2, "Выступление — 7 минут", fontsize=8.6, fontweight="bold", color=DK2, va="center")
    ax.text(170.5, 63.2, "Вопросы — 5 минут", fontsize=8.6, fontweight="bold", color=DK2, va="center", ha="right")
    ax.plot([1.5, 170.5], [60.9, 60.9], color=tint(BLUE, 0.35), lw=0.7)

    # Карточки слайдов: равная ширина, чтобы читались подписи
    x0, x1, gap = 1.5, 137.0, 1.3
    cw = (x1 - x0 - gap * 7) / 8
    cy, ch = 35.5, 22.5
    centers = []
    for k, (n, name, sec, crit) in enumerate(PITCH_SLIDES):
        cx = x0 + k * (cw + gap)
        key = n == 5  # главный слайд — показ результата
        ax.add_patch(FancyBboxPatch(
            (cx, cy), cw, ch, boxstyle="round,pad=0,rounding_size=1.2",
            fc=tint(BLUE, 0.16) if key else WHITE, ec=BLUE if key else DK2, lw=1.6 if key else 0.7, zorder=2))
        ax.text(cx + 1.4, cy + ch - 2.6, str(n), fontsize=9.5, fontweight="bold", color=BLUE if key else DK2, va="center")
        ax.text(cx + cw / 2, cy + ch / 2 + 0.6, name, fontsize=6.6, color=DK2, va="center", ha="center", linespacing=1.15)
        lab = f"{sec // 60} мин {sec % 60} с" if sec >= 60 and sec % 60 else (f"{sec // 60} мин" if sec >= 60 else f"{sec} с")
        ax.text(cx + cw / 2, cy + 2.4, lab, fontsize=7.2, fontweight="bold", color=DK2, va="center", ha="center")
        centers.append(cx + cw / 2)

    # Карточка вопросов
    qx, qw = 140.0, 30.5
    ax.add_patch(FancyBboxPatch((qx, cy), qw, ch, boxstyle="round,pad=0,rounding_size=1.2", fc=DK2, ec=DK2, lw=0.7, zorder=2))
    ax.text(qx + qw / 2, cy + ch - 4.2, "Вопросы жюри", fontsize=7.8, fontweight="bold", color=WHITE, ha="center", va="center")
    ax.text(qx + qw / 2, cy + ch / 2 - 0.4, "каждому участнику —\nхотя бы один вопрос;\nзапасные слайды\nс замерами", fontsize=6.3,
            color=WHITE, ha="center", va="center", linespacing=1.15)
    ax.text(qx + qw / 2, cy + 2.4, "5 мин", fontsize=7.2, fontweight="bold", color=WHITE, ha="center", va="center")

    # Шкала времени: доли пропорциональны секундам; запас — штриховкой
    ry, rh = 24.0, 4.2
    scale = (x1 - x0) / PITCH_TALK_S
    t = 0
    for k, (n, _, sec, _) in enumerate(PITCH_SLIDES):
        sx = x0 + t * scale
        ax.add_patch(Rectangle((sx, ry), sec * scale, rh, fc=BLUE if n == 5 else tint(BLUE, 0.55 if k % 2 else 0.30),
                               ec=WHITE, lw=0.6, zorder=2))
        ax.text(sx + sec * scale / 2, ry + rh / 2, str(n), fontsize=6.4, fontweight="bold",
                color=WHITE if n == 5 or k % 2 else DK2, ha="center", va="center", zorder=3)
        # связь карточки с её долей шкалы
        ax.plot([centers[k], sx + sec * scale / 2], [cy, ry + rh], color=tint(DK2, 0.45), lw=0.5, zorder=1)
        t += sec
    bx = x0 + t * scale
    ax.add_patch(Rectangle((bx, ry), (PITCH_TALK_S - t) * scale, rh, fc=WHITE, ec=DK2, lw=0.6, hatch="////", zorder=2))
    ax.annotate("запас 30 с", xy=(bx + (PITCH_TALK_S - t) * scale / 2, ry), xytext=(bx - 4.0, ry - 4.6),
                fontsize=6.4, color=DK2, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", color=DK2, lw=0.5))
    for m in range(0, 8):
        mx = x0 + m * 60 * scale
        ax.plot([mx, mx], [ry - 0.8, ry], color=DK2, lw=0.5)
        ax.text(mx, ry - 2.2, f"{m}", fontsize=6.2, color=DK2, ha="center", va="center")
    ax.text(x0 + 3.2 * 60 * scale, ry - 4.6, "минуты", fontsize=6.2, color=tint(DK2, 0.7), ha="center", va="center")
    # шкала вопросов — сплошная тёмная полоса
    ax.add_patch(Rectangle((qx, ry), qw, rh, fc=DK2, ec=DK2, lw=0.6, zorder=2))

    # Критерии бланка под карточками
    ax.text(1.5, 12.6, "Критерий бланка:", fontsize=6.6, color=DK2, va="center", fontweight="bold")
    for k, (n, _, _, crit) in enumerate(PITCH_SLIDES):
        ax.add_patch(FancyBboxPatch((centers[k] - 5.2, 6.9), 10.4, 3.6, boxstyle="round,pad=0,rounding_size=1.6",
                                    fc=WHITE, ec=BLUE, lw=0.7, zorder=2))
        ax.text(centers[k], 8.7, crit, fontsize=6.8, fontweight="bold", color=BLUE, ha="center", va="center", zorder=3)
    ax.add_patch(FancyBboxPatch((qx + qw / 2 - 5.2, 6.9), 10.4, 3.6, boxstyle="round,pad=0,rounding_size=1.6",
                                fc=WHITE, ec=BLUE, lw=0.7, zorder=2))
    ax.text(qx + qw / 2, 8.7, "7", fontsize=6.8, fontweight="bold", color=BLUE, ha="center", va="center", zorder=3)
    # критерий 6 — всё выступление
    ax.annotate("", xy=(x0, 3.2), xytext=(x1, 3.2), arrowprops=dict(arrowstyle="|-|,widthA=0.25,widthB=0.25", color=DK2, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, 3.2, "  критерий 6 «подача и регламент» — всё выступление  ", fontsize=6.5, color=DK2,
            ha="center", va="center", bbox=dict(boxstyle="square,pad=0.1", fc=WHITE, ec="none"))

    out = IMG_DIR / "mu_fig3_pitch_closing.pdf"
    fig.savefig(out, format="pdf", bbox_inches=None)
    plt.close(fig)
    return out


# ===========================================================================
# РИС. 4. Карта грантовых программ (48%) и смета «Студенческий стартап» (52%)
# ===========================================================================
def build_fig4() -> Path:
    W, H = 172.0, 74.0
    fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
    fig.patch.set_facecolor(WHITE)

    canvas = fig.add_axes([0, 0, 1, 1])
    canvas.set_xlim(0, W)
    canvas.set_ylim(0, H)
    canvas.axis("off")

    # Заголовки обеих панелей и разделительная линия
    canvas.text(1.5, 71.2, "А. Карта грантовых программ для студентов",
                fontsize=8.6, fontweight="bold", color=DK2, va="center", ha="left")
    canvas.plot([1.5, 81.8], [69.0, 69.0], color=tint(BLUE, 0.35), lw=0.7)

    canvas.plot([83.4, 83.4], [2.5, 72.0], color=tint(DK2, 0.22), lw=0.75, ls="-")

    canvas.text(85.2, 71.2, "Б. Смета «умного горшка» (1 000 тыс. ₽)",
                fontsize=8.6, fontweight="bold", color=DK2, va="center", ha="left")
    canvas.plot([85.2, 170.5], [69.0, 69.0], color=tint(GREEN, 0.40), lw=0.7)

    # -----------------------------------------------------------------------
    # ЛЕВАЯ ПАНЕЛЬ (48 %): 2D-карта грантов (чистый левый отступ 12.6 мм -> 0 касаний края!)
    # -----------------------------------------------------------------------
    ax1 = fig.add_axes(mm_rect(W, H, 12.6, 11.2, 69.2, 55.2))
    ax1.set_facecolor(WHITE)
    ax1.set_xlim(0.0, 10.0)
    ax1.set_ylim(0.0, 10.0)

    ax1.axvline(5.0, color=tint(DK2, 0.20), lw=0.65, ls=":", zorder=0)
    ax1.axhline(5.0, color=tint(DK2, 0.20), lw=0.65, ls=":", zorder=0)

    # (x0, y0, ew, eh, fc, ec, ls, hatch, mk, mk_dx, title, sub, is_double)
    zones = [
        (0.25, 7.35, 4.50, 2.35, tint(BLUE, 0.11),   BLUE,   "-",  "///",  "o", -0.82,
         "РНФ", "фундамент. наука", False),

        (3.45, 4.75, 5.45, 2.25, tint(ORANGE, 0.13), ORANGE, "--", "...",  "^", -1.92,
         "ФСИ «УМНИК»", "500 тыс. ₽ · УГТ 2→4", False),

        (5.05, 1.40, 4.80, 2.95, tint(GREEN, 0.11),  GREEN,  "-",  "\\\\", "s", -2.02,
         "ФСИ «Студ. стартап»", "1 млн ₽ · создание ООО", True),

        (0.20, 0.35, 4.65, 2.65, tint(RED, 0.09),    RED,    "-.", "++",   "D", -1.92,
         "ФПГ / Росмолодёжь", "соц. эффект · Вектор Б", False),
    ]

    for rx0, ry0, ew, eh, fc, ec, ls, htc, mk, mk_dx, ttl, sub, is_dbl in zones:
        cx = rx0 + ew / 2.0
        cy = ry0 + eh / 2.0
        patch = FancyBboxPatch(
            (rx0, ry0), ew, eh,
            boxstyle="round,pad=0.0,rounding_size=0.40",
            facecolor=fc, edgecolor=ec, linewidth=1.1, linestyle=ls, zorder=1.5,
        )
        ax1.add_patch(patch)
        hpatch = FancyBboxPatch(
            (rx0, ry0), ew, eh,
            boxstyle="round,pad=0.0,rounding_size=0.40",
            facecolor="none", edgecolor=tint(ec, 0.34), linewidth=0.0, hatch=htc, zorder=1.7,
        )
        ax1.add_patch(hpatch)
        bpatch = FancyBboxPatch(
            (rx0, ry0), ew, eh,
            boxstyle="round,pad=0.0,rounding_size=0.40",
            facecolor="none", edgecolor=ec, linewidth=1.1, linestyle=ls, zorder=1.9,
        )
        ax1.add_patch(bpatch)
        if is_dbl:
            inpatch = FancyBboxPatch(
                (rx0 + 0.14, ry0 + 0.14), ew - 0.28, eh - 0.28,
                boxstyle="round,pad=0.0,rounding_size=0.30",
                facecolor="none", edgecolor=ec, linewidth=0.55, zorder=2.0,
            )
            ax1.add_patch(inpatch)

        # Строка 1: векторный маркер + полужирный заголовок (строго внутри рамки)
        ax1.scatter([cx + mk_dx], [cy + 0.44], s=32, marker=mk,
                    facecolor=ec, edgecolor=WHITE, linewidth=0.65, zorder=4.8)
        ax1.text(
            cx + 0.26, cy + 0.44, ttl,
            fontsize=7.55, fontweight="bold", color=DK2, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.09", fc=WHITE, ec="none", alpha=0.86), zorder=4.5,
        )
        # Строка 2: пояснение по центру рамки
        ax1.text(
            cx, cy - 0.44, sub,
            fontsize=7.25, color=DK1, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.09", fc=WHITE, ec="none", alpha=0.86), zorder=4.5,
        )

    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_xticks([1.5, 5.0, 8.5])
    ax1.set_xticklabels(["Низкая", "Средняя", "Высокая"], fontsize=7.8)
    ax1.set_yticks([1.5, 5.0, 8.5])
    ax1.set_yticklabels(["Низ.", "Сред.", "Выс."], fontsize=7.8)
    ax1.tick_params(length=2.5, pad=2.0)
    ax1.set_xlabel("Прикладная коммерциализация (низкая → высокая)", fontsize=7.9, fontweight="bold", labelpad=3.0)
    ax1.set_ylabel("Фундаментальная научная новизна", fontsize=7.9, fontweight="bold", labelpad=2.2)

    # -----------------------------------------------------------------------
    # ПРАВАЯ ПАНЕЛЬ (52 %): Горизонтальная столбчатая диаграмма сметы (1 000 тыс. ₽)
    # -----------------------------------------------------------------------
    ax2 = fig.add_axes(mm_rect(W, H, 111.8, 13.5, 57.8, 52.0))
    ax2.set_facecolor(WHITE)

    items = [
        ("Оплата труда\n(с взносами)",     540, 54, tint(BLUE, 0.18),   BLUE,   "///",  "-",  1.15),
        ("Услуги: платы,\nкорпуса, тесты", 200, 20, tint(GREEN, 0.16),  GREEN,  "...",  "-",  1.15),
        ("Комплектующие\n(20 узлов)",      180, 18, tint(ORANGE, 0.18), ORANGE, "\\\\", "--", 1.15),
        ("ООО, ПО\nи прочее",               80,  8, tint(DK2, 0.11),    DK2,    None,   "-",  1.15),
    ]

    y_pos = np.arange(len(items))[::-1]
    bar_h = 0.58

    ax2.set_xlim(0, 620)
    ax2.set_ylim(-0.6, 3.65)
    for xv in (200, 400, 600):
        ax2.axvline(xv, color=tint(DK2, 0.15), lw=0.6, ls=":", zorder=0)

    for yp, (lbl, val, pct, fc, ec, htc, ls, lw) in zip(y_pos, items):
        ax2.barh(yp, val, height=bar_h, color=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=2)
        if htc:
            ax2.barh(yp, val, height=bar_h, facecolor="none", edgecolor=tint(ec, 0.55),
                     hatch=htc, linewidth=0.0, zorder=2.2)
            ax2.barh(yp, val, height=bar_h, facecolor="none", edgecolor=ec,
                     linewidth=lw, linestyle=ls, zorder=2.5)

        val_txt = f"{val} тыс. ₽ ({pct} %)"
        if val >= 400:
            ax2.text(
                val * 0.50, yp, val_txt,
                fontsize=8.0, fontweight="bold", color=DK2, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.20", fc=WHITE, ec=BLUE, lw=0.65, alpha=0.96),
                zorder=4,
            )
        else:
            ax2.text(
                val + 14, yp, val_txt,
                fontsize=8.0, fontweight="bold", color=DK2, ha="left", va="center",
                zorder=4,
            )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([it[0] for it in items], fontsize=7.9, color=DK2)
    ax2.tick_params(axis="y", length=0, pad=3.5)
    ax2.set_xticks([0, 200, 400, 600])
    ax2.set_xticklabels(["0", "200", "400", "600"], fontsize=7.9)
    ax2.tick_params(axis="x", length=2.5, pad=2.0)
    ax2.set_xlabel("Сумма статьи сметы, тыс. ₽", fontsize=7.9, fontweight="bold", labelpad=3.0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    ax2.text(
        605, 0.0, "Итого:\n1 000 тыс. ₽\n(100 %)",
        fontsize=7.8, fontweight="bold", color=DK2, ha="right", va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=tint(BLUE, 0.09), ec=BLUE, lw=0.85),
        zorder=5,
    )

    out = IMG_DIR / "mu_fig4_grants_budget.pdf"
    fig.savefig(out, format="pdf", bbox_inches=None)
    plt.close(fig)
    return out


# ===========================================================================
# РИС. 6. PERT (пакет 1.1) и освоенный объём EVM (недели 1–3)
# ===========================================================================
def build_fig6() -> Path:
    W, H = 172.0, 74.0
    fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
    fig.patch.set_facecolor(WHITE)

    canvas = fig.add_axes([0, 0, 1, 1])
    canvas.set_xlim(0, W)
    canvas.set_ylim(0, H)
    canvas.axis("off")

    canvas.text(1.5, 71.2, "А. Оценка PERT: доставка датчика (пакет 1.1)",
                fontsize=8.6, fontweight="bold", color=DK2, va="center", ha="left")
    canvas.plot([1.5, 83.5], [69.0, 69.0], color=tint(BLUE, 0.35), lw=0.7)

    canvas.plot([85.5, 85.5], [2.5, 72.0], color=tint(DK2, 0.22), lw=0.75)

    canvas.text(87.5, 71.2, "Б. Освоенный объём EVM: контроль на неделе 3",
                fontsize=8.6, fontweight="bold", color=DK2, va="center", ha="left")
    canvas.plot([87.5, 170.5], [69.0, 69.0], color=tint(GREEN, 0.40), lw=0.7)

    # -----------------------------------------------------------------------
    # ЛЕВАЯ ПАНЕЛЬ: PERT (O=2, M=5, P=14 -> t_e=6, sigma=2)
    # -----------------------------------------------------------------------
    ax1 = fig.add_axes(mm_rect(W, H, 12.2, 11.5, 70.5, 54.5))
    ax1.set_facecolor(WHITE)

    O, M, P = 2.0, 5.0, 14.0
    te = (O + 4 * M + P) / 6.0   # 6.0
    sig = (P - O) / 6.0           # 2.0

    x = np.linspace(O, P, 400)
    u = (x - O) / (P - O)
    y = (5.0 / 3.0) * u * (1.0 - u) ** 3

    def pert_pdf(xv: float) -> float:
        uv = (xv - O) / (P - O)
        return (5.0 / 3.0) * uv * (1.0 - uv) ** 3

    ax1.set_xlim(0.8, 15.2)
    ax1.set_ylim(0.0, 0.225)
    for yv in (0.05, 0.10, 0.15, 0.20):
        ax1.axhline(yv, color=tint(DK2, 0.14), lw=0.5, ls=":", zorder=0)

    mask_2s = (x >= te - 2 * sig) & (x <= te + 2 * sig)
    ax1.fill_between(
        x[mask_2s], 0.0, y[mask_2s],
        facecolor=tint(BLUE, 0.11), edgecolor=tint(BLUE, 0.42),
        hatch="///", lw=0.0, zorder=1,
    )
    ax1.plot(x, y, color=DK2, lw=1.8, zorder=3)

    # O = 2 и P = 14
    ax1.scatter([O, P], [0.002, 0.002], s=24, marker="o", facecolor=WHITE, edgecolor=DK2, lw=1.1, zorder=4)
    ax1.text(O, 0.015, "O = 2", fontsize=7.7, fontweight="bold", color=DK2, ha="center", va="bottom",
             bbox=dict(boxstyle="round,pad=0.08", fc=WHITE, ec="none", alpha=0.85), zorder=5)
    ax1.text(P, 0.015, "P = 14", fontsize=7.7, fontweight="bold", color=DK2, ha="center", va="bottom", zorder=5)

    # M = 5
    ym = pert_pdf(M)
    ax1.plot([M, M], [0.0, ym], color=GREEN, lw=1.3, ls="--", zorder=2.5)
    ax1.scatter([M], [ym], s=32, marker="^", facecolor=GREEN, edgecolor=WHITE, lw=0.6, zorder=4)
    ax1.text(M - 0.35, ym + 0.009, "M = 5", fontsize=7.8, fontweight="bold", color=DK2, ha="right", va="bottom", zorder=5)

    # t_e = 6
    yte = pert_pdf(te)
    ax1.plot([te, te], [0.0, yte + 0.025], color=BLUE, lw=2.1, ls="-", zorder=3.2)
    ax1.scatter([te], [yte], s=30, marker="s", facecolor=BLUE, edgecolor=WHITE, lw=0.65, zorder=4.2)
    ax1.text(te + 0.28, yte + 0.018, "tₑ = 6 дн.", fontsize=8.0, fontweight="bold", color=BLUE, ha="left", va="bottom",
             bbox=dict(boxstyle="round,pad=0.08", fc=WHITE, ec="none", alpha=0.85), zorder=5)

    # Зона 2*sigma
    ax1.text(
        6.0, 0.043, "tₑ ± 2σ = [2; 10] дн.",
        fontsize=7.6, fontweight="bold", color=DK2, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.18", fc=WHITE, ec=BLUE, lw=0.65, alpha=0.95),
        zorder=5,
    )

    # Факт (риск 2): 10 дн. — тонкая аккуратная стрелка (mutation_scale=9.5!)
    y10 = pert_pdf(10.0)
    ax1.plot([10.0, 10.0], [0.0, y10 + 0.026], color=RED, lw=1.7, ls="-.", zorder=3.3)
    ax1.scatter([10.0], [y10], s=36, marker="D", facecolor=RED, edgecolor=WHITE, lw=0.65, zorder=4.5)
    ax1.annotate(
        "Факт (риск 2): 10 дн.\n(граница tₑ + 2σ)",
        xy=(10.12, y10 + 0.006), xytext=(12.05, 0.104),
        ha="center", va="center", fontsize=7.6, fontweight="bold", color=DK2,
        bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=RED, lw=0.85, ls="--"),
        arrowprops=dict(arrowstyle="-|>", mutation_scale=9.5, color=RED, lw=1.1,
                        connectionstyle="arc3,rad=0.16", shrinkA=2, shrinkB=2),
        zorder=6,
    )

    # Рамка формул в правом верхнем углу
    ax1.text(
        14.95, 0.216,
        "tₑ = (O + 4M + P) / 6 = 6\nσ = (P − O) / 6 = 2 дн.",
        fontsize=7.6, color=DK2, ha="right", va="top", linespacing=1.28,
        bbox=dict(boxstyle="round,pad=0.28", fc=WHITE, ec=DK2, lw=0.8),
        zorder=6,
    )

    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_xticks([2, 4, 6, 8, 10, 12, 14])
    ax1.set_xticklabels(["2", "4", "6", "8", "10", "12", "14"], fontsize=7.9)
    ax1.set_yticks([0.0, 0.05, 0.10, 0.15, 0.20])
    ax1.set_yticklabels(["0", "0,05", "0,10", "0,15", "0,20"], fontsize=7.7)
    ax1.tick_params(length=2.5, pad=2.0)
    ax1.set_xlabel("Срок доставки, дней", fontsize=7.9, fontweight="bold", labelpad=3.0)
    ax1.set_ylabel("Плотность вероятности", fontsize=7.9, fontweight="bold", labelpad=2.5)

    # -----------------------------------------------------------------------
    # ПРАВАЯ ПАНЕЛЬ: EVM (недели 1–3, часы)
    # -----------------------------------------------------------------------
    ax2 = fig.add_axes(mm_rect(W, H, 96.8, 11.5, 73.0, 54.5))
    ax2.set_facecolor(WHITE)

    wks = np.array([0, 1, 2, 3], dtype=float)
    pv = np.array([0, 14, 28, 42], dtype=float)
    ac = np.array([0, 12, 23, 32], dtype=float)
    ev = np.array([0, 12, 21, 28], dtype=float)

    ax2.set_xlim(-0.08, 4.78)
    ax2.set_ylim(0.0, 50.0)

    for yv in (10, 20, 30, 40):
        ax2.axhline(yv, color=tint(DK2, 0.14), lw=0.5, ls=":", zorder=0)
    for xv in (1, 2, 3):
        ax2.axvline(xv, color=tint(DK2, 0.14), lw=0.5, ls=":", zorder=0)

    ax2.plot(wks, pv, color=BLUE, lw=1.65, ls="-", marker="o", ms=5.2,
             mfc=WHITE, mec=BLUE, mew=1.4, label="PV — план (42 ч)", zorder=3.5)
    ax2.plot(wks, ac, color=RED, lw=1.65, ls="--", marker="^", ms=5.5,
             mfc=RED, mec=WHITE, mew=0.55, label="AC — факт (32 ч)", zorder=3.6)
    ax2.plot(wks, ev, color=GREEN, lw=2.3, ls="-", marker="s", ms=5.2,
             mfc=GREEN, mec=DK2, mew=0.7, label="EV — освоено (28 ч)", zorder=3.7)

    # Чистые подписи значений в неделе 3 без касания линий
    ax2.text(2.86, 44.6, "42 ч", fontsize=7.8, fontweight="bold", color=BLUE, ha="right", va="center")
    ax2.text(2.85, 32.8, "32 ч", fontsize=7.8, fontweight="bold", color=RED, ha="right", va="center",
             bbox=dict(boxstyle="round,pad=0.06", fc=WHITE, ec="none", alpha=0.85))
    ax2.text(2.96, 23.6, "28 ч", fontsize=7.8, fontweight="bold", color=DK2, ha="center", va="center")

    # Горизонтальные выносные линии от точки недели 3
    ax2.plot([3.05, 3.24], [42, 42], color=BLUE, lw=0.75, ls=":", zorder=2)
    ax2.plot([3.05, 3.44], [32, 32], color=RED, lw=0.75, ls=":", zorder=2)
    ax2.plot([3.05, 3.44], [28, 28], color=GREEN, lw=0.75, ls=":", zorder=2)

    # Размерная скобка SV = -14 ч (от 28 до 42) на x = 3.19 (чёткие маленькие стрелки mutation_scale=7.5!)
    ax2.annotate(
        "", xy=(3.19, 42.0), xytext=(3.19, 28.0),
        arrowprops=dict(arrowstyle="<->", mutation_scale=7.5, color=BLUE, lw=1.2, shrinkA=0, shrinkB=0),
        zorder=4,
    )
    ax2.plot([3.19, 3.53], [38.5, 38.5], color=BLUE, lw=0.85, zorder=3)
    ax2.text(
        3.56, 38.5,
        "SV = −14 ч\nSPI = 0,67\n(отставание)",
        fontsize=7.6, fontweight="bold", color=DK2, ha="left", va="center", linespacing=1.18,
        bbox=dict(boxstyle="round,pad=0.25", fc=tint(BLUE, 0.09), ec=BLUE, lw=0.85),
        zorder=5,
    )

    # Размерная скобка CV = -4 ч (от 28 до 32) на x = 3.39 (чёткими засечками и точками-концами)
    ax2.plot([3.39, 3.39], [28.0, 32.0], color=RED, lw=1.5, zorder=4)
    ax2.plot([3.33, 3.45], [32.0, 32.0], color=RED, lw=1.0, zorder=4)
    ax2.plot([3.33, 3.45], [28.0, 28.0], color=RED, lw=1.0, zorder=4)
    ax2.plot([3.39, 3.46, 3.53], [30.0, 20.5, 20.5], color=RED, lw=0.85, ls="--", zorder=3)
    ax2.text(
        3.56, 20.5,
        "CV = −4 ч\nCPI = 0,88\n(перерасход)",
        fontsize=7.6, fontweight="bold", color=DK2, ha="left", va="center", linespacing=1.18,
        bbox=dict(boxstyle="round,pad=0.25", fc=tint(RED, 0.08), ec=RED, lw=0.85, ls="--"),
        zorder=5,
    )

    ax2.legend(
        loc="upper left", bbox_to_anchor=(0.01, 0.99),
        frameon=True, facecolor=WHITE, edgecolor=tint(DK2, 0.35), framealpha=0.96,
        fontsize=7.5, handlelength=2.0, borderpad=0.28, labelspacing=0.26,
    )

    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_xticks([0, 1, 2, 3])
    ax2.set_xticklabels(["Старт", "Нед. 1", "Нед. 2", "Нед. 3"], fontsize=7.9)
    ax2.set_yticks([0, 10, 20, 30, 40, 50])
    ax2.set_yticklabels(["0", "10", "20", "30", "40", "50"], fontsize=7.8)
    ax2.tick_params(length=2.5, pad=2.0)
    ax2.set_xlabel("Время контроля (номер недели)", fontsize=7.9, fontweight="bold", labelpad=3.0)
    ax2.set_ylabel("Трудоёмкость, ч", fontsize=7.9, fontweight="bold", labelpad=2.5)

    out = IMG_DIR / "mu_fig6_pert_evm.pdf"
    fig.savefig(out, format="pdf", bbox_inches=None)
    plt.close(fig)
    return out


# ===========================================================================
# РИС. 4. Каркасы восьми слайдов защиты: где что лежит, без данных
# ===========================================================================
GREY = tint(DK2, 0.10)
GREY_EC = tint(DK2, 0.45)
KEY_FC = tint(BLUE, 0.22)

# (x, y, w, h) в долях слайда; kind: "t" заголовок, "g" вспомогательный, "k" главный элемент, "d" тёмная плашка
WIREFRAMES = [
    ("1", "Титул и команда", [
        (0.05, 0.82, 0.22, 0.12, "логотип", "g"), (0.05, 0.50, 0.55, 0.20, "название проекта", "k"),
        (0.05, 0.34, 0.55, 0.12, "что это и для кого", "g"), (0.05, 0.10, 0.55, 0.20, "команда: роли", "g"),
        (0.66, 0.10, 0.29, 0.60, "фото\nпродукта", "g")]),
    ("2", "Проблема и для кого", [
        (0.05, 0.84, 0.50, 0.08, "заголовок", "t"), (0.05, 0.68, 0.90, 0.12, "проблема одной фразой", "g"),
        (0.05, 0.28, 0.40, 0.34, "цифра\nили факт", "k"), (0.05, 0.08, 0.40, 0.14, "откуда цифра", "g"),
        (0.52, 0.08, 0.43, 0.54, "для кого:\nкто, где, что\nделает сейчас", "g")]),
    ("3", "Цель и границы", [
        (0.05, 0.84, 0.50, 0.08, "заголовок", "t"), (0.05, 0.52, 0.90, 0.24, "цель из паспорта:\nчисло и срок", "k"),
        (0.05, 0.10, 0.43, 0.36, "делаем", "g"), (0.52, 0.10, 0.43, 0.36, "не делаем", "g")]),
    ("4", "Решение и аналоги", [
        (0.05, 0.84, 0.50, 0.08, "заголовок", "t"), (0.05, 0.52, 0.25, 0.22, "часть 1", "k"),
        (0.375, 0.52, 0.25, 0.22, "часть 2", "k"), (0.70, 0.52, 0.25, 0.22, "часть 3", "k"),
        (0.05, 0.10, 0.90, 0.34, "аналоги: чем хороши,\nчего не хватает;\nсвоя строка выделена", "g")]),
    ("5", "Результат и проверка", [
        (0.05, 0.84, 0.50, 0.08, "заголовок", "t"), (0.05, 0.68, 0.90, 0.12, "вывод с числом", "g"),
        (0.05, 0.08, 0.52, 0.54, "главный график\nс допуском", "k"),
        (0.62, 0.08, 0.33, 0.54, "критерий →\nфакт →\nда / нет", "g")]),
    ("6", "Проба на пользователях", [
        (0.05, 0.84, 0.50, 0.08, "заголовок", "t"), (0.05, 0.42, 0.27, 0.32, "сколько\nчеловек", "k"),
        (0.365, 0.42, 0.27, 0.32, "что\nзаметили", "k"), (0.68, 0.42, 0.27, 0.32, "сколько\nпросьб", "k"),
        (0.05, 0.10, 0.90, 0.24, "слова пользователя → что изменили", "g")]),
    ("7", "Трудности", [
        (0.05, 0.84, 0.50, 0.08, "заголовок", "t"), (0.05, 0.36, 0.90, 0.40, "отклонение → причина →\nрешение", "k"),
        (0.05, 0.10, 0.43, 0.18, "что сократили", "g"), (0.52, 0.10, 0.43, 0.18, "что сохранили", "g")]),
    ("8", "Опыт и развитие", [
        (0.05, 0.84, 0.50, 0.08, "заголовок", "t"), (0.05, 0.38, 0.43, 0.38, "три урока", "g"),
        (0.52, 0.38, 0.43, 0.38, "следующий\nшаг", "g"), (0.05, 0.10, 0.90, 0.22, "итог одной фразой", "d")]),
]


def _slide_frame(ax, x, y, w, h):
    ax.add_patch(Rectangle((x, y), w, h, fc=WHITE, ec=DK2, lw=0.8, zorder=1))


def _wire_block(ax, x, y, w, h, fx, fy, fw, fh, label, kind, fs=5.3):
    bx, by, bw, bh = x + fx * w, y + fy * h, fw * w, fh * h
    if kind == "t":
        ax.add_patch(Rectangle((bx, by), bw, bh, fc=tint(BLUE, 0.55), ec="none", zorder=2))
        ax.text(bx + 0.8, by + bh / 2, label, fontsize=fs, color=WHITE, va="center", ha="left", zorder=3)
        return
    fc, ec, tc, lw, hatch = {
        "g": (GREY, GREY_EC, DK2, 0.5, None),
        "k": (KEY_FC, BLUE, DK2, 1.0, None),
        "d": (DK2, DK2, WHITE, 0.5, None),
    }[kind]
    ax.add_patch(Rectangle((bx, by), bw, bh, fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=2))
    ax.text(bx + bw / 2, by + bh / 2, label, fontsize=fs, color=tc, va="center", ha="center",
            linespacing=1.1, zorder=3, fontweight="bold" if kind == "k" else "normal")


def build_fig_wireframes() -> Path:
    W, H = 172.0, 72.0
    fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    cols, gap = 4, 4.0
    cw = (W - 2 - gap * (cols - 1)) / cols
    chh = cw * 9 / 16
    for k, (n, title, blocks) in enumerate(WIREFRAMES):
        r, c = divmod(k, cols)
        x = 1 + c * (cw + gap)
        y = H - 7.5 - (r + 1) * chh - r * 11.5
        ax.text(x, y + chh + 2.4, f"{n} · {title}", fontsize=7.4, fontweight="bold", color=DK2, va="center")
        _slide_frame(ax, x, y, cw, chh)
        for b in blocks:
            _wire_block(ax, x, y, cw, chh, *b)
    # легенда
    ly = 3.0
    ax.add_patch(Rectangle((1, ly - 1.6), 6, 3.2, fc=KEY_FC, ec=BLUE, lw=1.0))
    ax.text(8.5, ly, "главный элемент — на него жюри смотрит первым", fontsize=7, va="center", color=DK2)
    ax.add_patch(Rectangle((78, ly - 1.6), 6, 3.2, fc=GREY, ec=GREY_EC, lw=0.5))
    ax.text(85.5, ly, "вспомогательный элемент", fontsize=7, va="center", color=DK2)
    ax.add_patch(Rectangle((122, ly - 1.6), 6, 3.2, fc=tint(BLUE, 0.55), ec="none"))
    ax.text(129.5, ly, "заголовок — название слайда", fontsize=7, va="center", color=DK2)
    out = IMG_DIR / "mu_fig_pitch_wireframes.pdf"
    fig.savefig(out, format="pdf", bbox_inches=None)
    plt.close(fig)
    return out


# ===========================================================================
# РИС. 5. Десять приёмов организации информации на слайде (данные горшка)
# ===========================================================================
def _mini_title(ax, x, y, w, h, text_):
    ax.add_patch(Rectangle((x + 0.05 * w, y + 0.84 * h), 0.64 * w, 0.09 * h, fc=tint(BLUE, 0.55), ec="none", zorder=2))
    ax.text(x + 0.05 * w + 0.6, y + 0.885 * h, text_, fontsize=4.8, color=WHITE, va="center", zorder=3)


def _p_number(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Проблема")
    ax.text(x + 0.08 * w, y + 0.46 * h, "4 из 5", fontsize=15, fontweight="bold", color=BLUE, va="center")
    ax.text(x + 0.08 * w, y + 0.15 * h, "владельцев поливают на ощупь", fontsize=5.0, color=DK2, va="center")


def _p_quote(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Проба")
    ax.text(x + 0.07 * w, y + 0.52 * h, "«Светодиод\nпочти не видно»", fontsize=6.6, style="italic", color=DK2,
            va="center", linespacing=1.1)
    ax.text(x + 0.07 * w, y + 0.15 * h, "→ яркость увеличили", fontsize=5.4, fontweight="bold", color=BLUE, va="center")


def _p_two_cols(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Границы")
    for k, (lab, col) in enumerate([("делаем", GREEN), ("не делаем", RED)]):
        bx = x + (0.05 + k * 0.47) * w
        ax.add_patch(Rectangle((bx, y + 0.58 * h), 0.43 * w, 0.14 * h, fc=col, ec="none", zorder=2))
        ax.text(bx + 0.6, y + 0.65 * h, lab, fontsize=5.0, color=WHITE, fontweight="bold", va="center", zorder=3)
        ax.add_patch(Rectangle((bx, y + 0.08 * h), 0.43 * w, 0.50 * h, fc=WHITE, ec=col, lw=0.7, hatch=None if k == 0 else "////", zorder=1))
        for j in range(3):
            ax.plot([bx + 1.0, bx + 0.43 * w - 1.5], [y + (0.47 - j * 0.13) * h] * 2, color=GREY_EC, lw=0.9, zorder=3)


def _p_chain(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Решение")
    labs = ["датчик", "плата", "свето-\nдиоды"]
    bw = 0.25 * w
    for k, lab in enumerate(labs):
        bx = x + (0.05 + k * 0.325) * w
        ax.add_patch(Rectangle((bx, y + 0.28 * h), bw, 0.32 * h, fc=BLUE if k == 1 else KEY_FC, ec=BLUE, lw=0.7, zorder=2))
        ax.text(bx + bw / 2, y + 0.44 * h, lab, fontsize=4.6, linespacing=1.0, color=WHITE if k == 1 else DK2, ha="center", va="center", zorder=3)
        if k < 2:
            ax.annotate("", xy=(bx + bw + 0.075 * w - 0.3, y + 0.44 * h), xytext=(bx + bw + 0.3, y + 0.44 * h),
                        arrowprops=dict(arrowstyle="-|>", color=DK2, lw=0.7, mutation_scale=5), zorder=3)


def _p_compare(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Аналоги")
    rows = ["на ощупь", "влагомер", "автополив", "наш прототип"]
    rh = 0.17 * h
    for k, lab in enumerate(rows):
        ry = y + 0.68 * h - (k + 1) * rh
        own = k == 3
        ax.add_patch(Rectangle((x + 0.05 * w, ry), 0.9 * w, rh, fc=KEY_FC if own else (GREY if k % 2 else WHITE),
                               ec=GREY_EC, lw=0.4, zorder=2))
        ax.text(x + 0.07 * w, ry + rh / 2, lab, fontsize=4.6, color=DK2, va="center", fontweight="bold" if own else "normal", zorder=3)
        for cx in (0.42, 0.68):
            ax.plot([x + cx * w] * 2, [ry, ry + rh], color=GREY_EC, lw=0.4, zorder=3)
            ax.plot([x + (cx + 0.04) * w, x + (cx + 0.2) * w], [ry + rh / 2] * 2, color=GREY_EC, lw=0.8, zorder=3)


def _p_chart(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Точность датчика")
    dev = [4, 6, 3, 7, 5, 8, 13, 6, 4, 5]
    bx0, bw = x + 0.08 * w, 0.84 * w / 10
    base, sc = y + 0.08 * h, 0.55 * h / 14
    for k, d in enumerate(dev):
        bad = d > 10
        ax.add_patch(Rectangle((bx0 + k * bw + bw * 0.18, base), bw * 0.64, d * sc, fc=RED if bad else BLUE,
                               ec=DK2, lw=0.3, hatch="/////" if bad else None, zorder=2))
    ax.plot([bx0, bx0 + 10 * bw], [base + 10 * sc] * 2, color=DK2, lw=0.7, ls="--", zorder=3)
    ax.text(bx0, base + 10 * sc + 0.7, "допуск 10 %", fontsize=4.4, color=DK2, ha="left", va="bottom", zorder=3)


def _p_criteria(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Критерии приёмки")
    marks = [("нет", RED), ("да", GREEN), ("да", GREEN), ("да", GREEN)]
    rh = 0.17 * h
    for k, (m, col) in enumerate(marks):
        ry = y + 0.72 * h - (k + 1) * rh
        ax.add_patch(Rectangle((x + 0.05 * w, ry), 0.9 * w, rh, fc=GREY if k % 2 else WHITE, ec=GREY_EC, lw=0.4, zorder=2))
        ax.plot([x + 0.09 * w, x + 0.45 * w], [ry + rh / 2] * 2, color=GREY_EC, lw=0.9, zorder=3)
        ax.plot([x + 0.52 * w, x + 0.72 * w], [ry + rh / 2] * 2, color=GREY_EC, lw=0.9, zorder=3)
        ax.text(x + 0.85 * w, ry + rh / 2, m, fontsize=5.0, color=col, fontweight="bold", ha="center", va="center", zorder=3)


def _p_plan_fact(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "План против факта")
    rows = [("датчик", 0.0, 0.25), ("калибровка", 0.25, 0.25), ("проба", 0.5, 0.25)]
    gx, gw = x + 0.36 * w, 0.58 * w
    for k, (lab, st, ln) in enumerate(rows):
        ry = y + 0.62 * h - k * 0.2 * h
        ax.text(x + 0.05 * w, ry, lab, fontsize=4.6, color=DK2, va="center")
        ax.add_patch(Rectangle((gx + st * gw, ry + 0.01 * h), ln * gw, 0.06 * h, fc=WHITE, ec=DK2, lw=0.5, zorder=2))
        shift = 0.125 if k < 2 else 0.25
        ax.add_patch(Rectangle((gx + (st + (shift if k else 0)) * gw, ry - 0.07 * h), (ln + (0.125 if k == 0 else 0)) * gw * (0.5 if k == 2 else 1),
                               0.06 * h, fc=ORANGE if k < 2 else BLUE, ec=DK2, lw=0.3, hatch="////" if k < 2 else None, zorder=2))
    ax.text(x + 0.05 * w, y + 0.06 * h, "□ план   ■ факт", fontsize=4.4, color=DK2, va="center")


def _p_photo(ax, x, y, w, h):
    ax.add_patch(Rectangle((x + 0.05 * w, y + 0.24 * h), 0.9 * w, 0.68 * h, fc=GREY, ec=GREY_EC, lw=0.4, zorder=2))
    cx, cy = x + 0.5 * w, y + 0.32 * h
    ax.add_patch(plt.Polygon([(cx - 3.0, cy + 5.0), (cx + 3.0, cy + 5.0), (cx + 2.2, cy), (cx - 2.2, cy)],
                             fc=tint(DK2, 0.5), ec=DK2, lw=0.4, zorder=3))
    for dx, dy, r in [(-1.6, 7.0, 1.7), (1.5, 7.4, 1.6), (0.0, 8.6, 1.5)]:
        ax.add_patch(plt.Circle((cx + dx, cy + dy), r, fc=GREEN, ec=DK2, lw=0.3, zorder=3))
    ax.add_patch(plt.Circle((cx + 1.6, cy + 2.5), 0.7, fc=RED, ec=WHITE, lw=0.3, zorder=4))
    ax.text(x + 0.05 * w, y + 0.12 * h, "индикатор виден с двух метров", fontsize=4.8, color=DK2, va="center")


def _p_three(ax, x, y, w, h):
    _mini_title(ax, x, y, w, h, "Чему научились")
    for k in range(3):
        ry = y + (0.62 - k * 0.2) * h
        ax.add_patch(plt.Circle((x + 0.1 * w, ry), 1.3, fc=BLUE, ec="none", zorder=2))
        ax.text(x + 0.1 * w, ry, str(k + 1), fontsize=4.8, color=WHITE, ha="center", va="center", fontweight="bold", zorder=3)
        ax.plot([x + 0.18 * w, x + (0.85 - 0.12 * (k % 2)) * w], [ry, ry], color=GREY_EC, lw=1.0, zorder=2)


SLIDE_PATTERNS = [
    ("1. Одно число", _p_number), ("2. Цитата пользователя", _p_quote), ("3. Две колонки", _p_two_cols),
    ("4. Цепочка", _p_chain), ("5. Таблица сравнения", _p_compare), ("6. График и вывод", _p_chart),
    ("7. Да / нет по критериям", _p_criteria), ("8. План против факта", _p_plan_fact),
    ("9. Фото и подпись", _p_photo), ("10. Правило трёх", _p_three),
]


def build_fig_patterns() -> Path:
    W, H = 172.0, 56.0
    fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    cols, gap = 5, 3.0
    cw = (W - 2 - gap * (cols - 1)) / cols
    chh = cw * 9 / 16
    for k, (title, draw) in enumerate(SLIDE_PATTERNS):
        r, c = divmod(k, cols)
        x = 1 + c * (cw + gap)
        y = H - 6.0 - (r + 1) * chh - r * 9.5
        ax.text(x, y + chh + 2.2, title, fontsize=6.8, fontweight="bold", color=DK2, va="center")
        _slide_frame(ax, x, y, cw, chh)
        draw(ax, x, y, cw, chh)
    out = IMG_DIR / "mu_fig_slide_patterns.pdf"
    fig.savefig(out, format="pdf", bbox_inches=None)
    plt.close(fig)
    return out


def main() -> None:
    """Без аргументов — все рисунки; с аргументами — только названные: fig3 fig4 fig6."""
    import sys
    configure_rc()
    builders = {"fig3": build_fig3, "fig4": build_fig4, "fig6": build_fig6,
                "wire": build_fig_wireframes, "patterns": build_fig_patterns}
    names = sys.argv[1:] or list(builders)
    paths = [builders[n]() for n in names]
    for p in paths:
        print(f"OK: {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
