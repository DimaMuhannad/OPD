#!/usr/bin/env python3
"""
Сборка единого методического указания для самостоятельного чтения и подготовки
(ГУАП, Институт ФПТИ, Кафедра физики № 3, направление 03.03.01):
  - Исходник: zanyatiya/Metodicheskie_ukazaniya_Samostoyatelnaya_podgotovka.md
  - LaTeX:    zanyatiya/Metodicheskie_ukazaniya_Samostoyatelnaya_podgotovka.tex
  - PDF:      zanyatiya/Metodicheskie_ukazaniya_Samostoyatelnaya_podgotovka.pdf

Включает 8 векторных схем-инфографик (номер рисунка задан подписью в FIGURES, ключ figN — только идентификатор):
  - Рис. 1, 2, 7 — чистый TikZ (tools/latex/metodichka_tikz_figs.tex)
  - Рис. 3, 4, 5, 6, 8 — векторные PDF из matplotlib (zanyatiya/img/mu_fig*.pdf)
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZANYATIYA = ROOT / "zanyatiya"
MD_PATH = ZANYATIYA / "Metodicheskie_ukazaniya_Samostoyatelnaya_podgotovka.md"
TEX_PATH = ZANYATIYA / "Metodicheskie_ukazaniya_Samostoyatelnaya_podgotovka.tex"

FIGURES = {
    "fig1": (
        "tikz",
        r"\figLifecycleHybrid",
        "Рис. 1. Формула успешности проекта и выбор подхода: каскад (Waterfall), гибкий подход (Agile/Scrum) и комбинированный подход (гибрид) для инженерных проектов",
    ),
    "fig2": (
        "tikz",
        r"\figReqQuality",
        "Рис. 2. Три уровня требований к продукту и контур проверки качества (верификация против валидации) на примере «умного горшка»",
    ),
    "fig3": (
        "pdf",
        "img/mu_fig3_pitch_closing.pdf",
        "Рис. 3. Семь минут защиты: восемь слайдов, время на каждый и критерии оценочного бланка, которые они закрывают; затем пять минут вопросов",
    ),
    "fig4": (
        "pdf",
        "img/mu_fig4_grants_budget.pdf",
        "Рис. 6. Карта грантовых программ для студентов и условный пример структуры денежной сметы (доли статей)",
    ),
    "fig5": (
        "tikz",
        r"\figOrgScale",
        "Рис. 7. Иерархия масштаба управления (проект — программа — портфель) и три типа организационных структур",
    ),
    "fig6": (
        "pdf",
        "img/mu_fig6_pert_evm.pdf",
        "Рис. 8. Количественные инструменты на данных «умного горшка»: оценка сроков PERT (пакет 1.1) и освоенный объём EVM (конец недели 3)",
    ),
    "fig7": (
        "pdf",
        "img/mu_fig_pitch_wireframes.pdf",
        "Рис. 4. Каркасы восьми слайдов защиты: где главный элемент, где вывод и где вспомогательное; содержание даёт проект команды",
    ),
    "fig8": (
        "pdf",
        "img/mu_fig_slide_patterns.pdf",
        "Рис. 5. Десять приёмов организации информации на слайде на данных «умного горшка»",
    ),
}

PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[a4paper,top=15mm,bottom=15mm,left=13mm,right=13mm,footskip=7mm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{fontspec}
\usepackage{polyglossia}
\setdefaultlanguage{russian}
\setotherlanguage{english}
% Arial и Consolas, где они установлены; иначе метрически совместимые замены (Linux без шрифтов Microsoft)
\IfFontExistsTF{Arial}{\setmainfont{Arial}\setsansfont{Arial}}{\setmainfont{Liberation Sans}\setsansfont{Liberation Sans}}
\IfFontExistsTF{Consolas}{\setmonofont{Consolas}[Scale=0.88]}{\setmonofont{DejaVu Sans Mono}[Scale=0.82]}
% В Liberation Sans нет знака рубля — берём его из DejaVu Sans (только при замене Arial)
\usepackage{newunicodechar}
\IfFontExistsTF{Arial}{}{\IfFontExistsTF{DejaVu Sans}{\newfontfamily\rublefont{DejaVu Sans}[Scale=0.92]\newunicodechar{₽}{{\rublefont ₽}}}{}}

\usepackage{xcolor}
\definecolor{guapblue}{HTML}{005AAA}
\definecolor{guapink}{HTML}{002C5F}
\definecolor{guapred}{HTML}{E70F47}
\definecolor{guapgreen}{HTML}{009A49}
\definecolor{guaporange}{HTML}{FF6418}
\definecolor{guapdark}{HTML}{242834}
\definecolor{muted}{HTML}{475569}
\definecolor{rulegray}{HTML}{94A3B8}
\definecolor{tintblue}{HTML}{F0F6FC}
\definecolor{tintgreen}{HTML}{EFFAF3}
\definecolor{tintgray}{HTML}{F4F6F8}

\usepackage{graphicx}
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta,shapes.geometric,fit,calc,patterns,decorations.pathreplacing}
\usepackage[most]{tcolorbox}
\usepackage{tabularx}
\usepackage{longtable}
\usepackage{array}
\usepackage{booktabs}
\usepackage{colortbl}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{needspace}
\usepackage{xurl}
\usepackage[hidelinks,unicode]{hyperref}
\usepackage{titlesec}
\usepackage{tocloft}

\linespread{1.05}
\setlength{\parindent}{0pt}
\setlength{\parskip}{3pt}
\setlength{\emergencystretch}{1.8em}
\renewcommand{\arraystretch}{1.20}
\newcolumntype{Y}{>{\raggedright\arraybackslash\hspace{0pt}}X}
\newcolumntype{P}[1]{>{\raggedright\arraybackslash\hspace{0pt}}p{#1}}
\newcolumntype{C}[1]{>{\centering\arraybackslash\hspace{0pt}}p{#1}}

% Оформление заголовков (без лишней автоматической нумерации — номера в тексте)
\setcounter{secnumdepth}{0}
\setcounter{tocdepth}{2}
\renewcommand{\contentsname}{Содержание}
\tocloftpagestyle{fancy}
\setlength{\cftbeforesecskip}{1.2pt}
\setlength{\cftbeforesubsecskip}{0pt}
\renewcommand{\cftsecfont}{\small\bfseries\color{guapink}}
\renewcommand{\cftsubsecfont}{\footnotesize\color{guapdark}}
\renewcommand{\cftsecpagefont}{\small\bfseries\color{guapblue}}
\renewcommand{\cftsubsecpagefont}{\footnotesize\color{muted}}

\titleformat{\section}
  {\needspace{8\baselineskip}\vspace{4pt}\large\bfseries\color{guapblue}}
  {}{0pt}{}
  [\vspace{1.5pt}{\color{guapblue}\titlerule[1.1pt]}]
\titlespacing*{\section}{0pt}{10pt}{5pt}

\titleformat{\subsection}
  {\needspace{6\baselineskip}\normalsize\bfseries\color{guapink}}
  {}{0pt}{}
\titlespacing*{\subsection}{0pt}{7pt}{3pt}

% Без колонтитулов: только номер страницы внизу по центру
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}
\fancyfoot[C]{\footnotesize\color{muted}\thepage}

% Врезки tcolorbox
\newtcolorbox{annotbox}{
  colback=tintgray, colframe=rulegray, boxrule=0.6pt, arc=1.5mm,
  left=3.5mm, right=3.5mm, top=2.5mm, bottom=2.5mm, breakable
}
\newtcolorbox{fptibox}{
  colback=tintblue, colframe=guapblue, borderline west={2.2pt}{0pt}{guapblue},
  boxrule=0.45pt, arc=1.2mm, left=3.5mm, right=3.5mm, top=2.5mm, bottom=2.5mm,
  breakable, before skip=5pt, after skip=5pt
}
\newtcolorbox{formulabox}{
  colback=tintgreen, colframe=guapgreen, borderline west={2.2pt}{0pt}{guapgreen},
  boxrule=0.45pt, arc=1.2mm, left=3.5mm, right=3.5mm, top=2.2mm, bottom=2.2mm,
  breakable, before skip=4pt, after skip=4pt
}

\newcommand{\checkbox}{\raisebox{-0.15ex}{\normalsize$\square$}\hspace{3pt}}

% Подключаем векторные TikZ-схемы (Рис. 1, 2, 5)
\input{../tools/latex/metodichka_tikz_figs.tex}
"""


