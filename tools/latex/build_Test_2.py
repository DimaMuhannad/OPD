#!/usr/bin/env python3
"""
Генератор комплекта Теста 2 «Планирование и контроль» (ГУАП, Кафедра № 3):
  - testy/Test_2_Planirovanie_Variant_A.tex (ровно 2 стр. А4 — 1 двусторонний лист)
  - testy/Test_2_Planirovanie_Variant_B.tex (ровно 2 стр. А4 — 1 двусторонний лист)
  - testy/Test_2_Planirovanie_Klyuch.tex    (лист преподавателя с ключами и критериями)
  - testy/Test_2_Planirovanie_Pechat.tex    (4 стр. А4: Вариант А + Вариант Б для двусторонней печати)
  - testy/Test_2_key.json                   (машиночитаемые ключи обоих вариантов)
  - testy/Test_2_Vedomost.xlsx              (ведомость м631к и м531 с автоподсчётом и статистикой)
  - testy/Test_2_Razbor.md                  (разбор всех 20 заданий с ловушками для 5-минутного разбора)

Регламент: 15 минут · без конспектов и телефонов · максимум 30 баллов · зачтено от 15 · в БРС: результат ÷ 3.
Охват: занятия 5–9 (содержание/дерево проблем, WBS, Ганта/критический путь, риски/кошелёк часов, Такман/Белбин/журнал/план-факт).
Формат: 100 % объективная проверка (14 закрытых + 6 структурированных), без развёрнутых сочинений.
"""
from __future__ import annotations

import json
from pathlib import Path

import openpyxl
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[2]
TESTY_DIR = ROOT / "testy"

