# -*- coding: utf-8 -*-
"""Образец презентации к питч-защите: «Умный горшок» (сквозной пример курса).

Восемь слайдов на 7 минут и два запасных. В заметках к каждому слайду — кто говорит,
сколько секунд и текст речи. Числа совпадают с разделом «Пример: умный горшок» главы
«Питч-защита и презентация проекта» методических указаний (таблица слайдов и три вопроса жюри).
Палитра, кегли и геометрия — tools/marp/guap-brand/BRAND.md. Дорожной карты курса в образце нет:
это презентация команды, а не преподавателя.

Запуск:
    python3 tools/pptx/build_Zanyatie_16_Pitch_Obrazec.py
    soffice --headless --convert-to pdf --outdir zanyatiya zanyatiya/Zanyatie_16_Pitch_Obrazec_Gorshok.pptx
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "tools" / "marp" / "guap-brand"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "zanyatiya" / "Zanyatie_16_Pitch_Obrazec_Gorshok.pptx"

# Палитра ГУАП (BRAND.md); LIGHT — светлый оттенок accent1 для полос таблиц
DK2, BLUE, RED, GREEN, WHITE = "002C5F", "005AAA", "E70F47", "009A49", "FFFFFF"
DK1, LIGHT = "242834", "E5EEF7"
FONT = "Arial"
TEAM = "Умный горшок · защита проекта"

# ── Данные проекта (сверены с главой) ──────────────────────────────────────
DEVIATION = [4, 6, 3, 7, 5, 8, 13, 6, 4, 5]          # расхождение с весовым методом, %, циклы 1–10
CONTROL = [38.0, 41.5, 35.0, 44.0, 40.0, 37.5, 46.0, 39.0, 42.5, 36.0]  # весовой метод, % влажности
SIGN = [1, -1, 1, 1, -1, 1, 1, -1, 1, -1]
TOLERANCE = 10
REPEAT_7 = 6                                         # повтор цикла 7 через 30 минут, %
BUDGET = [("Ёмкостный датчик влажности", 250), ("Микроконтроллер (плата)", 450),
          ("Три светодиода и резисторы", 100), ("Горшок и корпус для платы", 350),
          ("Провода, разъёмы, кабель питания", 200)]
assert sum(c for _, c in BUDGET) == 1350
assert sum(d <= TOLERANCE for d in DEVIATION) == 9


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


# ── Хелперы ─────────────────────────────────────────────────────────────────
def _runs(p, spec, size, color, bold):
    """spec — строка или список (текст, {bold, color, size, italic})."""
    parts = [(spec, {})] if isinstance(spec, str) else spec
    for text, o in parts:
        r = p.add_run()
        r.text = text
        f = r.font
        f.name = FONT
        f.size = Pt(o.get("size", size))
        f.bold = o.get("bold", bold)
        f.italic = o.get("italic", False)
        f.color.rgb = rgb(o.get("color", color))


def text(slide, x, y, w, h, paras, size=18, color=DK2, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, space=6, line=1.1):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    items = []
    for spec in (paras if isinstance(paras, list) else [paras]):
        # перенос строки внутри строки — отдельный абзац: иначе выравнивание ломается в LibreOffice
        parts = spec.split("\n") if isinstance(spec, str) else [spec]
        items += [(part, k == len(parts) - 1) for k, part in enumerate(parts)]
    for i, (spec, last) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(space if last else 0)
        _runs(p, spec, size, color, bold)
    return tb


def box(slide, x, y, w, h, fill=None, line=BLUE, width=1.25, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(width)
    else:
        s.line.fill.background()
    style = s._element.find(qn("p:style"))  # без стиля темы: ни тени, ни чужих цветов
    if style is not None:
        s._element.remove(style)
    return s


def arrow(slide, x, y, w=0.45, h=0.32, color=BLUE):
    return box(slide, x, y, w, h, fill=color, line=None, shape=MSO_SHAPE.RIGHT_ARROW)


def table(slide, x, y, widths, rows, size=14, row_h=0.42, head_h=None, highlight=()):
    """rows[0] — шапка. Ячейка — строка или (текст, {bold, color}). highlight — номера строк с полужирным."""
    shp = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y),
                                 Inches(sum(widths)), Inches(row_h * len(rows)))
    t = shp.table
    t.first_row = True
    for j, wd in enumerate(widths):
        t.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(head_h if (i == 0 and head_h) else row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(BLUE if i == 0 else (LIGHT if i % 2 == 0 else WHITE))
            txt, o = (val, {}) if isinstance(val, str) else val
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = o.get("align", PP_ALIGN.LEFT)
            _runs(p, txt, size, WHITE if i == 0 else o.get("color", DK2), i == 0 or i in highlight or o.get("bold", False))
    return t


def notes(slide, who, sec, speech):
    dur = f"{sec // 60} мин {sec % 60} с" if sec >= 60 and sec % 60 else (f"{sec // 60} мин" if sec >= 60 else f"{sec} с")
    head = f"Говорит: {who} · около {dur}" if who else "Запасной слайд: показываем только при вопросе жюри"
    slide.notes_slide.notes_text_frame.text = head + "\n\n" + speech


def content_slide(prs, n, title, lead=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.6, 0.38, 10.6, 0.55, title, size=26, color=BLUE, bold=True)
    s.shapes.add_picture(str(BRAND / "guap-logo-compact.png"), Inches(11.62), Inches(0.45), Inches(1.11), Inches(0.34))
    if lead:
        text(s, 0.6, 1.0, 12.1, 0.55, lead, size=20, color=DK2)
    text(s, 0.6, 7.0, 8.0, 0.3, TEAM, size=11, color=DK2)
    text(s, 11.9, 7.0, 0.85, 0.3, str(n), size=11, color=DK2, align=PP_ALIGN.RIGHT)
    return s


# ── Рисунок к слайду 5 ──────────────────────────────────────────────────────
def accuracy_chart(path: Path):
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "Liberation Sans", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(6.9, 4.7), dpi=200)
    cyc = list(range(1, 11))
    for c, d in zip(cyc, DEVIATION):
        bad = d > TOLERANCE
        ax.bar(c, d, width=0.62, color="#" + (RED if bad else BLUE), edgecolor="#" + DK2, linewidth=0.6,
               hatch="///" if bad else None, zorder=2)
        ax.text(c, d + 0.35, f"{d}", ha="center", va="bottom", fontsize=12, color="#" + DK2,
                fontweight="bold" if bad else "normal")
    ax.axhline(TOLERANCE, color="#" + DK2, lw=1.6, ls="--", zorder=3)
    ax.text(0.45, TOLERANCE + 0.35, "допуск 10 %", fontsize=12, color="#" + DK2, fontweight="bold", va="bottom")
    ax.annotate("цикл 7: мерили сразу после полива;\nповтор через 30 минут — 6 %", xy=(7.3, 12.6), xytext=(8.0, 15.2),
                fontsize=11.5, color="#" + DK2, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color="#" + DK2, lw=0.9))
    ax.set_xticks(cyc)
    ax.set_xlim(0.3, 10.7)
    ax.set_ylim(0, 18)
    ax.set_xlabel("цикл полива", fontsize=12, color="#" + DK2)
    ax.set_ylabel("расхождение с весовым методом, %", fontsize=12, color="#" + DK2)
    ax.tick_params(colors="#" + DK2, labelsize=12)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#" + DK2)
    ax.grid(axis="y", color="#" + LIGHT, lw=0.8, zorder=0)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


# ── Слайды ──────────────────────────────────────────────────────────────────
def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    tmp = Path(tempfile.mkdtemp(prefix="obrazec_"))

    # 1. Титул
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.shapes.add_picture(str(BRAND / "guap-logo-full.png"), Inches(0.6), Inches(0.45), Inches(3.09))
    text(s, 0.6, 2.2, 11.5, 0.9, "Умный горшок", size=44, color=BLUE, bold=True)
    text(s, 0.6, 3.1, 11.5, 0.6, "Индикатор полива комнатного растения по влажности почвы", size=24)
    roles = [("Лидер", "Участник 1"), ("Аналитик", "Участник 2"), ("Технический эксперт", "Участник 3"), ("Коммуникатор", "Участник 4")]
    for k, (role, name) in enumerate(roles):
        x = 0.6 + k * 3.08
        box(s, x, 4.3, 2.89, 1.3, fill=WHITE, line=BLUE)
        text(s, x + 0.12, 4.4, 2.65, 1.15, [[(role, {"bold": True, "color": BLUE})], name], size=18, space=2)
    text(s, 0.6, 6.55, 12, 0.4, "Защита проекта · ГУАП, Кафедра физики (№ 3)", size=14)
    notes(s, "лидер", 20,
          "Здравствуйте. Мы команда проекта «Умный горшок». Мы сделали индикатор, который показывает, "
          "когда комнатное растение пора поливать, — по влажности почвы, а не на глаз. "
          "Нас четверо, и сегодня говорит каждый: я начну, дальше — коммуникатор, технический эксперт и аналитик.")

    # 2. Проблема
    s = content_slide(prs, 2, "Проблема и для кого",
                      "Растения поливают «на глаз»: перелив и пересушивание видно, когда растение уже пострадало")
    text(s, 0.6, 1.95, 5.2, 1.6, "4 из 5", size=96, color=BLUE, bold=True)
    text(s, 0.6, 3.6, 5.2, 1.5, "владельцев растений поливают по расписанию или на ощупь — так ответили пятеро, "
                                "с кем мы поговорили", size=18)
    box(s, 6.4, 2.0, 6.33, 3.35, fill=LIGHT, line=None)
    text(s, 6.65, 2.15, 5.9, 3.1, [
        [("Для кого", {"bold": True, "color": BLUE, "size": 20})],
        "Студенты и сотрудники с 1–3 растениями в комнате или на рабочем месте",
        "Уезжают на несколько дней и не знают, полить перед отъездом или нет",
        [("Сейчас у них нет обратной связи от почвы", {"bold": True})],
    ], size=18, space=10)
    notes(s, "коммуникатор", 40,
          "Растения обычно поливают на глаз или по расписанию. Беда в том, что перелив и пересушивание "
          "становятся видны поздно — когда листья уже пожелтели или поникли. Мы поговорили с пятью владельцами "
          "растений: четверо из пяти поливают по расписанию или на ощупь. Наш пользователь — студент или "
          "сотрудник, у которого одно-три растения в комнате или на рабочем месте и который иногда уезжает "
          "на несколько дней. Ему нужна подсказка от самой почвы.")

    # 3. Цель и границы
    s = content_slide(prs, 3, "Цель и границы", "Цель из паспорта проекта — по ней мы и проверяли результат")
    box(s, 0.6, 1.65, 12.13, 1.35, fill=WHITE, line=BLUE, width=2)
    text(s, 0.8, 1.72, 11.8, 1.25,
         [[("К защите: ", {"bold": True, "color": BLUE}),
           ("прототип горшка с датчиком влажности и индикатором «сухо / норма / перелив». Расхождение с контрольным "
            "измерением — не больше ±10 % в 10 циклах полива; проверка — три недели на живом растении.", {})]],
         size=20, anchor=MSO_ANCHOR.MIDDLE)
    cols = [("Делаем  ✓", GREEN, ["Прототип с одним датчиком", "Индикатор из трёх светодиодов",
                                  "Калибровка на одном грунте", "Пробу у владельцев растений"]),
            ("Не делаем  ×", RED, ["Автополив", "Мобильное приложение",
                                   "Теплицы и кашпо больше 5 литров", "Влагозащиту корпуса"])]
    for k, (head, col, items) in enumerate(cols):
        x = 0.6 + k * 6.2
        box(s, x, 3.3, 5.93, 0.5, fill=col, line=None)
        text(s, x + 0.15, 3.33, 5.6, 0.45, head, size=20, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        box(s, x, 3.8, 5.93, 2.85, fill=WHITE, line=col, width=1.5)
        text(s, x + 0.2, 3.95, 5.5, 2.6, ["•  " + i for i in items], size=18, space=8)
    notes(s, "лидер", 45,
          "Цель мы записали в паспорте проекта в начале семестра: к защите — прототип горшка с датчиком влажности "
          "и индикатором из трёх состояний: сухо, норма, перелив. Показание должно расходиться с контрольным "
          "измерением не больше чем на десять процентов в десяти циклах полива, а проверка — три недели на живом "
          "растении. Чтобы успеть, мы сразу договорились, чего не делаем: автополив, приложение, большие кашпо и "
          "влагозащиту корпуса. Калибруем на одном грунте — это тоже граница, к ней мы ещё вернёмся.")

    # 4. Решение и аналоги
    s = content_slide(prs, 4, "Решение и аналоги", "Индикатор показывает влажность постоянно и стоит 1350 ₽")
    chain = ["Ёмкостный датчик\nвлажности в грунте", "Микроконтроллер\nсравнивает с порогами",
             "Три светодиода:\nсухо · норма · перелив"]
    for k, lab in enumerate(chain):
        x = 0.6 + k * 4.2
        box(s, x, 1.7, 3.55, 1.1, fill=LIGHT if k != 1 else BLUE, line=BLUE)
        text(s, x + 0.1, 1.72, 3.35, 1.05, lab, size=18, bold=True, color=DK2 if k != 1 else WHITE,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=0)
        if k < 2:
            arrow(s, x + 3.62, 2.08)
    table(s, 0.6, 3.15, [3.6, 4.0, 4.53], [
        ["Способ", "Чем хорош", "Чего не хватает"],
        ["Полив на ощупь", "Бесплатно", "Нет обратной связи от почвы"],
        ["Стрелочный влагомер", "Показывает влажность", "Только пока его держат в грунте"],
        ["Автополив", "Поливает сам", "От нескольких тысяч рублей, рассчитан на теплицу"],
        [("Наш прототип", {"bold": True, "color": BLUE}), ("1350 ₽, показывает всё время", {"bold": True, "color": BLUE}),
         "Не поливает сам — это граница проекта"],
    ], size=16, row_h=0.62)
    notes(s, "технический эксперт", 50,
          "Как это устроено. В грунте стоит ёмкостный датчик влажности. Микроконтроллер сравнивает его показание "
          "с двумя порогами и зажигает один из трёх светодиодов: сухо, норма или перелив. Что есть сейчас? "
          "Полив на ощупь бесплатный, но обратной связи нет. Стрелочный влагомер показывает влажность, только пока "
          "его держат в грунте. Автополив стоит от нескольких тысяч рублей и рассчитан на теплицу. Наш прототип "
          "обошёлся в 1350 рублей и показывает влажность всё время. Сам он не поливает — так мы и задумали.")

    # 5. Результат
    s = content_slide(prs, 5, "Точность датчика", "9 из 10 циклов — в допуске ±10 %; цикл 7 разобрали отдельно")
    chart = tmp / "accuracy.png"
    accuracy_chart(chart)
    s.shapes.add_picture(str(chart), Inches(0.45), Inches(1.6), Inches(6.9))
    text(s, 7.55, 1.62, 5.2, 0.4, "Критерии приёмки из паспорта", size=18, color=BLUE, bold=True)
    table(s, 7.55, 2.05, [2.55, 1.75, 0.88], [
        ["Критерий", "Факт", "Итог"],
        ["Расхождение ≤ 10 % во всех 10 циклах", "9 из 10; цикл 7 — 13 %", ("нет", {"bold": True, "color": RED})],
        ["Три состояния индикатора различимы", "сухо, норма, перелив", ("да", {"bold": True, "color": GREEN})],
        ["Три недели на живом растении", "три недели без сбоев", ("да", {"bold": True, "color": GREEN})],
        ["Владельцы поливают по индикатору", "двое из двоих, без переливов", ("да", {"bold": True, "color": GREEN})],
    ], size=14, row_h=0.86, head_h=0.42)
    text(s, 7.55, 6.1, 5.2, 0.8, [[("Показ: ", {"bold": True}), ("горшок на столе — сухой грунт, норма, перелив", {})]],
         size=16)
    notes(s, "аналитик", 90,
          "Главное, что мы проверяли, — точность. [Берёт горшок со стола.] Вот прототип: в сухом грунте горит "
          "один светодиод, после полива — другой, если налить лишнего — третий. Теперь цифры. Мы провели десять "
          "циклов полива и каждый раз сравнивали показание датчика с весовым методом: взвешивали горшок и "
          "считали влажность по массе. На графике — расхождение по циклам, пунктир — допуск десять процентов. "
          "Девять циклов из десяти — в допуске. В седьмом цикле вышло тринадцать процентов: мы мерили сразу после "
          "полива, вода ещё не разошлась по грунту. Повторили замер через полчаса — шесть процентов. "
          "Поэтому по первому критерию приёмки честно ставим «нет»: условие было — все десять циклов. "
          "Остальные три критерия выполнены: три состояния различимы, прототип отработал три недели на живом "
          "растении, и владельцы поливали по нему без переливов. Об этом — следующий слайд.")

    # 6. Проба на пользователях
    s = content_slide(prs, 6, "Проба на пользователях", "Двое владельцев растений неделю поливали только по индикатору")
    cards = [("2 × 7", "два владельца,\nпо неделе каждый"), ("0", "переливов\nза две недели"),
             ("1", "просьба\nот пользователей")]
    for k, (big, lab) in enumerate(cards):
        x = 0.6 + k * 4.15
        box(s, x, 1.75, 3.8, 2.4, fill=LIGHT, line=None)
        text(s, x, 1.8, 3.8, 1.25, big, size=60, color=BLUE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x, 3.05, 3.8, 1.0, lab, size=18, align=PP_ALIGN.CENTER, space=0)
    box(s, 0.6, 4.5, 12.13, 1.9, fill=WHITE, line=BLUE, width=2)
    text(s, 0.85, 4.62, 11.7, 1.7, [
        [("Просьба: ", {"bold": True, "color": BLUE}), ("«На солнечном подоконнике светодиод почти не видно»", {"italic": True})],
        [("Что изменили: ", {"bold": True, "color": BLUE}), ("увеличили яркость — теперь индикатор виден и днём на солнце", {})],
    ], size=20, space=14, anchor=MSO_ANCHOR.MIDDLE)
    notes(s, "коммуникатор", 40,
          "Мы отдали прототип двум владельцам растений, каждому на неделю, и попросили поливать только по "
          "индикатору. За две недели — ни одного перелива. Одна просьба: на солнечном подоконнике светодиод почти "
          "не видно. Мы увеличили яркость, и теперь индикатор виден и днём. Почему владельцев двое, а не четверо, "
          "как было в плане, — расскажем на следующем слайде.")

    # 7. План против факта
    s = content_slide(prs, 7, "План против факта", "Два отклонения по неделе — дата защиты не сдвинулась")
    table(s, 0.6, 1.7, [3.4, 1.9, 6.83], [
        ["Что пошло не по плану", "Отклонение", "Что решили"],
        ["Датчик ехал дольше", "+1 неделя", "Резерв времени (буфер) ушёл на ожидание; к контрольной точке успели"],
        ["Калибровка заняла больше", "+1 неделя", "По решению, записанному в журнал заранее: проба у двух владельцев вместо четырёх"],
        [("Дата защиты", {"bold": True}), ("0", {"bold": True}), ("Не сдвинулась", {"bold": True})],
    ], size=16, row_h=0.8, head_h=0.5)
    box(s, 0.6, 4.95, 5.95, 1.55, fill=LIGHT, line=None)
    text(s, 0.8, 5.05, 5.6, 1.4, [[("Сократили", {"bold": True, "color": BLUE})], "Пробу на пользователях: 4 → 2 владельца"],
         size=18, space=6)
    box(s, 6.78, 4.95, 5.95, 1.55, fill=LIGHT, line=None)
    text(s, 6.98, 5.05, 5.6, 1.4, [[("Сохранили", {"bold": True, "color": BLUE})], "Все 10 циклов замеров — на них стоит главный критерий"],
         size=18, space=6)
    notes(s, "лидер", 60,
          "Теперь о том, где было сложно. Первое: датчик ехал на неделю дольше, чем мы планировали. Резерв времени "
          "ушёл на ожидание, но к контрольной точке мы успели. Второе: калибровка заняла лишнюю неделю. На этот "
          "случай у нас было решение, записанное в журнал заранее, ещё на контрольной точке: если не успеваем, "
          "сокращаем пробу на пользователях с четырёх владельцев до двух. Так и сделали. А десять циклов замеров "
          "мы сохранили целиком — на них стоит главный критерий. Дата защиты не сдвинулась.")

    # 8. Опыт и развитие
    s = content_slide(prs, 8, "Опыт и развитие")
    text(s, 0.6, 1.15, 6.6, 0.45, "Чему научились", size=20, color=BLUE, bold=True)
    text(s, 0.6, 1.65, 6.6, 3.3, [
        "•  Критичные детали заказывать в первую неделю",
        "•  Методику замера записывать до калибровки, а не после",
        "•  Репетировать с часами: первая репетиция шла 9 минут",
    ], size=18, space=12)
    text(s, 7.55, 1.15, 5.2, 0.45, "Что дальше", size=20, color=BLUE, bold=True)
    text(s, 7.55, 1.65, 5.2, 3.3, [
        "•  Влагозащищённый корпус",
        "•  Калибровка на трёх разных грунтах: те же 10 циклов",
    ], size=18, space=12)
    box(s, 0.6, 4.75, 12.13, 1.75, fill=DK2, line=None)
    text(s, 0.9, 4.8, 11.5, 1.65,
         "Индикатор подсказывает, когда поливать: 9 из 10 циклов — в допуске, двое владельцев неделю поливали "
         "по нему без переливов",
         size=22, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    notes(s, "технический эксперт", 45,
          "Что мы унесём из проекта. Первое: критичные детали надо заказывать в первую неделю — из-за датчика мы "
          "потеряли резерв времени. Второе: методику замера нужно записать до калибровки; история с седьмым циклом — "
          "как раз об этом. Третье: репетировать с часами — наша первая репетиция шла девять минут. Дальше мы бы "
          "сделали влагозащищённый корпус и повторили те же десять циклов на трёх разных грунтах. Итог: индикатор "
          "подсказывает, когда поливать. Спасибо, мы готовы ответить на вопросы.")

    # 9. Запасной: замеры
    s = content_slide(prs, 9, "Все замеры", "Запасной слайд — открываем, если жюри спросит, как считали точность")
    rows = [["Цикл", "Весовой метод, %", "Датчик, %", "Расхождение, %"]]
    for c, (w, d, sg) in enumerate(zip(CONTROL, DEVIATION, SIGN), start=1):
        sensor = round(w * (1 + sg * d / 100), 1)
        assert round(abs(sensor - w) / w * 100) == d
        bad = d > TOLERANCE
        mark = {"bold": True, "color": RED} if bad else {}
        rows.append([(str(c), mark), (f"{w:.1f}".replace(".", ","), mark), (f"{sensor:.1f}".replace(".", ","), mark),
                     (str(d), mark)])
    rows.append([("7, повтор", {"bold": True}), "46,0", "48,8", ("6", {"bold": True, "color": GREEN})])
    assert round(abs(48.8 - 46.0) / 46.0 * 100) == REPEAT_7
    table(s, 0.6, 1.65, [1.5, 2.2, 1.7, 2.0], rows, size=14, row_h=0.4)
    box(s, 8.4, 1.65, 4.33, 4.8, fill=LIGHT, line=None)
    text(s, 8.6, 1.8, 3.95, 4.6, [
        [("Как мерили", {"bold": True, "color": BLUE})],
        "Контроль — весовой метод: взвешиваем горшок и считаем влажность по массе сухого грунта",
        "Расхождение — разница показаний в процентах от контроля",
        "После цикла 7 в методику записали: мерить не раньше чем через 30 минут после полива",
    ], size=16, space=10)
    notes(s, "", 0,
          "Если спросят, как считали точность или почему в седьмом цикле тринадцать процентов: здесь все десять "
          "циклов. Контроль — весовой метод. Расхождение — разница показаний в процентах от контрольного значения. "
          "Седьмой цикл мерили сразу после полива; повтор через тридцать минут дал шесть процентов, и с тех пор "
          "в методике записано: мерить не раньше чем через полчаса после полива. Отвечает аналитик.")

    # 10. Запасной: схема и смета
    s = content_slide(prs, 10, "Схема и смета", "Запасной слайд — открываем, если жюри спросит об устройстве или стоимости")
    box(s, 0.6, 1.75, 2.9, 1.0, fill=LIGHT, line=BLUE)
    text(s, 0.6, 1.75, 2.9, 1.0, "Кабель USB 5 В\n(питание)", size=16, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=0)
    box(s, 0.6, 3.45, 2.9, 1.0, fill=LIGHT, line=BLUE)
    text(s, 0.6, 3.45, 2.9, 1.0, "Ёмкостный датчик\n(аналоговый выход)", size=16, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=0)
    arrow(s, 3.6, 2.1)
    arrow(s, 3.6, 3.8)
    box(s, 4.15, 1.75, 2.6, 2.7, fill=BLUE, line=BLUE)
    text(s, 4.15, 1.75, 2.6, 2.7, "Микро-\nконтроллер\n\nаналоговый вход,\nтри выхода", size=16, color=WHITE, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=0)
    arrow(s, 6.85, 2.95)
    for k, (lab, col) in enumerate([("сухо", RED), ("норма", GREEN), ("перелив", BLUE)]):
        y = 1.75 + k * 0.95
        box(s, 7.4, y, 0.45, 0.45, fill=col, line=None, shape=MSO_SHAPE.OVAL)
        text(s, 7.95, y - 0.02, 1.6, 0.5, lab, size=16, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.6, 4.75, 6.5, 0.4, "Каждый светодиод — через свой резистор", size=14, color=DK2)
    rows = [["Статья", "₽"]] + [[n, (str(c), {"align": PP_ALIGN.RIGHT})] for n, c in BUDGET] + \
           [[("Итого", {"bold": True}), (str(sum(c for _, c in BUDGET)), {"bold": True, "align": PP_ALIGN.RIGHT})]]
    table(s, 9.0, 1.65, [2.93, 0.8], rows, size=14, row_h=0.6)
    notes(s, "", 0,
          "Если спросят, как устроен прототип или сколько он стоит: питание — кабель USB на пять вольт; датчик "
          "подключён к аналоговому входу микроконтроллера; три светодиода — каждый через свой резистор. Смета — "
          "1350 рублей, самая дорогая часть — плата микроконтроллера. Отвечает технический эксперт.")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("OK", OUT)


if __name__ == "__main__":
    build()
