// 1-a, the problem of Spike 1: many ways to change a pore, and one current that answers.

import { EDGE, INK, PANEL, SERIES, element } from "./shared/draw.js";
import { LIQUID, SOLID, arrow, block, done, sheet, signs } from "./shared/kit.js";

const [HALF, REACH, TALL, RADIUS] = [3, 4.6, 6.4, 2]; // nm
const SHIFT = 0.9; // the displacement as it is drawn
const SHAPES = [
  ["radius", () => 1],
  ["cone", (z) => z / HALF],
  ["constriction", (z) => -Math.exp(-(z ** 2))],
  ["bump at the mouth", (z) => Math.exp(-((z - HALF) ** 2))],
  ["membrane thickness", null],
];
const CHARGES = [["charge of the wall", "wall"], ["ring of charge in the membrane", "ring"]];

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const [gap, apart] = [16, 44];
    const wide = (view.width - 5 * gap - apart) / 7;
    const unit = wide / (2 * REACH);
    const top = 36;
    const high = 2 * TALL * unit;
    const small = { width: 2, head: 9 };
    const place = (x) => [(r) => x + (r + REACH) * unit, (z) => top + (TALL - z) * unit];
    const solid = ([u, v], half, wall, stroke) => {
      const heights = Array.from({ length: 61 }, (_, k) => -half + (k * 2 * half) / 60);
      for (const side of [1, -1]) {
        const edge = heights.map((z) => [u(side * (RADIUS + (wall ? SHIFT * wall(z) : 0))), v(z)]);
        s.curve([[u(side * REACH), v(-half)], ...edge, [u(side * REACH), v(half)]], { fill: SOLID, stroke, "stroke-width": 2.6 });
      }
    };
    const panel = (x, words, draw) => {
      s.rect(x, top, wide, high, { fill: LIQUID });
      draw(place(x));
      s.rect(x, top, wide, high, { fill: "none", stroke: EDGE });
      block(s, x + wide / 2, top + high + 26, words, wide + 8, { anchor: "middle" });
    };

    s.text(0, 20, "Move the wall", { weight: 650, size: 21 });
    SHAPES.forEach(([name, wall], i) => {
      panel(i * (wide + gap), name, ([u, v]) => {
        const half = HALF + (wall ? 0 : SHIFT);
        solid([u, v], half, wall, SERIES[0]);
        for (const side of [1, -1]) {
          s.curve([[REACH, HALF], [RADIUS, HALF], [RADIUS, -HALF], [REACH, -HALF]].map(([r, z]) => [u(side * r), v(z)]), { stroke: INK, "stroke-width": 1.4, "stroke-dasharray": "5 4" });
          if (!wall) for (const way of [1, -1]) arrow(s, u(side * 3.3), v(way * HALF), u(side * 3.3), v(way * half), small);
          else for (const z of [-2.6, -1.3, 0, 1.3, 2.6]) {
            const by = SHIFT * wall(z);
            if (Math.abs(by) > 0.35) arrow(s, u(side * RADIUS), v(z), u(side * (RADIUS + by)), v(z), small);
          }
        }
      });
    });
    const right = 5 * (wide + gap) - gap + apart;
    s.text(right, 20, "Change the charge", { weight: 650, size: 21 });
    CHARGES.forEach(([name, kind], i) => {
      panel(right + i * (wide + gap), name, ([u, v]) => {
        solid([u, v], HALF, null, INK);
        if (kind === "wall") return signs(s, u(-RADIUS), u(RADIUS), v(HALF) + 3, v(-HALF) - 3, { pitch: 17, long: 9 });
        // The section cuts the ring twice.
        const shade = element("radialGradient", { id: "ring" });
        for (const [offset, opacity] of [[0, 1], [0.45, 0.75], [1, 0]]) shade.append(element("stop", { offset, "stop-color": INK, "stop-opacity": opacity }));
        const defs = element("defs");
        defs.append(shade);
        s.root.append(defs);
        for (const side of [1, -1]) s.add("circle", { cx: u(side * 3.3), cy: v(1), r: 1.1 * unit, fill: "url(#ring)" });
      });
    });

    // Everything that can be changed leads to one current.
    const bar = top + high + 74;
    const centre = view.width / 2;
    const [join, hub] = [bar + 28, view.height - 14];
    for (const [from, to] of [[0, right - apart], [right, view.width]]) {
      s.curve([[from, bar], [from, bar + 9], [to, bar + 9], [to, bar]], { stroke: INK });
      s.curve([[(from + to) / 2, bar + 9], [(from + to) / 2, join], [centre, join]], { stroke: INK });
    }
    const dial = hub - join - 22;
    arrow(s, centre, join, centre, hub - dial - 2, { width: 3, head: 11 });
    s.add("path", { d: `M${centre - dial} ${hub}A${dial} ${dial} 0 0 1 ${centre + dial} ${hub}Z`, fill: PANEL, stroke: INK, "stroke-width": 2.6 });
    for (const at of [30, 60, 90, 120, 150]) {
      const [c, d] = [Math.cos((at * Math.PI) / 180), Math.sin((at * Math.PI) / 180)];
      s.line(centre + 0.84 * dial * c, hub - 0.84 * dial * d, centre + 0.98 * dial * c, hub - 0.98 * dial * d, { stroke: INK, "stroke-width": 2 });
    }
    arrow(s, centre, hub, centre + 0.62 * dial, hub - 0.5 * dial, { width: 4, head: 14, colour: SERIES[0] });
    s.add("circle", { cx: centre, cy: hub, r: 5, fill: INK });
    s.text(centre + dial + 18, hub - 14, "current?", { size: 24, weight: 650 });
    return done(s);
  },
};