def escape_plain(s: str) -> str:
    """Экранирует спецсимволы LaTeX в обычном тексте (вне $...$)."""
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
    s = s.replace("←", r"$\leftarrow$")
    s = s.replace("↔", r"$\leftrightarrow$")
    s = s.replace("⇒", r"$\Rightarrow$")
    s = s.replace("≤", r"$\le$")
    s = s.replace("≥", r"$\ge$")
    s = s.replace("±", r"$\pm$")
    s = s.replace("×", r"$\times$")
    s = s.replace("÷", r"$\div$")
    s = s.replace("·", r"$\cdot$")
    s = s.replace("−", r"$-$")
    s = s.replace("≠", r"$\ne$")
    s = s.replace("≈", r"$\approx$")
    s = s.replace("σ", r"$\sigma$")
    return s


def md_inline(text: str) -> str:
    """Преобразует inline Markdown (математика $...$, `code`, **bold**, *italic*) в LaTeX."""
    # 1. Вырезаем inline math $...$ и inline code `...`, чтобы не трогать их экранированием
    tokens: list[str] = []

    def stash(val: str) -> str:
        idx = len(tokens)
        tokens.append(val)
        return f"\x00TOK{idx}\x00"

    # Display math: $$...$$
    def dmath_sub(m: re.Match) -> str:
        inner = m.group(1).strip()
        return stash(rf"\[{inner}\]")

    text = re.sub(r"\$\$(.+?)\$\$", dmath_sub, text)

    # Inline math: $...$ (не пробел сразу после первого $)
    def math_sub(m: re.Match) -> str:
        inner = m.group(1)
        return stash(f"${inner}$")

    text = re.sub(r"\$([^\s$][^$]*?)\$", math_sub, text)

    # Inline code: `...`
    def code_sub(m: re.Match) -> str:
        inner = escape_plain(m.group(1))
        return stash(rf"\texttt{{{inner}}}")

    text = re.sub(r"`([^`]+)`", code_sub, text)

    # Bare URLs https://... -> \url{...} (безопасные переносы через xurl)
    def url_sub(m: re.Match) -> str:
        u = m.group(0)
        return stash(rf"\url{{{u}}}")

    text = re.sub(r"https?://[^\s)\],;]+", url_sub, text)

    # Экранируем оставшийся текст
    text = escape_plain(text)

    # Bold **...**
    text = re.sub(r"\*\*([^*]+?)\*\*", r"\\textbf{\1}", text)
    # Italic *...*
    text = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"\\textit{\1}", text)

    # Возвращаем сохранённые токены
    for idx, val in enumerate(tokens):
        text = text.replace(f"\x00TOK{idx}\x00", val)
    return text