# ---------------------------------------------------------------------------
# Часть 1. 14 вопросов с выбором одного ответа (по 1 баллу = 14 баллов)
# В каждом элементе opts[0] — ВСЕГДА правильный ответ; позиции перемешиваются
# по таблицам POS_A / POS_B, а порядок вопросов в варианте Б — по ORDER_B.
# ---------------------------------------------------------------------------
MC = [
    {
        "id": "z5_scope",
        "topic": "Занятие 5 · Содержание проекта",
        "q": "Что такое содержание проекта (project scope) в терминах PMBOK?",
        "opts": [
            "Работа, которую нужно выполнить, чтобы получить продукт, услугу или результат с заданными характеристиками",
            "Характеристики и функции готового продукта, который получит заказчик по итогам проекта",
            "Список всех участников проектной команды, их ролей и зон ответственности по пакетам",
            "Календарные сроки и ключевые вехи, в которые проект должен быть полностью закончен",
        ],
        "why": "Содержание проекта (project scope) — это именно объём выполняемой работы; характеристики результата — это содержание продукта (product scope), частая подмена.",
    },
    {
        "id": "z5_problem",
        "topic": "Занятие 5 · Дерево проблем",
        "q": "Какая из формулировок подходит как центральная проблема дерева проблем?",
        "opts": [
            "Владельцы комнатных растений поливают их неправильно, и это заметно, когда растение уже пострадало",
            "Нет мобильного приложения и автоматического датчика для ежедневного учёта полива растений",
            "Нужно установить цифровой датчик влажности почвы в горшок с комнатным растением",
            "Готовые промышленные датчики влажности почвы в магазинах стоят слишком дорого для студентов",
        ],
        "why": "Центральная проблема описывает реальное нежелательное состояние. «Нет приложения» — скрытое решение, «нужно установить» — действие, «стоят дорого» — одна из причин.",
    },
    {
        "id": "z6_wbs_elem",
        "topic": "Занятие 6 · WBS",
        "q": "Что из перечисленного может быть элементом WBS (иерархической структуры работ) проекта умного горшка?",
        "opts": [
            "Прототип датчика влажности с индикатором",
            "Влажность почвы на глубине корней видна",
            "Изучить устройство датчиков влажности почвы",
            "Технический эксперт проектной команды",
        ],
        "why": "Элемент WBS — проверяемый результат (существительное). «Влажность видна» — цель-состояние, «изучить» — действие без результата, «эксперт» — исполнитель, а не элемент WBS.",
    },
    {
        "id": "z6_rule100",
        "topic": "Занятие 6 · Правило 100 %",
        "q": "В WBS команды нет письменного отчёта и презентации к защите. Какое правило нарушено?",
        "opts": [
            "Правило 100 %: в WBS входит вся работа проекта",
            "Требование SMART к формулировке цели проекта",
            "Правило «у каждого пакета один ответственный»",
            "Правило «в WBS не ставят даты и порядок работ»",
        ],
        "why": "Отчёт и презентация к защите — обязательная работа проекта. Если её нет в WBS, на неё не заложат время на диаграмме Ганта и в кошельке часов.",
    },
    {
        "id": "z6_package",
        "topic": "Занятие 6 · Пакет работ",
        "q": "Когда пакет работ в WBS дальше дробить не нужно?",
        "opts": [
            "Когда понятно, что предъявить, кто один отвечает и сколько времени он займёт",
            "Когда название пакета целиком помещается в одну ячейку таблицы на листе А4",
            "Когда вся команда согласна, что этот пакет важен для итоговой защиты проекта",
            "Когда на выполнение пакета выделены отдельные средства из бюджета проекта",
        ],
        "why": "Три критерия готовности пакета работ: проверяемый результат, ровно один ответственный и понятная оценка длительности.",
    },
    {
        "id": "z7_dep",
        "topic": "Занятие 7 · Зависимости работ",
        "q": "Пакет 2.2 «Циклы полива» ждёт завершения пакетов 1.3 (конец недели 3), 1.4 (конец недели 2) и 2.1 (конец недели 3). С какой недели может начаться 2.2?",
        "opts": [
            "С недели 4",
            "С недели 3",
            "С недели 2",
            "С недели 1, параллельно с ними",
        ],
        "why": "При зависимости «окончание → начало» пакет стартует только после самого позднего из предшественников (конец недели 3 → старт на неделе 4).",
    },
    {
        "id": "z7_cp",
        "topic": "Занятие 7 · Критический путь",
        "q": "Что такое критический путь в календарном плане проекта?",
        "opts": [
            "Самая длинная цепочка зависимых пакетов: её длина задаёт срок проекта, запаса времени у неё нет",
            "Цепочка технически самых сложных пакетов проекта, требующих наибольшей квалификации",
            "Перечень пакетов работ, за выполнение которых лично отвечает лидер проектной команды",
            "Набор пакетов работ, в которых команда выявила наибольшее количество красных рисков",
        ],
        "why": "Критическим пакет делает не техническая сложность и не риски, а нулевой резерв (запас) времени: любая задержка на нём сдвигает дату окончания проекта.",
    },
    {
        "id": "z7_buffer",
        "topic": "Занятие 7 · Буфер времени",
        "q": "Критический путь проекта составляет 8 недель, до защиты осталось 8 недель. Что команде нужно сделать?",
        "opts": [
            "Освободить неделю буфера (резерва времени), например урезав содержание пакета на критическом пути",
            "Оставить план без изменений: проект укладывается ровно в срок и ничего менять не нужно",
            "Увеличить запланированное число рабочих часов на каждого участника команды в неделю",
            "Перенести дату итоговой защиты проекта на одну неделю позже, чтобы появился запас",
        ],
        "why": "План «впритык» без буфера разрушается от первого же сбоя. Защита фиксирована, поэтому резерв освобождают за счёт содержания или параллельности на критическом пути.",
    },
    {
        "id": "z8_risk_form",
        "topic": "Занятие 8 · Формулировка риска",
        "q": "Какая формулировка является риском проекта, а не общим беспокойством?",
        "opts": [
            "Если нужного датчика нет в магазине и его везут три недели, то схему не собрать вовремя",
            "Команде может не хватить времени на доработку прототипа перед итоговой защитой",
            "Возможны неожиданные сбои из-за человеческого фактора внутри проектной команды",
            "При проведении лабораторных испытаний могут возникнуть сложности с оборудованием",
        ],
        "why": "Рабочая формула риска: «Если [конкретное событие], то [последствие для проекта]». К размытым тревогам («человеческий фактор») нельзя подобрать конкретную меру.",
    },
    {
        "id": "z8_response",
        "topic": "Занятие 8 · Ответ на риск",
        "q": "Для риска «если технический эксперт заболеет, то пайка встанет» команда решила: лидер паяет вместе с экспертом с первой недели. Какой это ответ на риск?",
        "opts": [
            "Снизить",
            "Избежать",
            "Передать",
            "Принять",
        ],
        "why": "Причина риска (болезнь) остаётся, но удар ослаблен — работу есть кому подхватить. Это «снизить». «Избежать» убрало бы пайку (готовый модуль), «передать» — отдать на сторону, «принять» — ничего не делать заранее.",
    },
    {
        "id": "z8_wallet",
        "topic": "Занятие 8 · Кошелёк часов",
        "q": "Аналитик может отдавать проекту 5 часов в неделю, до защиты 8 недель. Его пакеты требуют 6, 6, 12 и 10 часов работы. Что верно?",
        "opts": [
            "Кошелёк — 40 часов, пакеты требуют 34 часа: нагрузка помещается",
            "Кошелёк — 13 часов, пакеты требуют 34 часа: нагрузка не помещается",
            "Четыре пакета длятся четыре недели: значит, времени гарантированно хватит",
            "Сравнивать нужно длительность пакетов на диаграмме Ганта с 8 неделями",
        ],
        "why": "Кошелёк часов = часов/неделю × недель до защиты (5 × 8 = 40 ч). Сумма пакетов: 6 + 6 + 12 + 10 = 34 ч ≤ 40 ч.",
    },
    {
        "id": "z9_tuckman",
        "topic": "Занятие 9 · Стадии команды по Такману",
        "q": "Работа по плану началась, и в команде пошли споры: кто сколько делает и чья идея лучше. Какая это стадия развития команды по Такману?",
        "opts": [
            "Шторм",
            "Формирование",
            "Нормирование",
            "Функционирование",
        ],
        "why": "Шторм — закономерная стадия при переходе от планирования к реальной работе. Выход из него — нормирование через фиксацию правил (командный договор).",
    },
    {
        "id": "z9_journal",
        "topic": "Занятие 9 · Журнал проекта",
        "q": "Какая запись в журнале проекта в строке «Сделали» оформлена верно?",
        "opts": [
            "Схема собрана на макетной плате, фото выложено в чате, проверил лидер",
            "Активно работаем над электрической схемой прототипа вместе с экспертом",
            "Почти закончили отладку программы для контроллера, осталось чуть-чуть",
            "Все запланированные работы текущей недели идут строго по графику",
        ],
        "why": "«Сделано» означает предъявленный проверяемый результат пакета, который увидел второй участник. «Работаем» и «почти закончили» статусами не считаются.",
    },
    {
        "id": "z9_deviation",
        "topic": "Занятие 9 · Управление изменениями",
        "q": "Пакет на критическом пути опоздал на неделю, буфера (резерва времени) перед защитой больше нет. Что делает команда?",
        "opts": [
            "Меняет план: урезает содержание или перераспределяет ресурсы и правит WBS, Ганта и журнал",
            "Держит прежний план и ничего не меняет в документах, чтобы не путать команду",
            "Переносит дату итоговой защиты проекта на одну неделю вперёд, сохраняя содержание",
            "Ждёт следующую неделю в расчёте на то, что дальнейшие пакеты пойдут быстрее",
        ],
        "why": "Когда буфера нет, а дата защиты фиксирована, держать старый план нельзя: нужно менять содержание или ресурсы и синхронно обновить WBS, диаграмму Ганта и журнал.",
    },
]

# Равномерное распределение позиций верного ответа (0=а, 1=б, 2=в, 3=г)
POS_A = [1, 2, 3, 0, 2, 1, 0, 2, 3, 1, 0, 3, 2, 1]  # а:3, б:4, в:4, г:3
POS_B = [2, 0, 1, 3, 0, 3, 1, 0, 2, 3, 2, 1, 0, 3]  # а:4, б:3, в:3, г:4
ORDER_B = [6, 11, 4, 9, 0, 13, 2, 8, 1, 12, 5, 10, 3, 7]  # ни один вопрос не совпадает по номеру с А
LETTERS = ["а", "б", "в", "г"]

