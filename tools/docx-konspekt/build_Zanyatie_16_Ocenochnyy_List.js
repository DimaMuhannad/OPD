// Оценочный бланк итоговой защиты проекта — для членов жюри и как раздаточный материал студентам.
// Двусторонний А4, книжная ориентация, чёрно-белая печать. Тексты критериев берутся из единого источника
// zanyatiya/Zanyatie_16_Rubrika_Zashchity.md (таблица «Критерии» и списки «Как проходит защита», «Как ставить баллы»),
// чтобы бланк, методические указания и образец презентации не расходились.
// Лицо: шапка, порядок защиты, критерии 1–4. Оборот: критерии 5–7, итог, вопросы, отзыв, подпись.
// Запуск:
//   NODE_PATH=/opt/node-tools/node_modules node tools/docx-konspekt/build_Zanyatie_16_Ocenochnyy_List.js
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle,
  AlignmentType, HeightRule, PageOrientation, PageBreak, TableLayoutType, VerticalAlign, ShadingType,
} = require("docx");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..");
const RUBRIC = path.join(ROOT, "zanyatiya", "Zanyatie_16_Rubrika_Zashchity.md");

// ── Разбор рубрики ──
const md = fs.readFileSync(RUBRIC, "utf8");
const section = (title) => {
  const m = md.split(/\n## /).find((s) => s.startsWith(title));
  if (!m) throw new Error(`В рубрике нет раздела «${title}»`);
  return m;
};
const bullets = (title) => section(title).split("\n").filter((l) => l.startsWith("- ")).map((l) => l.slice(2).trim());
const criteria = section("Критерии").split("\n")
  .filter((l) => /^\|\s*\d+\s*\|/.test(l))
  .map((l) => {
    const c = l.split("|").slice(1, -1).map((s) => s.trim());
    const mid = c[4].match(/^(.*?)\s*\(([\d–-]+)\)\s*$/);
    return { n: c[0], name: c[1], max: Number(c[2]), top: c[3], mid: mid ? mid[1] : c[4], midPts: mid ? mid[2] : "", zero: c[5] };
  });
const total = criteria.reduce((a, c) => a + c.max, 0);
if (criteria.length !== 7 || total !== 50) throw new Error(`Ожидалось 7 критериев на 50 баллов, получено ${criteria.length} на ${total}`);

// ── Вёрстка ──
const FONT = "Arial", INK = "000000", MUTE = "555555", FILL = "E6E6E6";
const MARGIN_X = 680, MARGIN_Y = 560;
const PAGE_W = 11906 - 2 * MARGIN_X; // 10546
const thin = { style: BorderStyle.SINGLE, size: 6, color: INK };
const thick = { style: BorderStyle.SINGLE, size: 16, color: INK };
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const box = (b) => ({ top: b, bottom: b, left: b, right: b });
const shade = (fill) => ({ type: ShadingType.CLEAR, color: "auto", fill });

// «**жирный**» внутри строк рубрики
const runs = (t, o = {}) => t.split(/(\*\*[^*]+\*\*)/g).filter(Boolean).map((p) => p.startsWith("**")
  ? run(p.slice(2, -2), { ...o, bold: true }) : run(p, o));
const run = (t, o = {}) => new TextRun({ text: t, font: FONT, size: o.size || 18, bold: !!o.bold, color: o.color || INK, italics: !!o.italic });
const para = (children, o = {}) => new Paragraph({
  alignment: o.align || AlignmentType.LEFT, spacing: { before: o.before || 0, after: o.after ?? 0, line: o.line || 240 },
  children: Array.isArray(children) ? children : [run(children, o)],
});
const cell = (children, w, o = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders: o.borders || box(thin), verticalAlign: o.valign || VerticalAlign.TOP,
  shading: o.fill ? shade(o.fill) : undefined, columnSpan: o.span, margins: { top: 50, bottom: 50, left: 80, right: 80 },
  children,
});
const table = (cols, rows) => new Table({ width: { size: cols.reduce((a, b) => a + b, 0), type: WidthType.DXA }, layout: TableLayoutType.FIXED, columnWidths: cols, rows });
const tr = (cells, h, rule = HeightRule.ATLEAST) => new TableRow({ height: { value: h, rule }, children: cells, cantSplit: true });
const line = (label, width = 38) => [run(label + " ", { bold: true, size: 19 }), run("_".repeat(width), { size: 19, color: MUTE })];
// Необязательное поле: серая плашка «по желанию», подпись поля — серым
const OPT = () => new TextRun({ text: " по желанию ", font: FONT, size: 13, italics: true, color: INK, shading: { type: ShadingType.CLEAR, color: "auto", fill: "D9D9D9" } });
const optLine = (label, width = 38) => [run(label + " ", { bold: true, size: 19, color: MUTE }), OPT(), run(" " + "_".repeat(width), { size: 19, color: MUTE })];

