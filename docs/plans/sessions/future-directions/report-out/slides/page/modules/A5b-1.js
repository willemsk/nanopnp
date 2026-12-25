// A5b-1 with the mesh of 5b-a: Cl- beside the wall as its charge rises. Each frame is one solve.

import { EDGE, FAIL, INK, PANEL, hatch, number } from "./shared/draw.js";
import { CL, NA, done, plot, sheet, span, tag, tile } from "./shared/kit.js";

const RUNS = [["none", "without stabilisation"], ["sl", "with stabilisation"]];
const [TRIANGLE, CLOUD] = [1.0, 0.43]; // nm
const DOMAIN = [-0.06, 0.54]; // mol/L, one scale for both runs and all frames
const charge = (value) => `${number(value === 0 ? 0 : value, value === 0 ? 0 : 2)} C/m²`;
const bias = (value) => `${value > 0 ? "+" : ""}${number(value)} mV`;

export default {
  table: "A5b-1",
  swept: "step",
  frames: (data) => data.runs.sl.length,
  openingFrame: (data) => data.runs.none.length - 1,
  frameName: (data, i) => `wall charge ${charge(data.runs.sl[i].wall_charge_C_m2)}, bias ${bias(data.runs.sl[i].bias_mV)}`,

  draw(data, { frame }, view) {
    const s = sheet(view);
    const hatched = hatch(s, `below-${frame}`, "#e0a9a4");
    const picture = 236;
    const gap = 62;
    const wide = (view.width - picture - 2 * gap - 42) / 2;
    RUNS.forEach(([key, title], i) => {
      const run = data.runs[key];
      const at = run[Math.min(frame, run.length - 1)];
      const x = 42 + i * (wide + gap);
      s.text(x - 42, 20, title, { weight: 650, size: 20 });
      if (!i) s.text(x - 42, 48, "Cl⁻ near the wall, mol/L");
      const box = [x, 60, wide, view.height - 126];
      const { u, v } = plot(s, box, { across: data.membrane_nm, along: DOMAIN, ticks: [-6, -3, 0, 3, 6], rungs: [0, 0.1, 0.2, 0.3, 0.4, 0.5], label: (t) => number(t), rung: (t) => number(t), title: "position along the wall, nm", grid: false });
      s.rect(x, v(0), wide, v(DOMAIN[0]) - v(0), { fill: hatched });
      s.line(x, v(0), x + wide, v(0), { stroke: INK, "stroke-width": 1.8 });
      const curve = at.wall_Cl_mol_m3.map((value, k) => [u(data.z_nm[k]), v(value / 1000)]);
      s.curve(curve, { stroke: CL, "stroke-width": 3.6, "stroke-dasharray": at.solution ? "" : "9 6" });
      s.text(x + wide - 34, v(0.43), `wall charge ${charge(at.wall_charge_C_m2)}`, { anchor: "end", weight: 600 });
      s.text(x + wide - 34, v(0.43) + 23, `bias ${bias(at.bias_mV)}`, { anchor: "end", weight: 600 });
      tag(s, x + wide / 2, v(DOMAIN[0]) - 6, "below zero: impossible", { anchor: "middle", fill: FAIL, weight: 600, opacity: 0.9, size: 17 });
      if (at.solution) return;
      const low = curve.reduce((a, b) => (b[1] > a[1] ? b : a));
      s.add("circle", { cx: low[0], cy: low[1], r: 11, fill: "none", stroke: FAIL, "stroke-width": 3 });
      s.text(x + 34, v(0.25), "the solve stopped here", { weight: 700, fill: FAIL });
      s.line(x + 44, v(0.235), low[0], low[1] - 13, { stroke: FAIL, "stroke-width": 1.6 });
    });

    // The mesh at the wall: a triangle beside the reach of the ion cloud, to one scale.
    const x = view.width - picture;
    const unit = picture / 1.8; // px for each nm of the picture, which is 1.98 nm high
    const [top, high] = [60, 1.98 * unit];
    const wall = x + (2 - 0.6) * unit;
    s.lines(x, 20, ["triangles of 1.0 nm", "at the wall"], { weight: 650 });
    tile(s, "wall-mesh-coarse", x, top, picture, high);
    s.rect(x, top, picture, high, { fill: "none", stroke: EDGE });
    s.line(wall, top, wall, top + high, { stroke: INK, "stroke-width": 2.4 });
    span(s, wall + 14, top + high / 2 - (TRIANGLE * unit) / 2, wall + 14, top + high / 2 + (TRIANGLE * unit) / 2);
    s.rect(wall - CLOUD * unit, top + high * 0.5 - 6, CLOUD * unit, 12, { fill: NA, stroke: PANEL, "stroke-width": 2 });
    s.text(x, top + high + 28, "ion cloud: 0.43 nm", { weight: 650, fill: NA });
    return done(s);
  },
};