# ---------------------------------------------------------------------------
# Часть 2. Структурированные задания (№ 15–20 = 16 баллов)
# ---------------------------------------------------------------------------

# № 15 (4 б): Соответствие — 4 инструмента планирования
TOOLS_LEGEND = "А — Дерево проблем   ·   Б — WBS (иерархическая структура работ)   ·   В — Диаграмма Ганта   ·   Г — Кошелёк часов"
TOOLS_ROWS = [
    ("Из каких проверяемых результатов и пакетов работ состоит проект?", "Б"),
    ("Когда закончится проект с учётом зависимостей между работами?", "В"),
    ("Хватит ли участнику команды личного времени на все его пакеты?", "Г"),
    ("Что именно болит у пользователя и какие причины к этому приводят?", "А"),
]
TOOLS_ORDER = {"A": [0, 1, 2, 3], "B": [2, 0, 3, 1]}

# № 16 (4 б): Соответствие — 4 элемента команды и исполнения (Занятие 9)
TEAM_LEGEND = "А — Доводчик (Белбин)   ·   Б — Аналитик-критик (Белбин)   ·   В — Запасной по пакету   ·   Г — Командный договор"
TEAM_ROWS = [
    ("Не даёт бросить пакет на 90 % и проверяет, что результат действительно готов", "А"),
    ("Вовремя спрашивает «а это точно сработает?» и ищет слабые места решения", "Б"),
    ("Знает состояние пакета и подхватывает работу, если ответственный заболел", "В"),
    ("Фиксирует пять проверяемых правил связи, сверок и решений до начала споров", "Г"),
]
TEAM_ORDER = {"A": [1, 3, 0, 2], "B": [3, 2, 1, 0]}

# № 17 (2 б): Несколько верных ответов — что команда предъявляет на чекпоинте (4 верных из 6)
CHECKPOINT_ITEMS = [
    ("Промежуточный результат проекта, который можно показать", True),
    ("Таблица «план против факта» с отклонениями, причинами и решением", True),
    ("Журнал проекта с еженедельными записями команды", True),
    ("Подписанный всеми участниками командный договор", True),
    ("Готовый чистовой письменный отчёт и финальная презентация к защите", False),
    ("Бухгалтерская смета денежных расходов с кассовыми чеками", False),
]
CHECKPOINT_ORDER = {"A": [0, 4, 1, 2, 5, 3], "B": [5, 2, 0, 3, 4, 1]}
LETTERS_6 = ["а", "б", "в", "г", "д", "е"]

# № 18 (2 б): Порядок — блоки дерева проблем снизу вверх (из банка, Вопрос 3)
TREE_BLOCKS = [
    ("Причины", 1),
    ("Центральная проблема", 2),
    ("Следствия", 3),
]
TREE_ORDER = {"A": [2, 0, 1], "B": [1, 2, 0]}

# № 19 (2 б): Порядок — 5 шагов от паспорта к сводному плану
PLAN_STEPS = [
    ("Дерево проблем", 1),
    ("Дерево целей и границы (что не делаем)", 2),
    ("WBS (иерархическая структура работ) и пакеты", 3),
    ("Диаграмма Ганта и критический путь", 4),
    ("Реестр рисков, кошелёк часов и сборка сводного плана", 5),
]
PLAN_ORDER = {"A": [2, 0, 4, 1, 3], "B": [3, 1, 0, 4, 2]}

# № 20 (2 б): Короткий расчёт «план против факта» (разные числа и разные верные решения в А и Б)
DEVIATION_TASK = {
    "A": {
        "prompt": (
            "Пакет на критическом пути по плану должен был закончиться на неделе 4, "
            "фактически завершён на неделе 6. Резерв времени (буфер) проекта составлял 1 неделю."
        ),
        "dev_key": "+2",
        "dec_key": "меняем план",
        "explain": "Отклонение = факт − план = 6 − 4 = +2 нед. Оно больше буфера (1 нед.), поэтому план держать нельзя — «меняем план».",
    },
    "B": {
        "prompt": (
            "Пакет на критическом пути по плану должен был закончиться на неделе 3, "
            "фактически завершён на неделе 4. Резерв времени (буфер) проекта составлял 2 недели."
        ),
        "dev_key": "+1",
        "dec_key": "держим план",
        "explain": "Отклонение = факт − план = 4 − 3 = +1 нед. Оно помещается в буфер (2 нед.), поэтому тратим 1 неделю буфера — «держим план».",
    },
}


def arrange(opts: list[str], pos: int) -> list[str]:
    wrong = opts[1:]
    out: list[str] = []
    w = 0
    for i in range(4):
        if i == pos:
            out.append(opts[0])
        else:
            out.append(wrong[w])
            w += 1
    return out


def tex_esc(s: str) -> str:
    """Экранирование спецсимволов LaTeX для XeLaTeX."""
    repl = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for a, b in repl:
        s = s.replace(a, b)
    s = s.replace("→", r"$\rightarrow$")
    s = s.replace("−", r"$-$")
    s = s.replace("·", r"$\cdot$")
    s = s.replace("÷", r"$\div$")
    s = s.replace("×", r"$\times$")
    s = s.replace("≤", r"$\le$")
    s = s.replace("≥", r"$\ge$")
    return s


