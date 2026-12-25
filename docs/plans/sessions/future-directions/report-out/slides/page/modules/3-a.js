// 3-a, the problem of Spike 3: the positions and the sizes of a sphere, and each is a solve.

import { INK, PANEL } from "./shared/draw.js";
import { BODY, done, pore, sheet, span, tag } from "./shared/kit.js";

const [RADIUS, HALF] = [4.5, 6.5]; // nm
const POSITIONS = [-14, -10, -7.5, -6.5, -5.5, -4, -2, 0, 2, 4, 5.5, 6.5, 7.5, 10, 14];
const SIZES = [0.1, 0.2, 0.3, 0.5, 0.7];

export default {
  size: [820, 568],
  draw(_, state, view) {
    const s = sheet(view);
    const unit = 17.4;
    const zero = 284;
    const { middle, right } = pore(s, [0, 2, 330, 564], { half: RADIUS * unit, top: zero - HALF * unit, bottom: zero + HALF * unit, charged: false });
    s.line(middle, 2, middle, 566, { stroke: INK, "stroke-width": 1.2, "stroke-dasharray": "10 4 3 4" });
    for (const z of POSITIONS) s.add("circle", { cx: middle, cy: zero - z * unit, r: 0.3 * RADIUS * unit, fill: BODY, "fill-opacity": 0.14, stroke: INK, "stroke-width": 1.3, "stroke-dasharray": "3 3" });
    s.add("circle", { cx: middle, cy: zero - 2 * unit, r: 0.3 * RADIUS * unit, fill: BODY, stroke: INK, "stroke-width": 2.4 });
    for (const z of POSITIONS) s.add("circle", { cx: middle, cy: zero - z * unit, r: 4.6, fill: INK });
    s.text(middle + 34, 40, "15 positions", { weight: 650, size: 20 });
    span(s, 26, zero - HALF * unit, 26, zero + HALF * unit);
    s.text(54, zero, "membrane, 13 nm", { anchor: "middle", rotate: -90 });
    const at = zero + 4.8 * unit;
    span(s, middle, at, right, at);
    tag(s, middle + (RADIUS * unit) / 2, at - 11, "radius", { anchor: "middle", size: 17 });
    tag(s, middle + (RADIUS * unit) / 2, at + 24, "4.5 nm", { anchor: "middle", size: 17 });

    // The five sizes, each in a piece of the lumen, three above and two below.
    const small = 12.4;
    s.lines(376, 24, ["5 sizes: radius of the sphere", "over that of the pore"], { weight: 650, size: 20 });
    SIZES.forEach((ratio, i) => {
      const x = 376 + (i % 3) * 152;
      const y = 74 + Math.floor(i / 3) * 252;
      const box = [x, y, 140, 196];
      const place = pore(s, box, { half: RADIUS * small, top: y - 1, bottom: y + 197, charged: false, frame: false });
      s.rect(x, y - 3, 140, 3, { fill: PANEL });
      s.rect(x, y + 196, 140, 4, { fill: PANEL });
      s.add("circle", { cx: place.middle, cy: y + 98, r: ratio * RADIUS * small, fill: BODY, stroke: INK, "stroke-width": 1.8 });
      s.text(place.middle, y + 224, String(ratio), { anchor: "middle", weight: 650, size: 21 });
    });
    return done(s);
  },
};