def choose_col_specs(rows: list[list[str]], long: bool = False) -> tuple[str, list[float]]:
    """Подбирает сбалансированные ширины столбцов на основе реальной длины текста в таблице."""
    ncols = len(rows[0])
    # Средняя + максимальная длина без markdown-разметки
    weights: list[float] = []
    for c in range(ncols):
        lens = [len(re.sub(r"[*`$]", "", r[c])) for r in rows if c < len(r)]
        hdr_len = lens[0] if lens else 4
        body_lens = lens[1:] if len(lens) > 1 else lens
        p80 = sorted(body_lens)[int(0.8 * (len(body_lens) - 1))] if body_lens else 6
        w = max(hdr_len * 0.9, p80, 4.0)
        # Если столбец очень короткий (№, R, A, C, I, год/цифра), держим его компактным
        if max(lens) <= 5:
            w = max(max(lens) * 1.4, 3.0)
        weights.append(w)

    total_w = sum(weights)
    fracs = [w / total_w for w in weights]
    # Минимальная доля столбца, чтобы не схлопывался (кроме сверхкоротких №)
    for c in range(ncols):
        max_len = max(len(re.sub(r"[*`$]", "", r[c])) for r in rows if c < len(r))
        min_f = 0.055 if max_len <= 4 else (0.11 if max_len <= 12 else 0.14)
        if fracs[c] < min_f:
            fracs[c] = min_f
    s_f = sum(fracs)
    fracs = [f / s_f for f in fracs]

    if not long:
        # Для tabularx используем пропорциональные hsize или явные мм + один X
        # Самый надёжный способ без Overfull \hbox: явные p{Wmm} суммой в 184 мм с учётом tabcolsep!
        usable_mm = 184.0 - ncols * 4.2 - (ncols + 1) * 0.2
        mm_widths = [usable_mm * f for f in fracs]
        specs = "|" + "|".join(
            f"C{{{w:.1f}mm}}" if max(len(re.sub(r'[*`$]', '', r[c])) for r in rows) <= 5 else f"P{{{w:.1f}mm}}"
            for c, w in enumerate(mm_widths)
        ) + "|"
        return specs, mm_widths
    else:
        usable_mm = 184.0 - ncols * 4.2 - (ncols + 1) * 0.2
        mm_widths = [usable_mm * f for f in fracs]
        specs = "|" + "|".join(f"P{{{w:.1f}mm}}" for w in mm_widths) + "|"
        return specs, mm_widths