PREAMBLE = r"""\documentclass[9pt,a4paper]{extarticle}
\usepackage[a4paper,top=12mm,bottom=12mm,left=13mm,right=13mm]{geometry}
\usepackage{amsmath}
\usepackage{fontspec}
\usepackage{polyglossia}
\setdefaultlanguage{russian}
\setotherlanguage{english}
\setmainfont{Arial}
\setsansfont{Arial}
\usepackage{tabularx}
\usepackage{array}
\usepackage{booktabs}
\usepackage{enumitem}
\usepackage{amssymb}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{lastpage}
\usepackage{needspace}

\definecolor{guapblue}{HTML}{005AAA}
\definecolor{ink}{HTML}{1E293B}
\definecolor{muted}{HTML}{475569}
\definecolor{rulegray}{HTML}{94A3B8}
\definecolor{tint}{HTML}{F1F5F9}

\setlength{\parindent}{0pt}
\setlength{\parskip}{1pt}
\renewcommand{\arraystretch}{1.16}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\newcolumntype{C}[1]{>{\centering\arraybackslash}p{#1}}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0.4pt}
\renewcommand{\footrule}{\hbox to\headwidth{\color{rulegray}\leaders\hrule height \footrulewidth\hfill}}
\newcommand{\testfooter}[2]{%
  \fancyfoot[L]{\footnotesize\color{muted}ГУАП $\cdot$ Кафедра № 3 $\cdot$ Тест 2 «Планирование и контроль» $\cdot$ #1}%
  \fancyfoot[R]{\footnotesize\color{muted}Стр.\ \thepage\ из #2}%
}

\newcommand{\sectionbar}[1]{%
  \vspace{3.5pt}%
  \noindent\colorbox{tint}{\parbox{\dimexpr\textwidth-2\fboxsep\relax}{\textbf{\color{guapblue}#1}}}%
  \vspace{2pt}\par%
}

\newcommand{\checkbox}{\raisebox{-0.2ex}{\large$\square$}\hspace{3pt}}
"""


def build_variant_body(v_code: str) -> tuple[str, dict]:
    """Строит LaTeX-тело одного варианта (ровно 2 страницы А4) и возвращает его ключи."""
    v_ru = "А" if v_code == "A" else "Б"
    order = list(range(len(MC))) if v_code == "A" else ORDER_B
    pos = POS_A if v_code == "A" else POS_B

    mc_keys: list[str] = []
    mc_map: list[int] = []  # номер в банке MC (1-based) для каждого вопроса 1..14
    lines: list[str] = []

    lines.append(rf"\testfooter{{Вариант {v_ru}}}{{2}}")
    # Шапка листа
    lines.append(r"\begin{tabularx}{\textwidth}{@{}Xr@{}}")
    lines.append(r"  {\footnotesize\color{muted}ГУАП $\cdot$ Кафедра № 3 $\cdot$ курс проектной деятельности} & {\footnotesize\color{muted}\textbf{Вариант " + v_ru + r"}} \\")
    lines.append(r"  {\large\textbf{\color{guapblue}ТЕСТ 2. Планирование и контроль}} & {\footnotesize\color{ink}15 мин $\cdot$ макс.\ 30 б $\cdot$ зачтено от 15} \\")
    lines.append(r"\end{tabularx}")
    lines.append(r"\vspace{1pt}{\footnotesize\color{muted}Без конспектов и телефонов. Перевод в БРС: баллы $\div$ 3 (макс.\ 10).}\par")
    lines.append(r"\vspace{3pt}")
    lines.append(
        r"\noindent\begin{tabularx}{\textwidth}{@{}p{76mm}p{42mm}X@{}}"
        r"\textbf{ФИО:} \hrulefill & \textbf{Группа:} \hrulefill & \textbf{Команда:} \hrulefill"
        r"\end{tabularx}\par"
    )

    lines.append(r"\sectionbar{Часть 1. Выберите один ответ и обведите букву (№ 1–14, по 1 баллу)}")

    # Естественная раскладка на 2 страницы А4 (1 двусторонний лист) без разрыва вопросов
    wbs_expanded = False
    for idx, qi in enumerate(order, 1):
        item = MC[qi]
        correct_pos = pos[idx - 1]
        opts = arrange(item["opts"], correct_pos)
        mc_keys.append(LETTERS[correct_pos])
        mc_map.append(qi + 1)

        q_text = item["q"]
        if "WBS" in q_text:
            if not wbs_expanded:
                if "иерархической структуры работ" not in q_text:
                    q_text = q_text.replace("WBS", "WBS (иерархической структуре работ)", 1)
                wbs_expanded = True
            else:
                q_text = q_text.replace("WBS (иерархической структуры работ)", "WBS")

        lines.append(r"\needspace{4\baselineskip}")
        lines.append(rf"\vspace{{1pt}}\textbf{{{idx}.}} {tex_esc(q_text)}\par")
        lines.append(r"\begin{itemize}[leftmargin=6mm,itemsep=0pt,topsep=0.5pt,parsep=0pt,label={}]")
        for k, opt_text in enumerate(opts):
            lines.append(rf"  \item \textbf{{{LETTERS[k]})}} {tex_esc(opt_text)}")
        lines.append(r"\end{itemize}")

    # Часть 2 — на странице 2 сразу после вопроса 14
    lines.append(r"\sectionbar{Часть 2. Соответствие, несколько ответов, порядок, расчёт (№ 15–20, 16 баллов)}")

    # № 15 (4 б) — Соответствие инструментов
    t_ord = TOOLS_ORDER[v_code]
    tools_key = [TOOLS_ROWS[i][1] for i in t_ord]
    lines.append(r"\needspace{6\baselineskip}")
    lines.append(r"\vspace{1.5pt}\textbf{15.} Соотнесите инструмент планирования с вопросом. Впишите букву (\textbf{А, Б, В} или \textbf{Г}), каждая — один раз. \hfill\textbf{(4 б)}\par")
    lines.append(rf"{{\footnotesize\color{{muted}}{tex_esc(TOOLS_LEGEND)}}}\vspace{{1.5pt}}\par")
    lines.append(r"\begin{tabularx}{\textwidth}{|Y|C{15mm}|}\hline")
    lines.append(r"\textbf{Вопрос проекта} & \textbf{Буква} \\\hline")
    for i in t_ord:
        lines.append(rf"{tex_esc(TOOLS_ROWS[i][0])} & \\\hline")
    lines.append(r"\end{tabularx}\par")

    # № 16 (4 б) — Соответствие элементов команды (Белбин + зоны 1–2)
    tm_ord = TEAM_ORDER[v_code]
    team_key = [TEAM_ROWS[i][1] for i in tm_ord]
    lines.append(r"\needspace{6\baselineskip}")
    lines.append(r"\vspace{3pt}\textbf{16.} Соотнесите элемент работы команды с его задачей. Впишите букву (\textbf{А, Б, В} или \textbf{Г}), каждая — один раз. \hfill\textbf{(4 б)}\par")
    lines.append(rf"{{\footnotesize\color{{muted}}{tex_esc(TEAM_LEGEND)}}}\vspace{{1.5pt}}\par")
    lines.append(r"\begin{tabularx}{\textwidth}{|Y|C{15mm}|}\hline")
    lines.append(r"\textbf{Задача в команде} & \textbf{Буква} \\\hline")
    for i in tm_ord:
        lines.append(rf"{tex_esc(TEAM_ROWS[i][0])} & \\\hline")
    lines.append(r"\end{tabularx}\par")

    # № 17 (2 б) — Несколько ответов (чекпоинт)
    cp_ord = CHECKPOINT_ORDER[v_code]
    cp_key = [LETTERS_6[k] for k, i in enumerate(cp_ord) if CHECKPOINT_ITEMS[i][1]]
    lines.append(r"\needspace{7\baselineskip}")
    lines.append(r"\vspace{3pt}\textbf{17.} Отметьте \textbf{ВСЕ} обязательные элементы, которые команда предъявляет на чекпоинте (контрольной точке). \hfill\textbf{(2 б)}\par")
    lines.append(r"\begin{itemize}[leftmargin=5.5mm,itemsep=0pt,topsep=1pt,parsep=0pt,label={}]")
    for k, i in enumerate(cp_ord):
        lines.append(rf"  \item \checkbox \textbf{{{LETTERS_6[k]})}} {tex_esc(CHECKPOINT_ITEMS[i][0])}")
    lines.append(r"\end{itemize}")

    # № 18 (2 б) и № 19 (2 б) — рядом в двух колонках для компактности и воздуха!
    tr_ord = TREE_ORDER[v_code]
    tree_key = [TREE_BLOCKS[i][1] for i in tr_ord]
    pl_ord = PLAN_ORDER[v_code]
    plan_key = [PLAN_STEPS[i][1] for i in pl_ord]

    lines.append(r"\needspace{8\baselineskip}")
    lines.append(r"\vspace{3pt}\noindent\begin{minipage}[t]{0.39\textwidth}")
    lines.append(r"\textbf{18.} Блоки дерева снизу вверх (1–3). \hfill\mbox{\textbf{(2~б)}}\par\vspace{2pt}")
    lines.append(r"\begin{tabularx}{\linewidth}{|Y|C{10mm}|}\hline")
    lines.append(r"\textbf{Блок дерева} & \textbf{№} \\\hline")
    for i in tr_ord:
        lines.append(rf"{tex_esc(TREE_BLOCKS[i][0])} & \\\hline")
    lines.append(r"\end{tabularx}")
    lines.append(r"\end{minipage}\hfill\begin{minipage}[t]{0.58\textwidth}")
    lines.append(r"\textbf{19.} Шаги планирования от паспорта (1–5). \hfill\mbox{\textbf{(2~б)}}\par\vspace{2pt}")
    lines.append(r"\begin{tabularx}{\linewidth}{|Y|C{10mm}|}\hline")
    lines.append(r"\textbf{Шаг планирования} & \textbf{№} \\\hline")
    for i in pl_ord:
        lines.append(rf"{tex_esc(PLAN_STEPS[i][0])} & \\\hline")
    lines.append(r"\end{tabularx}")
    lines.append(r"\end{minipage}\par")

    # № 20 (2 б) — Короткий расчёт «план против факта»
    dev = DEVIATION_TASK[v_code]
    lines.append(r"\needspace{4\baselineskip}")
    lines.append(r"\vspace{4pt}\textbf{20.} " + tex_esc(dev["prompt"]) + r" \hfill\textbf{(2 б)}\par")
    lines.append(
        r"\vspace{2pt}\begin{tabularx}{\textwidth}{@{}p{95mm}X@{}}"
        r"\textbf{а)} Отклонение со знаком ($\text{факт} - \text{план}$): \underline{\hspace{14mm}}\,нед.\ (1 б) & "
        r"\textbf{б)} Обведите: \ \textbf{держим план} \ / \ \textbf{меняем план} \ (1 б)"
        r"\end{tabularx}\par"
    )

    keys = {
        "mc": mc_keys,
        "mc_bank_order": mc_map,
        "q15_tools": ", ".join(tools_key),
        "q16_team": ", ".join(team_key),
        "q17_checkpoint": ", ".join(cp_key),
        "q18_tree": ", ".join(map(str, tree_key)),
        "q19_plan": ", ".join(map(str, plan_key)),
        "q20_deviation": f"{dev['dev_key']}; {dev['dec_key']}",
        "q20_dev": dev["dev_key"],
        "q20_dec": dev["dec_key"],
    }
    return "\n".join(lines), keys


