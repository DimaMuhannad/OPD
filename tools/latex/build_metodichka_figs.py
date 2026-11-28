#!/usr/bin/env python3
"""
Генератор векторных PDF-схем (Рис. 3, 4, 6) для методических указаний ГУАП (Кафедра № 3).

Выходные файлы (в zanyatiya/img/):
  - mu_fig3_pitch_closing.pdf  (172 x 70 мм) — Рис. 3. Анатомия 6-минутного выступления и 4 опоры закрытия
  - mu_fig4_grants_budget.pdf  (172 x 74 мм) — Рис. 4. Карта грантовых программ и смета «Студенческий стартап»
  - mu_fig6_pert_evm.pdf       (172 x 74 мм) — Рис. 6. Оценка PERT (пакет 1.1) и освоенный объём EVM (нед. 3)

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
        "font.sans-serif": ["Arial"],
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
# РИС. 3. Анатомия шестиминутного выступления (8 слайдов) и 4 опоры закрытия
# ===========================================================================
def build_fig3() -> Path:
    W, H = 172.0, 70.0
    fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
    fig.patch.set_facecolor(WHITE)

    canvas = fig.add_axes([0, 0, 1, 1])
    canvas.set_xlim(0, W)
    canvas.set_ylim(0, H)
    canvas.axis("off")

    # Заголовок верхней панели + компактная однострочная легенда справа (полностью вне поля графика!)
    canvas.text(
        1.5, 67.3,
        "А. Анатомия 6-минутного выступления (8 слайдов)",
        fontsize=8.6, fontweight="bold", color=DK2, va="center", ha="left",
    )
    # Элемент легенды 1: Визуальный питч
    canvas.plot([101.5, 108.5], [67.3, 67.3], color=BLUE, lw=1.9, ls="-", zorder=4)
    canvas.scatter([105.0], [67.3], s=22, marker="o", facecolor=BLUE, edgecolor=WHITE, lw=0.6, zorder=5)
    canvas.text(109.7, 67.3, "Визуальный питч", fontsize=7.8, color=DK2, va="center", ha="left")

    # Элемент легенды 2: «Стена текста»
    canvas.plot([138.0, 145.0], [67.3, 67.3], color=RED, lw=1.45, ls="--", zorder=4)
    canvas.scatter([141.5], [67.3], s=22, marker="x", color=RED, lw=1.25, zorder=5)
    canvas.text(146.2, 67.3, "«Стена текста»", fontsize=7.8, color=DK2, va="center", ha="left")

    canvas.plot([1.5, 170.5], [65.1, 65.1], color=tint(BLUE, 0.35), lw=0.7)

    # График кривой внимания (отступы слева 14.2 мм и справа 6.3 мм -> 0 обрезки осей и меток!)
    ax_x0, ax_y0, ax_w, ax_h = 14.2, 39.2, 151.5, 24.4
    ax = fig.add_axes(mm_rect(W, H, ax_x0, ax_y0, ax_w, ax_h))
    ax.set_facecolor(WHITE)
    ax.set_xlim(0.0, 6.0)
    ax.set_ylim(0.0, 114.0)

    for yv in (25, 50, 75, 100):
        ax.axhline(yv, color=tint(DK2, 0.14), lw=0.5, ls=":", zorder=0)
    for xv in range(1, 6):
        ax.axvline(xv, color=tint(DK2, 0.12), lw=0.5, ls=":", zorder=0)

    t = np.linspace(0.0, 6.0, 400)
    good_knots_t = np.array([0.0, 0.36, 0.85, 1.25, 1.85, 2.65, 3.45, 4.25, 4.95, 5.55, 6.0])
    good_knots_y = np.array([62,  91,   79,   71,   90,   96,   86,   78,   75,   87,   84], dtype=float)
    y_good = pchip_interp(good_knots_t, good_knots_y, t)

    bad_knots_t = np.array([0.0, 0.36, 0.90, 1.60, 2.50, 3.60, 4.70, 5.50, 6.0])
    bad_knots_y = np.array([60,  79,   53,   33,   23,   21,   25,   37,   45], dtype=float)
    y_bad = pchip_interp(bad_knots_t, bad_knots_y, t)

    mask_risk = (t >= 0.90) & (t <= 5.45)
    ax.fill_between(
        t[mask_risk], y_bad[mask_risk], y_good[mask_risk],
        facecolor=tint(RED, 0.10), edgecolor=tint(RED, 0.45),
        hatch="///", lw=0.0, zorder=1,
    )

    ax.plot(t, y_good, color=BLUE, lw=2.0, ls="-", zorder=3)
    ax.plot(t, y_bad, color=RED, lw=1.45, ls="--", zorder=3)

    ax.scatter([0.36, 2.65, 5.55], [91, 96, 87], s=26, marker="o",
               facecolor=BLUE, edgecolor=WHITE, linewidth=0.7, zorder=4)
    bx_pts = np.array([1.85, 3.60, 4.70])
    ax.scatter(bx_pts, pchip_interp(bad_knots_t, bad_knots_y, bx_pts),
               s=26, marker="x", color=RED, linewidth=1.3, zorder=4)

    # Подписи пиков (с чистым воздухом над кривой)
    ax.text(
        0.50, 102.5, "Пик 1: крючок", fontsize=7.9, fontweight="bold", color=DK2,
        va="center", ha="left",
        bbox=dict(boxstyle="round,pad=0.14", fc=WHITE, ec="none", alpha=0.88), zorder=5,
    )
    ax.text(
        2.75, 106.5, "Пик 2: показ прототипа и графика ±6,8 %", fontsize=7.9, fontweight="bold", color=DK2,
        va="center", ha="center",
        bbox=dict(boxstyle="round,pad=0.14", fc=WHITE, ec="none", alpha=0.88), zorder=5,
    )
    ax.text(
        5.55, 98.5, "Финал", fontsize=7.8, fontweight="bold", color=DK2,
        va="center", ha="center",
        bbox=dict(boxstyle="round,pad=0.12", fc=WHITE, ec="none", alpha=0.88), zorder=5,
    )

    # Выноска зоны риска с видимым древком стрелки
    ax.annotate(
        "Зона риска: просадка внимания при «стене текста»",
        xy=(3.45, 25.0), xytext=(3.45, 57.0),
        ha="center", va="center", fontsize=7.8, fontweight="bold", color=DK2,
        bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=RED, lw=0.8, ls="--"),
        arrowprops=dict(arrowstyle="-|>", mutation_scale=9.5, color=RED, lw=1.05, shrinkA=2, shrinkB=2),
        zorder=6,
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xticks([0, 1, 2, 3, 4, 5, 6])
    ax.set_xticklabels(["0", "1", "2", "3", "4", "5", "6 мин"], fontsize=8.0)
    ax.tick_params(axis="x", length=2.5, pad=1.5)
    ax.set_yticks([20, 60, 96])
    ax.set_yticklabels(["Низ.", "Сред.", "Пик"], fontsize=7.8)
    ax.tick_params(axis="y", length=2.5, pad=2.0)
    ax.set_ylabel("Внимание", fontsize=8.0, fontweight="bold", labelpad=2.5)

    # -----------------------------------------------------------------------
    # Полоса из 8 слайдов, строго выровненная по 0..6 мин (y = 22.8..34.4 мм)
    # -----------------------------------------------------------------------
    slides = [
        (0.00, 0.68, "1.\nКрючок",            tint(BLUE, 0.14),   BLUE,   None,   "-",  1.0,  False),
        (0.68, 1.42, "2. Цель\nи границы",     tint(DK2, 0.07),    DK2,    None,   "-",  0.85, False),
        (1.42, 2.24, "3.\nПрототип",           tint(GREEN, 0.13),  GREEN,  None,   "-",  1.1,  True),
        (2.24, 3.12, "4. График\n±6,8 %",      tint(GREEN, 0.11),  GREEN,  "///",  "-",  1.0,  False),
        (3.12, 3.98, "5. Проба у\nвладельцев", tint(BLUE, 0.10),   BLUE,   "...",  "-",  0.9,  False),
        (3.98, 4.66, "6. План\nи факт",        tint(ORANGE, 0.14), ORANGE, None,   "--", 0.95, False),
        (4.66, 5.34, "7. Ограни-\nчения",      tint(RED, 0.10),    RED,    "\\\\", "--", 0.95, False),
        (5.34, 6.00, "8. След.\nшаг",          tint(BLUE, 0.16),   DK2,    None,   "-",  1.05, True),
    ]

    bar_y = 22.8
    bar_h = 11.4
    canvas.text(12.8, bar_y + bar_h / 2.0, "Слайды\n1–8", fontsize=7.9, fontweight="bold",
                color=DK2, va="center", ha="right")

    for t0, t1, lbl, fc, ec, htc, ls, lw, is_double in slides:
        x_left = ax_x0 + (t0 / 6.0) * ax_w + 0.35
        w_box = ((t1 - t0) / 6.0) * ax_w - 0.70
        rect = FancyBboxPatch(
            (x_left, bar_y), w_box, bar_h,
            boxstyle="round,pad=0.0,rounding_size=1.1",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=2,
        )
        canvas.add_patch(rect)
        if htc:
            hrect = FancyBboxPatch(
                (x_left, bar_y), w_box, bar_h,
                boxstyle="round,pad=0.0,rounding_size=1.1",
                facecolor="none", edgecolor=tint(ec, 0.45), linewidth=0.0, hatch=htc, zorder=2.2,
            )
            canvas.add_patch(hrect)
            bdr = FancyBboxPatch(
                (x_left, bar_y), w_box, bar_h,
                boxstyle="round,pad=0.0,rounding_size=1.1",
                facecolor="none", edgecolor=ec, linewidth=lw, linestyle=ls, zorder=2.5,
            )
            canvas.add_patch(bdr)
        if is_double:
            inner = FancyBboxPatch(
                (x_left + 0.85, bar_y + 0.85), w_box - 1.70, bar_h - 1.70,
                boxstyle="round,pad=0.0,rounding_size=0.7",
                facecolor="none", edgecolor=ec, linewidth=0.55, linestyle="-", zorder=2.6,
            )
            canvas.add_patch(inner)

        txt_bbox = dict(boxstyle="round,pad=0.10", fc=WHITE, ec="none", alpha=0.82) if htc else None
        canvas.text(
            x_left + w_box / 2.0, bar_y + bar_h / 2.0, lbl,
            fontsize=7.7, fontweight="bold" if is_double else "normal",
            color=DK2, va="center", ha="center", linespacing=1.12,
            bbox=txt_bbox, zorder=4,
        )

    # -----------------------------------------------------------------------
    # Нижняя полоса: 4 опоры закрытия проекта (y = 2.0..19.8 мм)
    # -----------------------------------------------------------------------
    canvas.text(
        1.5, 19.2,
        "Б. Четыре опоры закрытия проекта",
        fontsize=8.6, fontweight="bold", color=DK2, va="center", ha="left",
    )
    canvas.plot([1.5, 170.5], [17.1, 17.1], color=tint(GREEN, 0.40), lw=0.7)

    # (маркер, сдвиг маркера от центра карточки влево в мм, заголовок, подпись, fc, ec, ls, double, strip)
    pillars = [
        ("o", 13.8, "1. Самоприёмка",     "критерии «да / нет»",  tint(BLUE, 0.10),   BLUE,   "-",  False, None),
        ("s",  9.8, "2. Отчёт",           "5–7 стр., факты и ТЗ", tint(DK2, 0.06),    DK2,    "--", False, "///"),
        ("^", 15.8, "3. Защита и ответы", "6 мин + вопросы",      tint(GREEN, 0.11),  GREEN,  "-",  True,  None),
        ("D", 15.6, "4. Уроки в журнале", "выводы на будущее",    tint(ORANGE, 0.12), ORANGE, "-",  False, "..."),
    ]
    gap = 4.6
    card_w = (169.0 - 3 * gap) / 4.0  # 38.8 мм
    card_h = 13.4
    card_y = 2.0

    for i, (mk, mk_off, title, sub, fc, ec, ls, is_double, strip_h) in enumerate(pillars):
        cx = 1.5 + i * (card_w + gap)
        box = FancyBboxPatch(
            (cx, card_y), card_w, card_h,
            boxstyle="round,pad=0.0,rounding_size=1.4",
            facecolor=fc, edgecolor=ec, linewidth=1.1, linestyle=ls, zorder=2,
        )
        canvas.add_patch(box)
        if is_double:
            inb = FancyBboxPatch(
                (cx + 0.95, card_y + 0.95), card_w - 1.9, card_h - 1.9,
                boxstyle="round,pad=0.0,rounding_size=0.9",
                facecolor="none", edgecolor=ec, linewidth=0.55, zorder=2.5,
            )
            canvas.add_patch(inb)
        if strip_h:
            strip = Rectangle(
                (cx + 0.6, card_y + 0.6), 2.5, card_h - 1.2,
                facecolor="none", edgecolor=tint(ec, 0.55), hatch=strip_h, lw=0.0, zorder=2.4,
            )
            canvas.add_patch(strip)

        inner_cx = cx + (card_w + 2.4) / 2.0 if strip_h else cx + card_w / 2.0
        # Плотная связка векторного маркера и заголовка по центру карточки
        canvas.scatter([inner_cx - mk_off + 1.2], [card_y + 9.2], s=24, marker=mk,
                       facecolor=ec, edgecolor=WHITE, linewidth=0.55, zorder=4)
        canvas.text(inner_cx + 1.6, card_y + 9.1, title, fontsize=8.0, fontweight="bold",
                    color=DK2, va="center", ha="center", zorder=4)
        canvas.text(inner_cx, card_y + 4.0, sub, fontsize=7.9, color=DK1, va="center", ha="center", zorder=4)

        if i < 3:
            arr = FancyArrowPatch(
                (cx + card_w + 0.4, card_y + card_h / 2.0),
                (cx + card_w + gap - 0.4, card_y + card_h / 2.0),
                arrowstyle="-|>", mutation_scale=8.5,
                color=DK2, lw=1.2, zorder=4,
            )
            canvas.add_patch(arr)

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


def main() -> None:
    configure_rc()
    paths = [build_fig3(), build_fig4(), build_fig6()]
    for p in paths:
        print(f"OK: {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
