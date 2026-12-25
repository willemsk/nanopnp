// S4-2, the T4-hours of a state point and of the friction share, against the limits of the classes.

import { EDGE, INK, MUTED, PANEL, Sheet, axisBelow, heading, legend, logarithmic, number } from "./shared/draw.js";
import { STYLE, notes, point } from "./shared/plot.js";

const LABELS = {
  "state point": "a state point",
  friction: "the friction share",
  M: "model M",
  O: "model O",
  range: "range at 95 %, 0.77 to 1.35 times the value, from the averaging blocks alone",
  axis: "T4-hours",
  status: "registered, the classes of the cost model",
  notes: [
    "The worse model gives each class. The friction's class at 1 mol/kg is not certain: its line runs from 32 to 57 hours, across the limit of 50.",
    "If the errors at 0.1 mol/kg are low by the scatter between replicas, as the independent check finds probable, the two costs there are 120 and 320 hours, still rentable.",
    "The viscosity has no class, because its set-up mark failed.",
  ],
};
const LOOKS = { M: STYLE.judged, O: STYLE.v1 };

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? size * 0.1 : heading(sheet, "S4-2", words.status);
    y = legend(sheet, [
      ...["M", "O"].map((model) => ({ name: words[model], swatch: size, draw: (s, x, at, wide) => point(s, LOOKS[model], x + wide / 2, at) })),
      { name: words.range, draw: (s, x, at, wide) => s.line(x, at, x + wide, at, { stroke: INK, "stroke-width": 1.6 }) },
    ], 0, y + size * 0.9, width);

    const groups = [];
    for (const row of data.rows) {
      const name = `${words[row.item]}, ${number(row.concentration_mol_kg)} mol/kg`;
      if (groups.at(-1)?.name !== name) groups.push({ name, rows: [] });
      groups.at(-1).rows.push(row);
    }
    const names = Math.max(...groups.map(({ name }) => sheet.measure(name))) + size;
    const [x0, x1] = [names + size * 0.4, width - size * 1.6];
    const at = logarithmic([5, 1000], [x0, x1]);
    const [cheap, rentable] = data.limits;
    const step = size * (high ? 3.5 : 3.6);
    const first = y + size * 1.9;
    const last = first + step * groups.length;
    [["cheap", 5, cheap], ["rentable", cheap, rentable], ["cluster", rentable, 1000]].forEach(([name, from, to]) => {
      sheet.text((at(from) + at(to)) / 2, first - size * 0.65, name, { anchor: "middle", weight: 650 });
    });
    for (const limit of data.limits) sheet.line(at(limit), first - size * 1.5, at(limit), last, { stroke: INK, "stroke-width": 2.2 });
    groups.forEach(({ name, rows }, i) => {
      const top = first + i * step;
      sheet.line(0, top, x1, top);
      sheet.text(0, top + step / 2 + size * 0.35, name);
      rows.forEach((row, j) => {
        const line = top + step * (0.28 + 0.44 * j);
        sheet.line(at(row.low), line, at(row.high), line, { stroke: INK, "stroke-width": 1.6 });
        point(sheet, LOOKS[row.model], at(row.hours), line);
        sheet.text(at(row.high) + size * 0.6, line + size * 0.35, number(row.hours, row.hours < 20 ? 1 : 0), { weight: 650, halo: PANEL });
      });
    });
    sheet.line(x0, first, x0, last, { stroke: EDGE });
    const end = axisBelow(sheet, at, [5, 10, 20, 50, 100, 200, 500, 1000], { x0, x1, y: last, title: words.axis });
    const foot = notes(sheet, end, words.notes);
    if (!high) return sheet.finish(foot);
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
