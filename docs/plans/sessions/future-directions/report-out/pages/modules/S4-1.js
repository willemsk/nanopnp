// S4-1, each bulk property's difference from its target, in bands, for both force fields.

import { MUTED, Sheet, axisBelow, heading, legend, linear, wrapped } from "./shared/draw.js";
import { STYLE, notes, point, whisker } from "./shared/plot.js";

const LABELS = {
  density: "density",
  "D Na+": "D of Na⁺",
  "D Cl-": "D of Cl⁻",
  conductivity: "conductivity",
  "transport number": "transport number",
  permittivity: "permittivity",
  M: "model M, TIP4P/2005 with Madrid-Transport",
  O: "model O, OPC with unscaled ions",
  band: "band",
  allowed: "the registered band",
  bar: "two standard errors either way",
  axis: "difference from the target, in bands",
  absent: "judged at 0.1 mol/kg alone",
  status: "registered, the marks of the calibration",
  notes: [
    "Not calibrated rests on the transport properties, and the permittivity divides the calibrated classes alone.",
    "Model M's transport number at 1 mol/kg reads undecided with averaging blocks longer than the registered 2 ns, by the independent check.",
    "The conductivity is scored with whole charges, as the brief says. With the charges as simulated, model M's is 4.62 ± 0.14 S/m at 1 mol/kg, for a target of 8.41.",
  ],
};
const LOOKS = { M: STYLE.judged, O: STYLE.v1 };
const BAND = "#e6e9ef";
const NAMES = ["density", "D Na+", "D Cl-", "conductivity", "transport number", "permittivity"];

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? size * 0.1 : heading(sheet, "S4-1", words.status);
    y = legend(sheet, [
      ...["M", "O"].map((model) => ({ name: words[model], swatch: size, draw: (s, x, at, wide) => point(s, LOOKS[model], x + wide / 2, at) })),
      { name: words.allowed, draw: (s, x, at, wide) => s.rect(x, at - size * 0.6, wide, size * 1.2, { fill: BAND }) },
      words.bar && { name: words.bar, draw: (s, x, at, wide) => whisker(s, [x, x + wide], at) },
    ].filter(Boolean), 0, y + size * 0.9, width);

    // The two panels share one column of names, and each has its own column of bands.
    const names = Math.max(...NAMES.map((name) => sheet.measure(words[name]))) + size * 0.8;
    const band = size * 3.4;
    const gap = size * 1.6;
    const wide = (width - names - gap) / 2;
    const step = size * (high ? 2.62 : 2.9);
    const top = y + size * 1.1;
    let end = top;
    [1, 0.1].forEach((salt, i) => {
      const left = names + i * (wide + gap);
      const [x0, x1] = [left + band, left + wide - size * 2.4];
      const at = linear([-4, 3], [x0, x1]);
      sheet.text(x0, top, `${salt} mol/kg`, { weight: 650 });
      sheet.text(x0 - size * 0.6, top, words.band, { anchor: "end", fill: MUTED });
      const first = top + size * 0.6;
      const last = first + step * NAMES.length;
      sheet.rect(at(-1), first, at(1) - at(-1), last - first, { fill: BAND });
      sheet.line(at(0), first, at(0), last, { stroke: MUTED, "stroke-width": 1.2 });
      NAMES.forEach((name, k) => {
        const rows = data.rows.filter((row) => row.property === name && row.concentration_mol_kg === salt);
        const middle = first + (k + 0.5) * step;
        if (k) sheet.line(i ? left : 0, first + k * step, x1, first + k * step);
        if (!i) sheet.text(0, middle + size * 0.35, words[name]);
        if (!rows.length) {
          const lines = wrapped(words.absent, size, at(0) - x0 - size);
          sheet.lines(x0 + size * 0.3, middle + size * (0.35 - 0.675 * (lines.length - 1)), lines, { fill: MUTED });
          return;
        }
        sheet.text(x0 - size * 0.6, middle + size * 0.35, rows[0].band, { anchor: "end", fill: MUTED });
        rows.forEach((row, j) => {
          const line = middle + (j - 0.5) * step * 0.44;
          const [a, b] = [at(row.off - row.bar), at(row.off + row.bar)];
          whisker(sheet, [a, b], line);
          point(sheet, LOOKS[row.model], at(row.off), line);
          // The mark stands on its point's outer side, away from the line at zero, where it has room.
          const edge = Math.min(a, at(row.off) - size * 0.34) - size * 0.5;
          const before = row.off < 0 && edge - sheet.measure(row.mark) > x0;
          sheet.text(before ? edge : Math.max(b, at(row.off) + size * 0.34) + size * 0.5, line + size * 0.35, row.mark, { anchor: before ? "end" : undefined });
        });
      });
      end = axisBelow(sheet, at, [-4, -3, -2, -1, 0, 1, 2, 3], { x0, x1, y: last, title: words.axis });
    });
    const foot = notes(sheet, end - size * 0.2, words.notes);
    if (!high) return sheet.finish(foot);
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