def wrap_doc(body: str) -> str:
    return PREAMBLE + "\n\\begin{document}\n\\color{ink}\n" + body + "\n\\end{document}\n"


def build_key_tex(keys_a: dict, keys_b: dict) -> str:
    lines: list[str] = []
    lines.append(r"\testfooter{ЛИСТ ПРЕПОДАВАТЕЛЯ $\cdot$ КЛЮЧ}{1}")
    lines.append(r"{\large\textbf{\color{guapblue}ТЕСТ 2 «Планирование и контроль» $\cdot$ КЛЮЧ ПРЕПОДАВАТЕЛЯ $\cdot$ НЕ РАЗДАВАТЬ}}\par")
    lines.append(r"{\footnotesize\color{muted}Максимум 30 баллов $\cdot$ зачтено от 15 $\cdot$ в БРС: результат $\div$ 3 $\cdot$ 15 минут без конспектов и телефонов}\vspace{6pt}\par")

    for name, k in [("А", keys_a), ("Б", keys_b)]:
        lines.append(rf"\sectionbar{{Вариант {name}}}")
        # Таблица 1–14
        col_spec = "|l|" + "c|" * 14
        header = r"\textbf{№} & " + " & ".join(rf"\textbf{{{i}}}" for i in range(1, 15)) + r" \\\hline"
        answers = r"\textbf{Ответ} & " + " & ".join(rf"\textbf{{{c}}}" for c in k["mc"]) + r" \\\hline"
        lines.append(r"\begin{tabularx}{\textwidth}{|l|*{14}{>{\centering\arraybackslash}X|}}\hline")
        lines.append(header)
        lines.append(answers)
        lines.append(r"\end{tabularx}\vspace{5pt}\par")

        lines.append(r"\begin{tabularx}{\textwidth}{|C{10mm}|C{28mm}|Y|}\hline")
        lines.append(r"\textbf{№} & \textbf{Ключ (сверху вниз)} & \textbf{Правило начисления баллов} \\\hline")
        lines.append(rf"15 & \textbf{{{tex_esc(k['q15_tools'])}}} & По 1 баллу за каждую верную строку (макс.\ 4 б). \\\hline")
        lines.append(rf"16 & \textbf{{{tex_esc(k['q16_team'])}}} & По 1 баллу за каждую верную строку (макс.\ 4 б). \\\hline")
        lines.append(rf"17 & \textbf{{{tex_esc(k['q17_checkpoint'])}}} & Отмечены ровно эти 4 пункта: 2 б; одна ошибка (1 лишний или 1 пропущенный): 1 б; две и больше: 0 б. \\\hline")
        lines.append(rf"18 & \textbf{{{tex_esc(k['q18_tree'])}}} & Полностью верно (1 — причины, 2 — проблема, 3 — следствия): 2 б; иначе 0 б. \\\hline")
        lines.append(rf"19 & \textbf{{{tex_esc(k['q19_plan'])}}} & Полностью верно: 2 б; одна перестановка двух соседних шагов: 1 б; иначе 0 б. \\\hline")
        lines.append(
            rf"20 & \textbf{{{tex_esc(k['q20_dev'])}}};\ \textbf{{{tex_esc(k['q20_dec'])}}} & "
            rf"а) верное число со знаком (принимать «{tex_esc(k['q20_dev'])}» / «{tex_esc(k['q20_dev'])} нед.», без знака минус): 1 б; "
            r"б) верно обведённое решение: 1 б. \\\hline"
        )
        lines.append(r"\end{tabularx}\vspace{6pt}\par")

    lines.append(r"\sectionbar{Пояснение к заданию 20 и соответствие номеров Части 1 (А $\leftrightarrow$ Б)}")
    lines.append(rf"\textbf{{Вариант А, № 20:}} {tex_esc(DEVIATION_TASK['A']['explain'])}\par")
    lines.append(rf"\textbf{{Вариант Б, № 20:}} {tex_esc(DEVIATION_TASK['B']['explain'])}\vspace{{4pt}}\par")
    lines.append(r"\textbf{Соответствие тем (номер вопроса в варианте А $\rightarrow$ номер в варианте Б):}\par\vspace{2pt}")
    inv_b = {bank_num: pos_b for pos_b, bank_num in enumerate(keys_b["mc_bank_order"], 1)}
    lines.append(r"\begin{tabularx}{\textwidth}{|C{9mm}|C{9mm}|Y|}\hline")
    lines.append(r"\textbf{А} & \textbf{Б} & \textbf{Тема вопроса} \\\hline")
    for idx_a, item in enumerate(MC, 1):
        lines.append(rf"{idx_a} & {inv_b[idx_a]} & {tex_esc(item['topic'])} \\\hline")
    lines.append(r"\end{tabularx}\par")

    return wrap_doc("\n".join(lines))


