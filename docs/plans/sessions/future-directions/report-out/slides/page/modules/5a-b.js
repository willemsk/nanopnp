// 5a-b with the ratio of I5a-1: the force at a rim, and the residual flow on ever finer meshes.

import { EDGE, FAIL, INK, PANEL, number } from "./shared/draw.js";
import { LOOKS, SOLID, done, fetched, inside, plot, scaleBar, sheet, tag, tile } from "./shared/kit.js";

const [LEFT, REACH] = [1.7, 0.6]; // nm from the axis, and the side of the map
const RIMS = { sharp: "K1", smooth: "K2" };

export default {
  ready: fetched("rim-sharp", "rim-blended"),
  table: "I5a-1",
  controls: () => [{ key: "rim", label: "Rim", opening: "sharp", options: [["sharp", "sharp"], ["smooth", "smooth transition"]] }],

  draw(data, { rim }, view) {
    const s = sheet(view);
    // The map shows the part of the picture round the rim that the slide's height leaves.
    const wide = 476;
    const high = view.height - 32;
    const unit = wide / REACH;
    const up = 32 - (wide - high) / 2;
    s.text(0, 20, "force that drives the residual flow", { weight: 650, size: 20 });
    inside(s, [0, 32, wide, high], () => {
      tile(s, `rim-${rim === "sharp" ? "sharp" : "blended"}`, 0, up, wide, wide);
      const [x, y] = [(2 - LEFT) * unit, up + wide / 2];
      s.rect(x, y, wide, wide, { fill: SOLID, stroke: INK, "stroke-width": 2 });
    });
    s.rect(0, 32, wide, high, { fill: "none", stroke: EDGE });
    s.text(wide * 0.75, 32 + high * 0.72, "membrane", { anchor: "middle", weight: 600 });
    tag(s, 14, 32 + high - 14, "inside the pore");
    s.rect(wide - 0.1 * unit - 26, 42, 0.1 * unit + 16, 40, { fill: PANEL, opacity: 0.88, rx: 3 });
    scaleBar(s, wide - 0.1 * unit - 18, 74, 0.1 * unit, "0.1 nm");

    const x = wide + 90;
    s.text(x - 34, 20, "residual flow, consistent model over ePNP-NS", { weight: 650, size: 20 });
    const box = [x, 36, view.width - x - 14, view.height - 104];
    const { u, v } = plot(s, box, { across: [0.24, 0.0106], along: [0, 3.5], ticks: [0.2, 0.1, 0.05, 0.025, 0.0125], rungs: [0, 1, 2, 3], label: (t) => number(t), rung: (t) => number(t), title: "size of the triangles at the wall, nm (finer to the right)", wide: true });
    s.line(box[0], v(3), box[0] + box[2], v(3), { stroke: FAIL, "stroke-width": 3 });
    s.text(box[0] + 12, v(3) + 25, "our limit: 3", { weight: 650, fill: FAIL });
    const { colour } = LOOKS.consistent;
    const rows = data.rows.filter((each) => each.case === RIMS[rim] && each.concentration_M === 0.1 && each.model === "C" && each.mesh !== "working");
    if (rim === "sharp") s.curve(rows.map((each) => [u(each.wall_nm), v(each.over_v1)]), { stroke: colour, "stroke-width": 3.6 });
    for (const { wall_nm: size, over_v1: ratio, status } of rows) {
      const late = status === "exploratory";
      s.add("circle", { cx: u(size), cy: v(ratio), r: 9, fill: late ? PANEL : colour, stroke: late ? colour : PANEL, "stroke-width": late ? 3.4 : 1 });
      s.text(u(size) - (late ? 18 : 0), v(ratio) + (late ? 2 : -17), number(ratio, 2), { anchor: late ? "end" : "middle", weight: 650, fill: colour, size: 20 });
      if (late) s.text(u(size) + 6, v(0.4), "run afterwards, exploratory", { anchor: "end" });
      if (late) s.line(u(size), v(ratio) + 13, u(size), v(0.4) - 20, { stroke: INK });
    }
    return done(s);
  },
};
