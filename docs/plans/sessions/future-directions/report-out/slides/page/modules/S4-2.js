// S4-2, what a solution costs in hours of an inexpensive GPU.

import { INK, MUTED, logarithmic, number } from "./shared/draw.js";
import { done, sheet } from "./shared/kit.js";
import { MODELS } from "./S4-1.js";

const ROWS = [["state point", 1, "properties at 1 mol/kg"], ["state point", 0.1, "properties at 0.1 mol/kg"], ["friction", 1, "friction at 1 mol/kg"], ["friction", 0.1, "friction at 0.1 mol/kg"]];
const ZONES = [[3, 50, "#e3f1e8", ["cheap:", "up to 50 hours"]], [50, 500, "#f7ecc8", ["rentable:", "up to 500 hours"]], [500, 1400, "#fbe9e7", ["needs a", "cluster"]]];

export default {
  table: "S4-2",
  draw(data, state, view) {
    const s = sheet(view);
    const [left, top, foot] = [226, 104, view.height - 64];
    const u = logarithmic([3, 1400], [left, view.width - 4]);
    const step = (foot - top) / ROWS.length;
    MODELS.forEach(([, words, colour, shape], i) => {
      s.marker(shape, 12 + i * 170, 14, 8.5, { fill: colour });
      s.text(28 + i * 170, 20, words, { weight: 600 });
    });
    for (const [a, b, fill, words] of ZONES) {
      s.rect(u(a), top, u(b) - u(a), foot - top, { fill });
      s.lines((u(a) + u(b)) / 2, top - 38, words, { anchor: "middle", weight: 650, size: 19 });
    }
    for (const limit of data.limits) s.line(u(limit), top - 8, u(limit), foot, { stroke: INK, "stroke-width": 2.6 });
    ROWS.forEach(([item, salt, words], i) => {
      const y = top + i * step;
      s.line(0, y, view.width - 4, y, { stroke: "#ffffff", "stroke-width": 3 });
      s.text(0, y + step / 2 + 6, words, { weight: 600 });
      MODELS.forEach(([model, , colour, shape], k) => {
        const row = data.rows.find((each) => each.item === item && each.concentration_mol_kg === salt && each.model === model);
        const at = y + step * (k ? 0.68 : 0.32);
        s.line(u(row.low), at, u(row.high), at, { stroke: colour, "stroke-width": 4.5 });
        s.marker(shape, u(row.hours), at, 9, { fill: colour });
        s.text(u(row.high) + 12, at + 6, number(Math.round(row.hours)), { weight: 600 });
      });
    });
    s.line(left, foot, view.width - 4, foot, { stroke: INK });
    for (const t of [5, 10, 20, 50, 100, 200, 500, 1000]) s.text(u(t), foot + 24, number(t), { anchor: "middle", fill: MUTED });
    s.text((left + view.width) / 2, foot + 52, "hours of an inexpensive GPU, the T4", { anchor: "middle" });
    return done(s);
  },
};
