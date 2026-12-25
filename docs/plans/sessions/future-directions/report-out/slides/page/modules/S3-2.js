// S3-2, the two panels for the smallest sphere: the drop of the current, solved and estimated.

import { INK, MUTED, SERIES, number } from "./shared/draw.js";
import { LIQUID, done, key, leader, plot, sheet } from "./shared/kit.js";

const ESTIMATE = "C2"; // the volume and the detour of the field lines, the better of the two

export default {
  table: "S3-2",
  draw(data, state, view) {
    const s = sheet(view);
    const gap = 40;
    const wide = (view.width - 60 - gap) / 2;
    [[0, "uncharged"], [-4, "−4 e"]].forEach(([charge, title], i) => {
      const panel = data.panels.find((each) => each.ratio === 0.1 && each.charge_e === charge);
      const x = 60 + i * (wide + gap);
      const box = [x, 62, wide, view.height - 128];
      const { u, v } = plot(s, box, { across: [-14.6, 14.6], along: [-0.3, 0.3], ticks: [-10, -5, 0, 5, 10], rungs: [-0.2, -0.1, 0, 0.1, 0.2], label: (t) => number(t), rung: (t) => (i ? "" : number(t)), title: "position of the sphere, nm", grid: false });
      const [a, b] = data.lumen_nm.map(u);
      s.root.insertBefore(s.rect(a, box[1], b - a, box[3], { fill: LIQUID }), s.root.children[2]);
      s.text(x, 20, title, { weight: 650, size: 21 });
      s.text(a + 10, box[1] + 24, "inside the pore", { fill: MUTED });
      s.line(x, v(0), x + wide, v(0), { stroke: INK, "stroke-width": 1.6 });
      const line = (key, attributes) => s.curve(panel.z_nm.map((z, k) => [u(z), v(panel[key][k])]), attributes);
      line(ESTIMATE, { stroke: SERIES[0], "stroke-width": 3.4, "stroke-dasharray": "10 7" });
      line("reference", { stroke: INK, "stroke-width": 3.4 });
      panel.z_nm.forEach((z, k) => s.add("circle", { cx: u(z), cy: v(panel.reference[k]), r: 5.5, fill: INK }));
      if (!i) return s.text(0, 48, "drop of the current, %");
      s.text(u(-2.6), v(-0.24) + 6, "the current rises here", { weight: 650 });
      return leader(s, u(-2.8), v(-0.24), u(-6), v(-0.226));
    });
    key(s, view.width, 48, [["solved with the sphere", { stroke: INK }], ["estimated from the volume", { stroke: SERIES[0], "stroke-dasharray": "10 7" }]]);
    return done(s);
  },
};
