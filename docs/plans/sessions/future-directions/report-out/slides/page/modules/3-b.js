// 3-b, the idea of Spike 3: the water's velocity with the sphere in place, and without it.

import { EDGE, INK, number } from "./shared/draw.js";
import { BODY, SOLID, colourBar, done, inside, sheet, tag, tile } from "./shared/kit.js";

const [REACH, HELD, RADIUS, SPHERE] = [7, 6.4, 4.5, 1.35]; // nm
const TEALS = ["#ffffff", "#cfe9ef", "#7fc3d3", "#1f8ea9", "#04475c"];
export const MAPS = { solved: "sphere-blocked", without: "sphere-open" };

/** Draw one of the two maps in a box, with its membrane and the sphere or its outline. */
export function map(s, [x, y, width, height], name) {
  const unit = width / (2 * REACH);
  const full = 2 * HELD * unit;
  const [middle, zero] = [x + width / 2, y + height / 2];
  inside(s, [x, y, width, height], () => tile(s, MAPS[name], x, zero - full / 2, width, full));
  for (const way of [1, -1]) {
    const face = middle + way * RADIUS * unit;
    s.rect(way > 0 ? face : x, y, (REACH - RADIUS) * unit, height, { fill: SOLID });
    s.line(face, y, face, y + height, { stroke: INK, "stroke-width": 1.8 });
  }
  const solved = name === "solved";
  s.add("circle", { cx: middle, cy: zero, r: SPHERE * unit, fill: solved ? BODY : "none", stroke: INK, "stroke-width": 2, "stroke-dasharray": solved ? "" : "6 4" });
  s.rect(x, y, width, height, { fill: "none", stroke: EDGE });
  return { middle, zero, unit };
}

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const gap = 24;
    const wide = (view.width - gap) / 2;
    const high = view.height - 104;
    [["solved", "Solved with the sphere in place"], ["without", "Solved without it"]].forEach(([name, title], i) => {
      const x = i * (wide + gap);
      s.text(x, 18, title, { weight: 650, size: 20 });
      const { middle, zero, unit } = map(s, [x, 30, wide, high], name);
      if (!i) {
        s.text(middle, zero + 6, "−4 e", { anchor: "middle", weight: 650 });
        tag(s, middle, zero + high / 2 - 12, "sphere: 0.3 of the pore's radius", { anchor: "middle" });
        s.text(middle + 5.75 * unit, zero, "membrane", { anchor: "middle", rotate: -90 });
      }
    });
    s.text(0, view.height - 38, "water velocity along the pore, mm/s");
    colourBar(s, wide + gap, view.height - 52, wide - 12, TEALS, [0, 5, 10, 15, 20, 25], (v) => v / 25, { height: 16, label: (t) => number(t) });
    return done(s);
  },
};
