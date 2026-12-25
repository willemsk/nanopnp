// S5a-1, the flow at rest against the wall's element size, and the prototype's over v1's.

import { PANEL, Sheet, heading, legend, linear, logarithmic, number, power } from "./shared/draw.js";
import { STYLE, bound, columns, each, frame, series, swatch } from "./shared/plot.js";

const NAMES = { A: "ePNP-NS", C: "consistent model" };
const BAND = "#e9ebef";
const LOOKS = { A: STYLE.v1, C: STYLE.judged };

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    let y = heading(sheet, "S5a-1", "registered for the brief's four levels; exploratory for the fifth, run after the verdict and outside every mark");
    const entries = ["A", "C"].map((model) => ({ name: NAMES[model], draw: swatch(LOOKS[model]) }));
    const open = each([LOOKS.A, LOOKS.C]);
    entries.push({
      ...open,
      name: "fifth mesh, run after the verdict",
      draw: (s, x, at) => {
        s.rect(x - 2, at - size * 0.7, open.swatch + 4, size * 1.4, { fill: BAND });
        open.draw(s, x, at);
      },
    });
    const walls = [...new Set(data.rows.map((row) => row.wall_nm))].sort((a, b) => b - a);
    y = legend(sheet, entries, 0, y + size * 0.9, width);

    const { across, wide, left } = columns(width, 2, size * 2.2);
    const start = y;
    const [upper, lower] = [size * 14, size * 10];
    [0.1, 1].forEach((concentration, i) => {
      const x0 = left(i) + size * 3.4;
      const x1 = left(i) + wide - size * 0.4;
      let top = across === 1 && i ? y + size * 1.4 : start + size * 0.6;
      sheet.text(left(i), top + size, `${number(concentration)} M`, { weight: 650 });
      top += size * 3.6;
      const at = logarithmic([0.25, 0.0095], [x0, x1]);
      const rows = data.rows.filter((row) => row.concentration_M === concentration);
      const of = (model, up, key) =>
        walls.map((wall) => rows.find((row) => row.model === model && row.wall_nm === wall)).map((row) => ({ ...row, x: at(row.wall_nm), y: up(row[key]) }));
      const apart = (tall, y0) => {
        const from = (at(walls[3]) + at(walls[4])) / 2;
        sheet.rect(from, y0, x1 - from, tall, { fill: BAND });
      };
      const after = (row) => row.status === "exploratory";

      const norm = logarithmic([2e-5, 4e-3], [top + upper, top]);
      apart(upper, top);
      frame(sheet, { x0, x1, y0: top, y1: top + upper, across: at, up: norm, xticks: walls, xlabel: number, yticks: [1e-4, 1e-3], ylabel: (t) => power(Math.round(Math.log10(t))), title: "residual flow, in the solve's unit" });
      for (const model of ["A", "C"]) series(sheet, of(model, norm, "rest_norm"), LOOKS[model], { open: after });

      const second = top + upper + size * 4.6;
      const ratio = linear([0, 3.6], [second + lower, second]);
      apart(lower, second);
      const end = frame(sheet, { x0, x1, y0: second, y1: second + lower, across: at, up: ratio, xticks: walls, xlabel: number, yticks: [0, 1, 2, 3], ylabel: number, title: "ratio, consistent model over ePNP-NS", xtitle: "size of the elements at the wall, nm (finer to the right)" });
      bound(sheet, `limit of ${number(data.bound)}`, { x0, x1, y: ratio(data.bound) });
      const drawn = of("C", ratio, "over_v1");
      series(sheet, drawn, LOOKS.C, { open: after });
      for (const row of drawn) sheet.text(row.x, row.y + size * 1.6, number(row.over_v1, 2), { anchor: "middle", weight: 650, halo: after(row) ? BAND : PANEL });
      y = end;
    });
    return sheet.finish(y + size * 0.4);
  },
};
