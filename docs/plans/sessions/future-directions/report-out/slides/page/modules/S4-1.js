// S4-1, each simulated property against its measured value, in units of what we tolerate.

import { FAIL, INK, MUTED, PASS, SERIES, linear, number } from "./shared/draw.js";
import { done, sheet } from "./shared/kit.js";

const NAMES = { density: "density", "D Na+": "diffusivity of Na⁺", "D Cl-": "diffusivity of Cl⁻", conductivity: "conductivity", "transport number": "transport number", permittivity: "permittivity" };
export const MODELS = [["M", "scaled model", SERIES[0], "circle"], ["O", "unscaled model", SERIES[1], "diamond"]];
const COLOURS = { holds: PASS, undecided: MUTED, fails: FAIL };

export default {
  table: "S4-1",
  controls: () => [{ key: "salt", label: "Concentration", opening: 1, options: [[1, "1 mol/kg"], [0.1, "0.1 mol/kg"]] }],

  draw(data, { salt }, view) {
    const s = sheet(view);
    const names = Object.keys(NAMES).filter((name) => data.rows.some((each) => each.property === name && each.concentration_mol_kg === salt));
    const [left, right, top, foot] = [186, view.width - 100, 70, view.height - 66];
    const u = linear([-3.7, 3.7], [left, right]);
    const step = (foot - top) / names.length;
    s.rect(u(-1), top, u(1) - u(-1), foot - top, { fill: "#e3f1e8" });
    s.text(u(0), top - 12, "within our tolerance", { anchor: "middle", fill: PASS, weight: 650 });
    s.line(u(0), top, u(0), foot, { stroke: INK, "stroke-width": 1.6 });
    MODELS.forEach(([, words, colour, shape], i) => {
      s.marker(shape, 12 + i * 170, 14, 8.5, { fill: colour });
      s.text(28 + i * 170, 20, words, { weight: 600 });
    });
    names.forEach((name, i) => {
      const y = top + i * step;
      s.line(0, y, view.width, y);
      s.text(0, y + step / 2 + 6, NAMES[name], { weight: 600 });
      MODELS.forEach(([model, , colour, shape], k) => {
        const row = data.rows.find((each) => each.property === name && each.concentration_mol_kg === salt && each.model === model);
        const at = y + step * (k ? 0.72 : 0.3);
        s.line(u(row.off - row.bar), at, u(row.off + row.bar), at, { stroke: colour, "stroke-width": 4 });
        s.marker(shape, u(row.off), at, 8.5, { fill: colour });
        s.text(view.width, at + 6, row.mark, { anchor: "end", fill: COLOURS[row.mark], weight: 600 });
      });
    });
    s.line(0, foot, view.width, foot);
    for (const t of [-3, -2, -1, 0, 1, 2, 3]) s.text(u(t), foot + 24, number(t), { anchor: "middle", fill: MUTED });
    s.text((left + right) / 2, foot + 52, "difference from the measurement, in tolerances", { anchor: "middle" });
    return done(s);
  },
};
