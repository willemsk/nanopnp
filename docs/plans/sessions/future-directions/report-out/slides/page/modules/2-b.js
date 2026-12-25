// 2-b, three circuits over one pore, with the resistance of its mouths and its lumen to one scale.

import { EDGE, INK, MUTED, PANEL } from "./shared/draw.js";
import { FLOW, LIQUID, NA, TEAL, card, done, leader, sheet, tag } from "./shared/kit.js";
import { circuit } from "./shared/circuit.js";

// In gigaohm, both mouths together and the lumen, on the path that carries the current; from
// paper/scripts/screening_figures.py, which computes them at the commit of Spike 2b.
const MODELS = [
  ["original", "Original model", 10.736, 0.357, "0.09 nS"],
  ["series", "Single series", 4.214, 0.357, "0.22 nS"],
  ["corrected", "Corrected ion-specific model", 5.022, 0.473, "0.19 nS"],
];

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const [gap, last] = [28, 206];
    const wide = (view.width - last - 3 * gap) / 3;
    const high = view.height - 160;
    const unit = wide / 11.4;
    MODELS.forEach(([kind, title, mouths, lumen, conducts], i) => {
      const x = i * (wide + gap);
      s.text(x, 20, title, { weight: 650, size: 20 });
      const { middle, bottom, heights } = circuit(s, [x, 34, wide, high], kind);
      if (!i) {
        for (const [name, [a, b]] of [["mouth", heights[0]], ["lumen", heights[1]], ["mouth", heights[2]]]) s.text(middle, (a + b) / 2 + 6, name, { anchor: "middle", halo: LIQUID });
      }
      if (kind === "corrected") {
        ["carried by", "the water"].forEach((line, k) => tag(s, x + wide - 7, bottom + 28 + 22 * k, line, { anchor: "end", fill: TEAL, size: 17, opacity: 0.92 }));
        leader(s, x + wide - 90, bottom + 34, middle + 3, bottom + 44, FLOW);
      }
      const y = 34 + high + 36;
      const colour = kind === "series" ? INK : NA;
      s.text(x, y - 9, kind === "series" ? "resistance to both ions" : "resistance to Na⁺");
      let at = x;
      for (const [part, long] of [["mouth", mouths / 2], ["lumen", lumen], ["mouth", mouths / 2]]) {
        s.rect(at, y, long * unit, 26, { fill: part === "lumen" ? PANEL : colour, stroke: colour, "stroke-width": 1.6 });
        at += long * unit;
      }
      s.text(x, y + 62, conducts, { size: 28, weight: 700 });
      if (!i) {
        // The two parts are named once, under the longest bar.
        s.text(x + (mouths / 4) * unit, y + 19, "mouth", { anchor: "middle", fill: PANEL, weight: 650 });
        s.text(x + (mouths * 0.75 + lumen) * unit, y + 19, "mouth", { anchor: "middle", fill: PANEL, weight: 650 });
        const place = x + (mouths / 2 + lumen / 2) * unit;
        s.line(place, y + 28, place, y + 40, { stroke: EDGE });
        s.text(place, y + 56, "lumen", { anchor: "middle" });
      }
    });
    const x = view.width - last;
    card(s, x, 34 + high / 2 - 62, last, 124, { stroke: INK, "stroke-width": 2 });
    s.text(x + last / 2, 34 + high / 2 - 18, "Full model:", { anchor: "middle", size: 21, weight: 650 });
    s.text(x + last / 2, 34 + high / 2 + 30, "0.22 nS", { anchor: "middle", size: 32, weight: 700 });
    s.lines(x, 34 + high + 56, ["radius 1 nm,", "thickness 6 nm,", "−0.1 C/m², 0.01 M"], { fill: MUTED });
    return done(s);
  },
};
