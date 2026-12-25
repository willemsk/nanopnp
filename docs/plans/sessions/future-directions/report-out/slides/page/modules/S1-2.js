// S1-2 with S1-1 as a strip: the gradient against pores with new meshes, and its 117 errors.

import { FAIL, INK, SERIES, number, power, stroke } from "./shared/draw.js";
import { done, plot, sheet, tag } from "./shared/kit.js";

const PLOTS = [
  { across: [-0.22, 0.22], along: [-26, 26], ticks: [-0.2, -0.1, 0, 0.1, 0.2], rungs: [-20, -10, 0, 10, 20], title: "change of the radius, nm" },
  { across: [-0.22, 0.22], along: [-5.2, 5.2], ticks: [-0.2, 0, 0.2], rungs: [-4, -2, 0, 2, 4], title: "each face moved outwards, nm" },
];
const R = 4.6;

export default {
  table: ["S1-2", "S1-1"],
  draw([solved, small], state, view) {
    const s = sheet(view);
    const strip = 118;
    const high = view.height - strip - 100;
    const wide = [view.width * 0.56, view.width * 0.31];
    PLOTS.forEach((each, i) => {
      const x = i ? view.width - wide[1] - 8 : 44;
      const { points, fit, tangent_pA: tangent, apart_percent: apart } = solved.panels[i];
      const { u, v } = plot(s, [x, 32, wide[i], high], { ...each, label: (t) => number(t), rung: (t) => number(t) });
      if (!i) s.text(x - 38, 16, "change of the current, pA");
      const ends = [points[0].offset_nm, points.at(-1).offset_nm];
      s.curve(ends.map((r, k) => [u(r), v(tangent[k])]), { stroke: INK, "stroke-width": 2.2, "stroke-dasharray": "9 5" });
      s.curve(fit.offset_nm.map((r, k) => [u(r), v(fit.current_pA[k])]), { stroke: SERIES[0], "stroke-width": 3 });
      for (const { offset_nm: r, current_pA: current } of points) s.add("circle", { cx: u(r), cy: v(current), r: 7.5, fill: SERIES[0], stroke: "#ffffff", "stroke-width": 1.5 });
      tag(s, i ? x + wide[1] - 14 : x + wide[0] - 20, i ? 62 : 32 + high - 22, `slopes differ by ${apart.toFixed(2)}%`, { anchor: "end", weight: 700, size: 22 });
      if (i) return;
      s.add("circle", { cx: x + 32, cy: 56, r: 7.5, fill: SERIES[0] });
      s.text(x + 54, 62, "a pore with its own mesh");
      stroke(SERIES[0], "", { "stroke-width": 3 })(s, x + 18, 82, 28);
      s.text(x + 54, 88, "curve fitted to the nine pores");
      stroke(INK, "9 5")(s, x + 18, 108, 30);
      s.text(x + 54, 114, "the adjoint gradient");
    });

    // Every comparison is a dot at its own error; dots that would touch are piled up.
    const [left, foot] = [44, view.height - 30];
    const right = view.width - 8;
    s.text(left - 38, foot - strip + 48, "relative error of the gradient, 117 comparisons");
    const { u } = plot(s, [left, foot - 62, right - left, 62], { across: [5e-12, 4e-6], along: [0, 1], ticks: [1e-11, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6], rungs: [], label: (t) => power(Math.round(Math.log10(t))), wide: true });
    const placed = [];
    for (const { error } of [...small.rows].sort((a, b) => a.error - b.error)) {
      const at = u(error);
      let up = foot - R - 1;
      while (placed.some(([px, py]) => (px - at) ** 2 + (py - up) ** 2 < (2 * R + 0.4) ** 2)) up -= 1;
      placed.push([at, up]);
      s.add("circle", { cx: at.toFixed(1), cy: up, r: R, fill: SERIES[0] });
    }
    s.line(u(small.bound), foot - 66, u(small.bound), foot, { stroke: FAIL, "stroke-width": 3 });
    s.text(u(small.bound) + 10, foot - 36, "our limit", { weight: 650, fill: FAIL });
    return done(s);
  },
};