def is_lead_in(tex: str) -> bool:
    """Вводная строка к таблице или списку: кончается двоеточием или это короткая жирная строка."""
    return tex.endswith(":\\par") or (
        tex.startswith("\\textbf{") and tex.endswith("\\par") and len(tex) < 150
    )


def keep_lead_in_with_list(body: list[str]) -> str:
    """Вводная строка не остаётся внизу страницы без первого пункта списка.

    Возвращает доп. опцию enumitem: запрет разрыва перед первым пунктом."""
    if body and is_lead_in(body[-1]):
        body.append(r"\nopagebreak")
        return ",beginpenalty=10000"
    return ""


def keep_with_table(body: list[str], table_tex: str) -> None:
    """Таблица (неразрывный блок) не отрывается от вводной строки; от заголовка её не отрывает titlesec."""
    if body and is_lead_in(body[-1]):
        body.append(r"\nopagebreak")
    body.append(table_tex)


def render_table(table_lines: list[str]) -> str:
    rows: list[list[str]] = []
    for line in table_lines:
        s = line.strip().strip("|")
        cells = [c.strip() for c in s.split("|")]
        if all(re.fullmatch(r"[:\- ]+", c) for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return ""

    ncols = len(rows[0])
    # Выравниваем число столбцов
    rows = [r + [""] * (ncols - len(r)) for r in rows]
    is_long = len(rows) > 10
    specs, _ = choose_col_specs(rows, long=is_long)

    hdr_cells = " & ".join(rf"\textbf{{\color{{guapink}}{md_inline(c)}}}" for c in rows[0])
    out: list[str] = []
    if is_long:
        out.append(r"{\small\setlength{\tabcolsep}{2.1mm}")
        out.append(rf"\begin{{longtable}}{{{specs}}}")
        out.append(r"\hline")
        out.append(rf"\rowcolor{{tintblue}} {hdr_cells} \\\hline")
        out.append(r"\endfirsthead")
        out.append(r"\hline")
        out.append(rf"\rowcolor{{tintblue}} {hdr_cells} \\\hline")
        out.append(r"\endhead")
        out.append(r"\hline\endfoot")
        for r in rows[1:]:
            row_tex = " & ".join(md_inline(c) for c in r)
            out.append(rf"{row_tex} \\\hline")
        out.append(r"\end{longtable}}")
    else:
        # Короткая таблица — неразрывный блок; от заголовка её не отрывает titlesec, от вводной строки — \nopagebreak
        out.append(r"\vspace{2pt}{\small\setlength{\tabcolsep}{2.1mm}\noindent")
        out.append(rf"\begin{{tabular}}{{{specs}}}\hline")
        out.append(rf"\rowcolor{{tintblue}} {hdr_cells} \\\hline")
        for r in rows[1:]:
            row_tex = " & ".join(md_inline(c) for c in r)
            out.append(rf"{row_tex} \\\hline")
        out.append(r"\end{tabular}}\vspace{3pt}\par")
    return "\n".join(out)


def render_figure(fig_id: str) -> str:
    kind, target, caption = FIGURES[fig_id]
    cap_parts = caption.split(". ", 1)
    cap_tex = rf"\textbf{{{escape_plain(cap_parts[0])}.}} {md_inline(cap_parts[1])}"
    inner = target if kind == "tikz" else rf"\includegraphics{{{target}}}"
    return "\n".join([
        r"\vspace{4pt}",
        r"\noindent\begin{minipage}{\textwidth}",
        r"\centering",
        inner,
        r"\par\vspace{2.5pt}",
        rf"{{\footnotesize\color{{guapdark}}{cap_tex}}}",
        r"\end{minipage}",
        r"\vspace{5pt}\par",
    ])


def convert_markdown_to_tex(md_text: str) -> str:
    lines = md_text.splitlines()
    body: list[str] = []
    i = 0
    n = len(lines)

    # Разбираем шапку (первые строки до ## Введение)
    header_meta = ""
    header_sub = ""
    doc_title = ""
    annot_text = ""

    while i < n and not lines[i].startswith("## "):
        ln = lines[i].strip()
        if not ln:
            i += 1
            continue
        if ln.startswith("ГУАП"):
            header_meta = ln
        elif ln.startswith("*") and ln.endswith("*") and not ln.startswith("**"):
            header_sub = ln.strip("*")
        elif ln.startswith("# "):
            doc_title = ln[2:].strip()
        elif ln.startswith("**Аннотация.**"):
            annot_text = ln[len("**Аннотация.**"):].strip()
        i += 1

    # Титульная шапка документа (стр. 1)
    body.append(r"\noindent{\footnotesize\color{muted}\textbf{" + md_inline(header_meta) + r"}}\par")
    body.append(r"\vspace{1pt}{\small\itshape\color{guapblue}" + md_inline(header_sub) + r"}\par")
    body.append(r"\vspace{4pt}{\Large\bfseries\color{guapink}" + md_inline(doc_title) + r"}\par")
    body.append(r"\vspace{3pt}{\color{guapblue}\hrule height 1.5pt}\vspace{5pt}")
    if annot_text:
        body.append(r"\begin{annotbox}{\small\textbf{\color{guapink}Аннотация.} " + md_inline(annot_text) + r"}\end{annotbox}\vspace{2pt}")

    # Основной проход по блокам Markdown
    while i < n:
        ln = lines[i]
        s = ln.strip()

        if not s or re.fullmatch(r"-{3,}", s):
            i += 1
            continue

        # Выключная формула отдельной строкой $$...$$
        m_dm = re.fullmatch(r"\$\$(.+?)\$\$", s)
        if m_dm:
            body.append(r"\[" + m_dm.group(1).strip() + r"\]")
            i += 1
            continue

        # Маркер рисунка [[FIGURE:figN]]
        m_fig = re.fullmatch(r"\[\[FIGURE:(fig\d+)\]\]", s)
        if m_fig:
            body.append(render_figure(m_fig.group(1)))
            i += 1
            continue

        # Раздел ##
        if s.startswith("## "):
            title = s[3:].strip()
            # Начинаем крупные главы 1–5 с комфортным отступом (без принудительных пустых страниц)
            body.append(rf"\section{{{md_inline(title)}}}")
            i += 1
            continue

        # Подраздел ###
        if s.startswith("### "):
            title = s[4:].strip()
            body.append(rf"\subsection{{{md_inline(title)}}}")
            i += 1
            continue

        # Блок цитаты / врезки (> ...)
        if s.startswith(">"):
            q_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip()[1:].strip())
                i += 1
            q_joined = "\n\n".join(p for p in "\n".join(q_lines).split("\n\n") if p.strip())
            env = "fptibox" if ("Физика и наноиндустрия" in q_joined or "2 курс" in q_joined) else "formulabox"
            body.append(rf"\begin{{{env}}}{{\small " + md_inline(q_joined).replace("\n\n", r"\par\vspace{3pt}") + rf"}}\end{{{env}}}")
            continue

        # Таблица (| ... |)
        if s.startswith("|") and "|" in s[1:]:
            t_lines: list[str] = []
            while i < n and lines[i].strip().startswith("|"):
                t_lines.append(lines[i])
                i += 1
            keep_with_table(body, render_table(t_lines))
            continue

        # Чек-лист (- [ ] ...)
        if s.startswith("- [ ] "):
            items: list[str] = []
            while i < n and lines[i].strip().startswith("- [ ] "):
                items.append(lines[i].strip()[6:].strip())
                i += 1
            opt = keep_lead_in_with_list(body)
            body.append(r"\begin{itemize}[leftmargin=5mm,itemsep=1.5pt,topsep=2pt,parsep=0pt,label={}" + opt + "]")
            for it in items:
                body.append(rf"  \item \checkbox {md_inline(it)}")
            body.append(r"\end{itemize}")
            continue

        # Маркированный список (- ...)
        if s.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- ") and not lines[i].strip().startswith("- [ ] "):
                items.append(lines[i].strip()[2:].strip())
                i += 1
            opt = keep_lead_in_with_list(body)
            body.append(r"\begin{itemize}[leftmargin=5.5mm,itemsep=1.5pt,topsep=2pt,parsep=0pt" + opt + "]")
            for it in items:
                body.append(rf"  \item {md_inline(it)}")
            body.append(r"\end{itemize}")
            continue

        # Нумерованный список (1. ...)
        if re.match(r"^\d+\.\s+", s):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            opt = keep_lead_in_with_list(body)
            body.append(r"\begin{enumerate}[leftmargin=6.5mm,itemsep=1.5pt,topsep=2pt,parsep=0pt" + opt + "]")
            for it in items:
                body.append(rf"  \item {md_inline(it)}")
            body.append(r"\end{enumerate}")
            continue

        # Обычный абзац (может занимать несколько смежных строк)
        p_lines = [s]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "|", "- ", "[[FIGURE:"))
            and not re.match(r"^\d+\.\s+", lines[i].strip())
        ):
            p_lines.append(lines[i].strip())
            i += 1
        para = " ".join(p_lines)
        body.append(md_inline(para) + r"\par")

    # Содержание целиком на отдельной последней странице (по памятке РИЦ ГУАП)
    body.append(r"\clearpage")
    body.append(r"\tableofcontents")

    return PREAMBLE + "\n\\begin{document}\n\\color{guapdark}\n" + "\n".join(body) + "\n\\end{document}\n"


def main() -> None:
    md_text = MD_PATH.read_text(encoding="utf-8")
    tex = convert_markdown_to_tex(md_text)
    TEX_PATH.write_text(tex, encoding="utf-8")
    print(f"Written {TEX_PATH} ({len(tex)} chars)")


if __name__ == "__main__":
    main()
