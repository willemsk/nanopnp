// S5b-1, the bias that the streamline term adds to the current, against the wall's element size.

import { INK, MUTED, Sheet, heading, legend, logarithmic, number } from "./shared/draw.js";
import { STYLE, frame, series, swatch, whisker } from "./shared/plot.js";

const LOOKS = {
  "C+": ["consistent model", { ...STYLE.judged, shape: "diamond", dash: "7 7", line: { "stroke-width": 2.4, "stroke-linecap": "butt" }, r: 0.55, open: true }],
  S: ["coupled-flux model", { ...STYLE.third, dash: "" }],
  A: ["ePNP-NS", STYLE.v1],
};
/** The digits of each level, the coarsest first: a level is as exact as its uncertainty. */
const DIGITS = [2, 3, 4];

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    let y = heading(sheet, "S5b-1", "registered, mark T1; the streamline term, sl; every solve took the exact wall distance");
    const entries = Object.values(LOOKS).map(([name, style]) => ({ name, draw: swatch(style), swatch: style.open ? size * 3.4 : undefined }));
    entries.push({ name: `limit, ${number(data.bound_over_v1)} times the change of ePNP-NS`, draw: (s, x, at, wide) => s.line(x, at, x + wide, at, { stroke: INK, "stroke-width": 1.6, "stroke-dasharray": "10 4" }) });
    entries.push({ name: "bar: disagreement of two ways to compute the current", swatch: size, draw: (s, x, at) => whisker(s, [at - size * 0.55, at + size * 0.55], x + size / 2, { across: false }) });
    const walls = data.bound.map((each) => each.wall_nm);
    y = legend(sheet, entries, 0, y + size * 0.9, width);

    const x0 = width >= 700 ? size * 12 : size * 7.4;
    const x1 = width - size * 0.6;
    const top = y + size * 2;
    const tall = size * 20;
    const at = logarithmic([1.15, 0.139], [x0, x1]);
    const up = logarithmic([0.6, 25], [top + tall, top]);
    y = frame(sheet, { x0, x1, y0: top, y1: top + tall, across: at, up, xticks: walls, xlabel: number, yticks: [1, 2, 5, 10, 20], ylabel: number, title: "change of the current, %", xtitle: "size of the elements at the wall, nm (finer to the right)" });
    sheet.curve(data.bound.map((each) => [at(each.wall_nm), up(each.bias_percent)]), { stroke: INK, "stroke-width": 1.6, "stroke-dasharray": "10 4" });
    const drawn = (model) => data.rows.filter((row) => row.model === model).map((row) => ({ ...row, x: at(row.wall_nm), y: up(row.bias_percent) }));
    // C⁺ and S lie together, so S's line is drawn first and shows in the gaps of C⁺'s dashes.
    for (const model of ["S", "C+", "A"]) {
      const { colour, dash, line } = LOOKS[model][1];
      sheet.curve(drawn(model).map(({ x, y: high }) => [x, high]), { stroke: colour, "stroke-dasharray": dash, ...line });
    }
    for (const [model, [, style]] of Object.entries(LOOKS)) {
      const rows = drawn(model);
      // C⁺'s marker is larger and open, and S's stands inside it.
      series(sheet, rows, style, { line: false, open: () => Boolean(style.open), r: style.r ? style.r * size : size * 0.32 });
      for (const row of rows) whisker(sheet, [up(row.bias_percent - row.uncertainty_percent), up(row.bias_percent + row.uncertainty_percent)], row.x, { across: false, cap: model === "C+" ? 13 : 7, colour: style.colour });
    }

    // The values under their wall sizes, because C+'s and S's cannot be told apart above.
    y += size * 1.8;
    const row = (name, cells, options) => {
      sheet.text(0, y, name, { weight: 650 });
      cells.forEach((words, i) => sheet.text(at(walls[i]), y, words, { anchor: "middle", ...options }));
      y += size * 1.5;
    };
    const narrow = width < 700;
    const names = { "C+": "consistent, %", S: "coupled-flux, %", A: "ePNP-NS, %" };
    const of = (model, wall) => data.rows.find((each) => each.model === model && each.wall_nm === wall);
    row(narrow ? "limit, %" : "limit, %", data.bound.map((each) => number(each.bias_percent, DIGITS[walls.indexOf(each.wall_nm)])));
    for (const model of ["C+", "S", "A"]) {
      row(names[model], walls.map((wall, i) => {
        const each = of(model, wall);
        const apart = number(each.uncertainty_percent, DIGITS[i]);
        return `${number(each.bias_percent, DIGITS[i])}${narrow ? "" : ` ± ${apart}`}`;
      }));
    }
    row("coupled-flux over ePNP-NS", walls.map((wall) => number(of("S", wall).over_v1, 3)), { fill: MUTED });
    row("consistent over ePNP-NS", walls.map((wall) => number(of("C+", wall).over_v1, 3)), { fill: MUTED });
    return sheet.finish(y);
  },
};