// Таблица критериев: критерий | максимум | середина | 0 | балл
const COLS = [2250, 2700, 2450, 2050]; COLS.push(PAGE_W - COLS.reduce((a, b) => a + b, 0));
const headRow = () => tr([
  ["Критерий", ""], ["Максимум — за что", ""], ["Середина — за что", ""], ["0 — за что", ""], ["Балл", ""],
].map(([t, h], j) => cell([para([run(t, { bold: true, size: 16 })], { align: j === 4 ? AlignmentType.CENTER : AlignmentType.LEFT }),
  ...(h ? [para([run(h, { size: 13, italic: true, color: MUTE })])] : [])], COLS[j], { fill: FILL })), 360);
const critRow = (c) => tr([
  cell([para([run(`${c.n}. ${c.name}`, { bold: true, size: 18 })]), para([run(`до ${c.max} баллов`, { size: 16, color: MUTE })], { before: 60 })], COLS[0]),
  cell([para([run(`${c.max} · `, { bold: true, size: 17 }), ...runs(c.top, { size: 17 })], { line: 226 })], COLS[1]),
  cell([para([run(`${c.midPts} · `, { bold: true, size: 17 }), ...runs(c.mid, { size: 17 })], { line: 226 })], COLS[2]),
  cell([para([run("0 · ", { bold: true, size: 17 }), ...runs(c.zero, { size: 17 })], { line: 226 })], COLS[3]),
  cell([para([run(`/ ${c.max}`, { size: 16, color: MUTE })], { align: AlignmentType.RIGHT })], COLS[4], { borders: box(thick), valign: VerticalAlign.BOTTOM }),
], c.max >= 15 ? 2350 : 1750);
const critTable = (list) => table(COLS, [headRow(), ...list.map(critRow)]);

const title = (t, sub) => [
  para([run(t, { bold: true, size: 30 })]),
  para([run(sub, { size: 16, italic: true, color: MUTE })], { after: 100 }),
];
const fieldsTable = table([PAGE_W / 2, PAGE_W / 2], [
  tr([cell([para(line("Команда:", 32))], PAGE_W / 2, { borders: box(none) }), cell([para(optLine("Проект:", 23))], PAGE_W / 2, { borders: box(none) })], 380),
  tr([cell([para(line("Член жюри:", 30))], PAGE_W / 2, { borders: box(none) }), cell([para(line("Дата:", 35))], PAGE_W / 2, { borders: box(none) })], 380),
]);
const infoBox = (heading, items) => table([PAGE_W], [tr([cell([
  para([run(heading, { bold: true, size: 18 })], { after: 40 }),
  ...items.map((t) => para([run("•  ", { size: 17 }), ...runs(t, { size: 17 })], { after: 30, line: 232 })),
], PAGE_W, { fill: "F4F4F4" })], 300)]);

const front = [
  ...title("Оценочный бланк защиты проекта", "Заполняет каждый член жюри на каждую команду · лицевая сторона: критерии 1–4 · обратная: критерии 5–7 и итог"),
  para([run("Обязательно: ", { bold: true, size: 16 }), run("команда, член жюри, дата, баллы по семи критериям, итог, подпись.   ", { size: 16 }),
    OPT(), run("  — необязательные поля, для обратной связи команде.", { size: 16, color: MUTE })], { after: 100 }),
  fieldsTable,
  para("", { after: 80 }),
  infoBox("Как проходит защита", bullets("Как проходит защита")),
  para("", { after: 60 }),
  infoBox("Как ставить баллы", bullets("Как ставить баллы")),
  para("", { after: 100 }),
  critTable(criteria.slice(0, 4)),
];

