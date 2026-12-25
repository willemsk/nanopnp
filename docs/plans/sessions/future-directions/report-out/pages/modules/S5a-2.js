// S5a-2, the spread of the Na+ potential at rest against the wall's element size.

import { INK, MUTED, PANEL, Sheet, heading, legend, logarithmic, number, power } from "./shared/draw.js";
import { STYLE, bound, columns, each, frame, notes, point, series, swatch } from "./shared/plot.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  A: "v1",
  E: "the control: the Einstein relation exact alone",
  C: "C, the prototype",
  open: "a level that S1 leaves out",
  up: "spread of the Na⁺ potential, RT",
  axis: "wall's element size, nm; finer to the right",
  limit: "ceiling",
  note: "S1 reads the working mesh and the two finest levels. It tests the decrement less sharply than the Einstein relation, by the independent check.",
  status: "registered, mark S1",
};

const LOOKS = {
  A: STYLE.v1,
  E: STYLE.third,
  C: STYLE.judged,
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? 0 : heading(sheet, "S5a-2", words.status);
    const ring = (s, x, at) => s.marker("diamond", x, at, size * 0.62, { fill: PANEL, stroke: INK, "stroke-width": 1.5 });
    const framed = (s, style, x, at) => {
      ring(s, x, at);
      point(s, style, x, at, { r: size * 0.26 });
    };
    const entries = Object.entries(LOOKS).map(([key, style]) => ({ name: words[key], draw: swatch(style) }));
    const styles = Object.values(LOOKS);
    entries.push({ name: `open: ${words.open}`, ...each(styles) });
    entries.push({ name: "in a diamond: the working mesh", swatch: 3 * 22, draw: (s, x, at) => styles.forEach((style, i) => framed(s, style, x + 11 + i * 22, at)) });
    if (high) entries.push({ name: `${words.limit} of ${number(data.ceiling)}`, swatch: size * 2.6, draw: (s, x, at, wide) => s.line(x, at, x + wide, at, { stroke: INK, "stroke-width": 1.6, "stroke-dasharray": "10 4" }) });
    const walls = [...new Set(data.rows.map((row) => row.wall_nm))].sort((a, b) => b - a);
    y = legend(sheet, entries, 0, y + size * (view.height ? 1.05 : 0.9), width);

    const { across, wide, left } = columns(width, 2, size * 2.2);
    const start = y;
    const tall = high ? high - y - size * 10.4 : size * 21;
    [0.1, 1].forEach((concentration, i) => {
      const x0 = left(i) + size * 3.4;
      const x1 = left(i) + wide - size * 0.4;
      let top = across === 1 && i ? y + size * 1.4 : start + size * 0.6;
      sheet.text(left(i), top + size, `${number(concentration)} M`, { weight: 650 });
      top += size * 3.6;
      const at = logarithmic([0.27, 0.0185], [x0, x1]);
      const up = logarithmic([high ? 0.0008 : 0.0013, 0.6], [top + tall, top]);
      y = frame(sheet, { x0, x1, y0: top, y1: top + tall, across: at, up, xticks: walls, xlabel: number, yticks: [0.01, 0.1], ylabel: (t) => power(Math.round(Math.log10(t))), title: words.up, xtitle: words.axis });
      bound(sheet, high ? "" : `${words.limit} of ${number(data.ceiling)}`, { x0, x1, y: up(data.ceiling), end: true });
      const rows = data.rows.filter((row) => row.concentration_M === concentration).map((row) => ({ ...row, x: at(row.wall_nm), y: up(row.spread_Na) }));
      for (const [model, style] of Object.entries(LOOKS)) {
        const here = rows.filter((row) => row.model === model);
        const working = here.find((row) => row.mesh === "working");
        const levels = here.filter((row) => row !== working);
        ring(sheet, working.x, working.y);
        series(sheet, levels, style, { open: (row) => !row.in_S1 });
        point(sheet, style, working.x, working.y, { r: size * 0.26 });
        // Above its line for v1 and the control, and below it for C, whose line nears the ceiling.
        for (const row of levels) {
          const far = model === "C" ? size * 1.75 : -size * 0.95;
          sheet.text(row.x, row.y + far, number(Number(row.spread_Na.toPrecision(2))), { anchor: "middle", halo: PANEL });
        }
        if (model === "C") sheet.text(working.x + size * 0.9, working.y - size * 0.35, number(Number(working.spread_Na.toPrecision(2))), { halo: PANEL });
      }
    });
    y = notes(sheet, y, [words.note]);
    if (!high) return sheet.finish(y);
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
