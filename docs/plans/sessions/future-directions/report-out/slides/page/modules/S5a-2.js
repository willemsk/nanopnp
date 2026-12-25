// S5a-2, the panel for 0.1 M: how far the potential of Na+ varies at rest, on ever finer meshes.

import { FAIL, INK, number, power } from "./shared/draw.js";
import { LOOKS, TEAL, done, plot, sheet, tag } from "./shared/kit.js";

const MODELS = [
  ["A", "ePNP", "ePNP-NS: 0.32", -24],
  ["E", "tied", "diffusivity tied to mobility: 0.022", -22],
  ["C", "consistent", "consistent model: 0.0049", 34],
];

export default {
  table: "S5a-2",
  draw(data, state, view) {
    const s = sheet(view);
    s.text(0, 20, "variation of the electrochemical potential of Na⁺, RT", { weight: 650 });
    const box = [56, 40, view.width - 70, view.height - 108];
    const { u, v } = plot(s, box, { across: [0.24, 0.0208], along: [0.002, 1], ticks: [0.2, 0.1, 0.05, 0.025], rungs: [0.01, 0.1, 1], label: (t) => number(t), rung: (t) => power(Math.round(Math.log10(t))), title: "size of the triangles at the wall, nm (finer to the right)", log: true, wide: true });
    s.root.insertBefore(s.rect(box[0], v(data.ceiling), box[2], v(0.002) - v(data.ceiling), { fill: "#e3f1e8" }), s.root.children[2]);
    s.line(box[0], v(data.ceiling), box[0] + box[2], v(data.ceiling), { stroke: FAIL, "stroke-width": 3 });
    tag(s, box[0] + 12, v(data.ceiling) + 25, "our limit: 0.01", { weight: 650, fill: FAIL, opacity: 0 });
    for (const [model, look, words, by] of MODELS) {
      const { colour, shape } = LOOKS[look];
      const rows = data.rows.filter((each) => each.model === model && each.concentration_M === 0.1 && each.mesh !== "working");
      const points = rows.map((each) => [u(each.wall_nm), v(each.spread_Na)]);
      s.curve(points, { stroke: colour, "stroke-width": 3.6 });
      for (const [x, y] of points) s.marker(shape, x, y, 9, { fill: colour });
      s.text(points.at(-1)[0] + 14, points.at(-1)[1] + by, words, { anchor: "end", weight: 650, size: 21, fill: look === "consistent" ? TEAL : colour });
    }
    s.line(box[0], v(0.002), box[0] + box[2], v(0.002), { stroke: INK });
    return done(s);
  },
};