// Итог: семь клеток по критериям и сумма
const SUMW = Math.floor((PAGE_W - 2000) / 7);
const SUMC = Array(7).fill(SUMW); SUMC.push(PAGE_W - 7 * SUMW);
const sumTable = table(SUMC, [
  tr([...criteria.map((c, j) => cell([para([run(`${c.n}`, { bold: true, size: 16 })], { align: AlignmentType.CENTER }),
    para([run(`из ${c.max}`, { size: 13, color: MUTE })], { align: AlignmentType.CENTER })], SUMC[j], { fill: FILL })),
  cell([para([run("Итого", { bold: true, size: 18 })], { align: AlignmentType.CENTER }), para([run("из 50", { size: 13, color: MUTE })], { align: AlignmentType.CENTER })], SUMC[7], { fill: FILL })], 420),
  tr([...criteria.map((c, j) => cell([para("")], SUMC[j])), cell([para("")], SUMC[7], { borders: box(thick) })], 620),
]);
const linedBox = (heading, hint, lines, w = PAGE_W, opt = false) => table([w], [
  tr([cell([para([run(heading, { bold: true, size: 18, color: opt ? MUTE : INK }), ...(opt ? [run("  "), OPT()] : [])]), para([run(hint, { size: 14, italic: true, color: MUTE })], { before: 30 })], w, { borders: { ...box(none), bottom: thin } })], 300),
  ...Array.from({ length: lines }, () => tr([cell([para("")], w, { borders: { ...box(none), bottom: { style: BorderStyle.DOTTED, size: 6, color: MUTE } } })], 420, HeightRule.EXACT)),
]);
const HALF = Math.floor(PAGE_W / 2) - 120;
const twoBoxes = new Table({
  width: { size: PAGE_W, type: WidthType.DXA }, layout: TableLayoutType.FIXED, columnWidths: [HALF, PAGE_W - 2 * HALF, HALF],
  rows: [new TableRow({ children: [
    new TableCell({ width: { size: HALF, type: WidthType.DXA }, borders: box(none), children: [linedBox("Лучшее в защите", "что команде стоит сохранить; например: «показали работающий прототип», «честно сверили результат с паспортом»", 4, HALF, true)] }),
    new TableCell({ width: { size: PAGE_W - 2 * HALF, type: WidthType.DXA }, borders: box(none), children: [para("")] }),
    new TableCell({ width: { size: HALF, type: WidthType.DXA }, borders: box(none), children: [linedBox("Совет команде на будущее", "один-два конкретных шага; например: «проверить на пяти пользователях», «подготовить запасной слайд с замерами»", 4, HALF, true)] }),
  ] })],
});

const back = [
  new Paragraph({ children: [new PageBreak()] }),
  ...title("Оценочный бланк защиты проекта", "Обратная сторона: критерии 5–7, итог и отзыв команде"),
  critTable(criteria.slice(4)),
  para("", { after: 140 }),
  para([run("Итог по критериям", { bold: true, size: 20 })], { after: 60 }),
  sumTable,
  para("", { after: 140 }),
  linedBox("Вопросы команде", "заметки для себя; задайте хотя бы по одному вопросу каждому участнику", 5, PAGE_W, true),
  para("", { after: 140 }),
  twoBoxes,
  para("", { after: 220 }),
  para([run("Подпись члена жюри ", { bold: true, size: 19 }), run("____________________", { size: 19, color: MUTE }),
    run("      Расшифровка ", { bold: true, size: 19, color: MUTE }), OPT(), run(" ______________________", { size: 19, color: MUTE })]),
];

const doc = new Document({
  creator: "ГУАП · Кафедра № 3", title: "Оценочный бланк защиты проекта",
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.PORTRAIT }, margin: { top: MARGIN_Y, bottom: MARGIN_Y, left: MARGIN_X, right: MARGIN_X } } },
    children: [...front, ...back],
  }],
});
Packer.toBuffer(doc).then((b) => {
  const out = process.argv[2] || path.join(ROOT, "zanyatiya", "Zanyatie_16_Ocenochnyy_List_Zhyuri.docx");
  fs.writeFileSync(out, b);
  console.log("OK", out, b.length);
});