def build_vedomost_xlsx(keys_a: dict, keys_b: dict, out_path: Path) -> None:
    """Создаёт Excel-ведомость Test_2_Vedomost.xlsx (листы м631к, м531, Ключ) по стандарту Теста 1."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    font_title = Font(name="Arial", size=11, bold=True, color="005AAA")
    font_hdr = Font(name="Arial", size=9, bold=True, color="FFFFFF")
    font_cell = Font(name="Arial", size=9, color="1E293B")
    font_bold = Font(name="Arial", size=9, bold=True, color="1E293B")
    fill_hdr = PatternFill("solid", fgColor="005AAA")
    fill_sub = PatternFill("solid", fgColor="E2E8F0")
    fill_calc = PatternFill("solid", fgColor="F1F5F9")
    fill_err = PatternFill("solid", fgColor="FEE2E2")
    font_err = Font(name="Arial", size=9, bold=True, color="B91C1C")
    thin = Side(style="thin", color="94A3B8")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left = Alignment(horizontal="left", vertical="center", wrap_text=True)

    headers = [
        "ФИО", "Команда", "Вариант (А/Б)",
        "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14",
        "Баллы 1–14",
        "15 (0–4)", "16 (0–4)", "17 (0–2)", "18 (0–2)", "19 (0–2)", "20 (0–2)",
        "Итого /30", "Зачтено", "В БРС /10",
    ]
    part2_max = [4, 4, 2, 2, 2, 2]
    widths = [26, 18, 12] + [4.5] * 14 + [11, 9, 9, 9, 9, 9, 9, 10, 9, 10]

    for grp in ["м631к", "м531"]:
        ws = wb.create_sheet(title=grp)
        ws.merge_cells("A1:AA1")
        ws["A1"] = (
            f"Тест 2 «Планирование и контроль» · {grp} · "
            "ответы 1–14 вписывать буквой (а/б/в/г), как обвёл студент; задания 15–20 — баллами по ключу"
        )
        ws["A1"].font = font_title
        ws["A1"].alignment = left
        ws.row_dimensions[1].height = 22

        ws.row_dimensions[2].height = 26
        for c_idx, (h, w) in enumerate(zip(headers, widths), 1):
            cell = ws.cell(2, c_idx, h)
            cell.font = font_hdr
            cell.fill = fill_hdr
            cell.alignment = center
            cell.border = border
            ws.column_dimensions[get_column_letter(c_idx)].width = w

        # 40 строк под студентов (строки 3..42)
        for r in range(3, 43):
            ws.row_dimensions[r].height = 19
            for c in range(1, 28):
                cell = ws.cell(r, c)
                cell.font = font_cell
                cell.border = border
                cell.alignment = left if c <= 2 else center

            # Формула подсчёта баллов за вопросы 1–14 (столбцы D..Q)
            parts = []
            for q_i in range(14):
                col = get_column_letter(4 + q_i)
                key_row = 2 + q_i
                parts.append(
                    f'IF({col}{r}="",0,IF(LOWER(TRIM({col}{r}))=IF($C{r}="Б",Ключ!$C${key_row},Ключ!$B${key_row}),1,0))'
                )
            ws.cell(r, 18, f'=IF($C{r}="","",{"+".join(parts)})')
            ws.cell(r, 18).fill = fill_calc
            ws.cell(r, 18).font = font_bold

            ws.cell(r, 25, f'=IF($C{r}="","",R{r}+SUM(S{r}:X{r}))')
            ws.cell(r, 25).fill = fill_calc
            ws.cell(r, 25).font = font_bold

            ws.cell(r, 26, f'=IF($C{r}="","",IF(Y{r}>=15,"да","нет"))')
            ws.cell(r, 26).fill = fill_calc
            ws.cell(r, 26).font = font_bold

            ws.cell(r, 27, f'=IF($C{r}="","",ROUND(Y{r}/3,1))')
            ws.cell(r, 27).fill = fill_calc
            ws.cell(r, 27).font = font_bold
            ws.cell(r, 27).number_format = "0.0"

        # Итоговая статистика по вопросам (строки 44–45)
        ws.merge_cells("A44:AA44")
        ws["A44"] = "Доля верных ответов по вопросу / средний балл по Части 2 (для 5-минутного разбора на следующей паре)"
        ws["A44"].font = font_bold
        ws["A44"].fill = fill_sub
        ws.row_dimensions[44].height = 20

        ws.cell(45, 1, "Результат группы").font = font_bold
        ws.cell(45, 1).alignment = left
        ws.row_dimensions[45].height = 20
        for c in range(1, 28):
            ws.cell(45, c).border = border
            if c > 1:
                ws.cell(45, c).alignment = center
                ws.cell(45, c).font = font_bold

        for q_i in range(14):
            col = get_column_letter(4 + q_i)
            key_row = 2 + q_i
            cell = ws.cell(
                45,
                4 + q_i,
                f'=IFERROR((SUMPRODUCT(($C$3:$C$42="А")*(LOWER(TRIM({col}3:{col}42))=Ключ!$B${key_row}))'
                f'+SUMPRODUCT(($C$3:$C$42="Б")*(LOWER(TRIM({col}3:{col}42))=Ключ!$C${key_row})))/COUNTA($C$3:$C$42),"")',
            )
            cell.number_format = "0%"

        ws.cell(45, 18, '=IFERROR(AVERAGE(R3:R42),"")').number_format = "0.0"
        for idx_p2, mx in enumerate(part2_max):
            col = get_column_letter(19 + idx_p2)
            cell = ws.cell(45, 19 + idx_p2, f'=IFERROR(AVERAGE({col}3:{col}42)/{mx},"")')
            cell.number_format = "0%"

        ws.cell(45, 25, '=IFERROR(AVERAGE(Y3:Y42),"")').number_format = "0.0"
        ws.cell(45, 26, '=IFERROR(COUNTIF(Z3:Z42,"да")/COUNTA($C$3:$C$42),"")').number_format = "0%"
        ws.cell(45, 27, '=IFERROR(AVERAGE(AA3:AA42),"")').number_format = "0.0"

        # Условное форматирование: неверные ответы 1–14 и «нет» в зачёте
        for q_i in range(14):
            col = get_column_letter(4 + q_i)
            key_row = 2 + q_i
            ws.conditional_formatting.add(
                f"{col}3:{col}42",
                FormulaRule(
                    formula=[f'AND({col}3<>"",$C3<>"",LOWER(TRIM({col}3))<>IF($C3="Б",Ключ!$C${key_row},Ключ!$B${key_row}))'],
                    fill=fill_err,
                    font=font_err,
                ),
            )
        ws.conditional_formatting.add(
            "Z3:Z42",
            CellIsRule(operator="equal", formula=['"нет"'], fill=fill_err, font=font_err),
        )

        # Проверка данных (выпадающие списки и целые диапазоны баллов)
        dv_var = DataValidation(type="list", formula1='"А,Б"', allow_blank=True)
        ws.add_data_validation(dv_var)
        dv_var.add("C3:C42")

        dv_let = DataValidation(type="list", formula1='"а,б,в,г"', allow_blank=True)
        ws.add_data_validation(dv_let)
        dv_let.add("D3:Q42")

        for idx_p2, mx in enumerate(part2_max):
            col = get_column_letter(19 + idx_p2)
            dv_num = DataValidation(type="whole", operator="between", formula1="0", formula2=str(mx), allow_blank=True)
            ws.add_data_validation(dv_num)
            dv_num.add(f"{col}3:{col}42")

        ws.freeze_panes = "D3"
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    # Лист Ключ
    ws_k = wb.create_sheet(title="Ключ")
    for c_idx, (h, w) in enumerate(zip(["Вопрос", "Вариант А", "Вариант Б"], [26, 22, 22]), 1):
        cell = ws_k.cell(1, c_idx, h)
        cell.font = font_hdr
        cell.fill = fill_hdr
        cell.alignment = center
        cell.border = border
        ws_k.column_dimensions[get_column_letter(c_idx)].width = w

    for q_i in range(14):
        r = 2 + q_i
        for c_idx, val in enumerate([q_i + 1, keys_a["mc"][q_i], keys_b["mc"][q_i]], 1):
            cell = ws_k.cell(r, c_idx, val)
            cell.font = font_cell
            cell.alignment = center
            cell.border = border

    part2_rows = [
        ("15 инструменты (0–4)", keys_a["q15_tools"], keys_b["q15_tools"]),
        ("16 команда/Белбин (0–4)", keys_a["q16_team"], keys_b["q16_team"]),
        ("17 чекпоинт (0–2)", keys_a["q17_checkpoint"], keys_b["q17_checkpoint"]),
        ("18 дерево проблем (0–2)", keys_a["q18_tree"], keys_b["q18_tree"]),
        ("19 порядок плана (0–2)", keys_a["q19_plan"], keys_b["q19_plan"]),
        ("20 план/факт (0–2)", keys_a["q20_deviation"], keys_b["q20_deviation"]),
    ]
    for offset, row_vals in enumerate(part2_rows):
        r = 17 + offset
        for c_idx, val in enumerate(row_vals, 1):
            cell = ws_k.cell(r, c_idx, val)
            cell.font = font_bold if c_idx == 1 else font_cell
            cell.alignment = left if c_idx == 1 else center
            cell.border = border

    wb.save(out_path)


def build_razbor_md(keys_a: dict, keys_b: dict) -> str:
    inv_b = {bank_num: pos_b for pos_b, bank_num in enumerate(keys_b["mc_bank_order"], 1)}
    out = [
        "# Тест 2 «Планирование и контроль» — разбор заданий",
        "",
        "Для 5-минутного разбора на следующей паре по трём вопросам с худшей долей верных ответов в ведомости `Test_2_Vedomost.xlsx`.",
        "",
        "## Часть 1 (вопросы 1–14, по 1 баллу)",
        "",
    ]
    for idx_a, item in enumerate(MC, 1):
        idx_b = inv_b[idx_a]
        out.append(f"### А:{idx_a} / Б:{idx_b} · {item['topic']}")
        out.append(f"**Вопрос:** {item['q']}")
        out.append(f"**Верный ответ:** {item['opts'][0]} *(А: {keys_a['mc'][idx_a - 1]}, Б: {keys_b['mc'][idx_b - 1]})*.")
        out.append(f"**Смысл и ловушка:** {item['why']}")
        out.append("")

    out.extend([
        "## Часть 2 (задания 15–20, 16 баллов)",
        "",
        f"### 15. Инструменты планирования (4 б) · Ключ А: `{keys_a['q15_tools']}` · Б: `{keys_b['q15_tools']}`",
        "Дерево проблем отвечает «что болит и почему», WBS (иерархическая структура работ) — «из каких результатов и пакетов состоит проект», диаграмма Ганта — «когда закончится с учётом зависимостей», кошелёк часов — «хватит ли личного времени участника».",
        "",
        f"### 16. Роли и элементы исполнения (4 б) · Ключ А: `{keys_a['q16_team']}` · Б: `{keys_b['q16_team']}`",
        "Доводчик по Белбину не даёт бросить пакет на 90 %; аналитик-критик вовремя ищет слабые места; запасной по пакету подхватывает работу, если ответственный заболел; командный договор фиксирует пять правил до споров.",
        "",
        f"### 17. Что предъявляют на чекпоинте (контрольной точке) (2 б) · Ключ А: `{keys_a['q17_checkpoint']}` · Б: `{keys_b['q17_checkpoint']}`",
        "На чекпоинте предъявляют промежуточный результат, таблицу «план против факта», журнал проекта и командный договор. Готовый отчёт с финальной презентацией — веха защиты; денежная смета с чеками не требуется (в курсе смета натуральная).",
        "",
        f"### 18. Блоки дерева проблем снизу вверх (2 б) · Ключ А: `{keys_a['q18_tree']}` · Б: `{keys_b['q18_tree']}`",
        "1 — Причины → 2 — Центральная проблема → 3 — Следствия. Каждый шаг вверх читается как «приводит к».",
        "",
        f"### 19. Шаги от паспорта к сводному плану (2 б) · Ключ А: `{keys_a['q19_plan']}` · Б: `{keys_b['q19_plan']}`",
        "1 — Дерево проблем → 2 — Дерево целей и границы → 3 — WBS и пакеты → 4 — Диаграмма Ганта и критический путь → 5 — Реестр рисков, кошелёк часов и сборка сводного плана.",
        "",
        f"### 20. Расчёт «план против факта» (2 б)",
        f"- **Вариант А (`{keys_a['q20_deviation']}`):** {DEVIATION_TASK['A']['explain']}",
        f"- **Вариант Б (`{keys_b['q20_deviation']}`):** {DEVIATION_TASK['B']['explain']}",
        "",
    ])
    return "\n".join(out)


def main() -> None:
    TESTY_DIR.mkdir(parents=True, exist_ok=True)
    body_a, keys_a = build_variant_body("A")
    body_b, keys_b = build_variant_body("B")

    (TESTY_DIR / "Test_2_Planirovanie_Variant_A.tex").write_text(wrap_doc(body_a), encoding="utf-8")
    (TESTY_DIR / "Test_2_Planirovanie_Variant_B.tex").write_text(wrap_doc(body_b), encoding="utf-8")
    (TESTY_DIR / "Test_2_Planirovanie_Klyuch.tex").write_text(build_key_tex(keys_a, keys_b), encoding="utf-8")

    # Сводный печатный PDF: Вариант А (стр. 1–2) + Вариант Б (стр. 3–4) со сбросом номера страницы на варианте Б
    pechat_body = (
        body_a
        + "\n\\clearpage\\setcounter{page}{1}\n"
        + body_b
    )
    (TESTY_DIR / "Test_2_Planirovanie_Pechat.tex").write_text(wrap_doc(pechat_body), encoding="utf-8")

    key_json = {
        "A": keys_a["mc"],
        "B": keys_b["mc"],
        "part2": {
            "q15_tools": {"A": keys_a["q15_tools"], "B": keys_b["q15_tools"]},
            "q16_team": {"A": keys_a["q16_team"], "B": keys_b["q16_team"]},
            "q17_checkpoint": {"A": keys_a["q17_checkpoint"], "B": keys_b["q17_checkpoint"]},
            "q18_tree": {"A": keys_a["q18_tree"], "B": keys_b["q18_tree"]},
            "q19_plan": {"A": keys_a["q19_plan"], "B": keys_b["q19_plan"]},
            "q20_deviation": {"A": keys_a["q20_deviation"], "B": keys_b["q20_deviation"]},
        },
        "order_B_from_A": keys_b["mc_bank_order"],
    }
    (TESTY_DIR / "Test_2_key.json").write_text(json.dumps(key_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    build_vedomost_xlsx(keys_a, keys_b, TESTY_DIR / "Test_2_Vedomost.xlsx")
    (TESTY_DIR / "Test_2_Razbor.md").write_text(build_razbor_md(keys_a, keys_b), encoding="utf-8")

    print("Generated all Test 2 sources, key JSON, Vedomost XLSX, and Razbor MD successfully.")
    print("Key A (1-14):", "".join(keys_a["mc"]))
    print("Key B (1-14):", "".join(keys_b["mc"]))


if __name__ == "__main__":
    main()
