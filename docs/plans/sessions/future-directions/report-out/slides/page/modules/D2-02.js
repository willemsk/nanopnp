// D2-02, the idea of Spike 2: a pore as three resistances in a row, on a path for each ion.

import { INK, MUTED } from "./shared/draw.js";
import { CL, NA, TYPE, arrow, done, ion, pore, resistor, sheet } from "./shared/kit.js";

const HELD = [[-1, 0.12], [-1, 0.37], [-1, 0.62], [-1, 0.87], [1, 0.22], [1, 0.5], [1, 0.78]];

export default {
  size: [640, 440],
  draw(_, state, view) {
    const s = sheet(view);
    const [top, bottom] = [134, 306];
    const { middle, right } = pore(s, [0, 2, 330, 436], { half: 62, top, bottom, pitch: 25 });
    for (const [side, share] of HELD) ion(s, middle + side * 44, top + share * (bottom - top), "na", 11);
    // The current converges into the mouth, crosses the lumen and spreads again.
    for (const [far, near] of [[-112, -20], [0, 0], [112, 20]]) {
      s.curve([[middle + far, 430], [middle + far * 0.62, 372], [middle + near, bottom - 4], [middle + near, top + 4], [middle + far * 0.62, 68]], { stroke: MUTED, "stroke-width": 2, "stroke-dasharray": "2 6" });
      arrow(s, middle + far * 0.62, 68, middle + far * 0.9, 24, { colour: MUTED, width: 2.4, head: 11 });
    }
    const parts = [["mouth", 22, top], ["lumen", top, bottom], ["mouth", bottom, 418]];
    for (const y of [top, bottom]) s.line(right, y, 566, y, { stroke: INK, "stroke-dasharray": "4 5" });
    for (const [name, a, b] of parts) s.text(640, (a + b) / 2 + 7, name, { anchor: "end", size: 21, weight: 650 });
    for (const [x, colour, name] of [[404, NA, "Na⁺"], [502, CL, "Cl⁻"]]) {
      for (const [, a, b] of parts) resistor(s, x, a, b, { colour, amplitude: 13, turns: 4, width: 4 });
      for (const y of [22, top, bottom, 418]) s.add("circle", { cx: x, cy: y, r: 5.5, fill: colour });
      s.text(x + 16, 34, name, { weight: 700, fill: colour, size: TYPE + 2 });
    }
    return done(s);
  },
};
