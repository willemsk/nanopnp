// D5a-02, the idea of Spike 5a: one free energy, and three changes of the model that follow from it.

import { EDGE, INK, MUTED } from "./shared/draw.js";
import { LIQUID, LOOKS, SOLID, arrow, block, centred, done, ion, sheet, signs, stream } from "./shared/kit.js";

const CHANGES = [
  ["diffusion follows from the mobility", (s, x, y) => {
    // One ion that wanders, and the same ion that drifts.
    s.curve([[x - 120, y + 26], [x - 98, y - 14], [x - 112, y - 34], [x - 76, y - 22], [x - 84, y + 18], [x - 58, y + 30], [x - 48, y - 6]], { stroke: MUTED, "stroke-width": 2.4, "stroke-dasharray": "3 5" });
    ion(s, x - 44, y - 20, "na", 15);
    s.line(x - 12, y - 6, x + 20, y - 6, { stroke: INK, "stroke-width": 3 });
    s.line(x - 12, y + 6, x + 20, y + 6, { stroke: INK, "stroke-width": 3 });
    ion(s, x + 54, y, "na", 15);
    arrow(s, x + 74, y, x + 126, y, { width: 4 });
  }],
  ["an ion pays to enter a strong field", (s, x, y) => {
    // The field lines crowd at a corner, and the ion climbs a step to get there.
    s.rect(x + 34, y - 4, 96, 46, { fill: SOLID, stroke: INK, "stroke-width": 1.6 });
    for (let i = 0; i < 7; i += 1) {
      const turn = Math.PI * (0.62 + (i * 0.66) / 6);
      s.line(x + 34 + 7 * Math.cos(turn), y - 4 - 7 * Math.sin(turn), x + 34 + 52 * Math.cos(turn), y - 4 - 52 * Math.sin(turn), { stroke: LOOKS.ePNP.colour, "stroke-width": 2 });
    }
    ion(s, x - 112, y + 4, "na", 15);
    arrow(s, x - 92, y + 4, x - 30, y + 2, { width: 4 });
    ion(s, x + 14, y - 20, "na", 15);
  }],
  ["the force on the water comes from the same energy", (s, x, y) => {
    s.rect(x - 130, y - 42, 28, 84, { fill: SOLID });
    s.line(x - 102, y - 42, x - 102, y + 42, { stroke: INK, "stroke-width": 1.8 });
    signs(s, x - 102, null, y - 42, y + 42, { pitch: 20, long: 9 });
    for (const [a, b] of [[-84, -28], [-86, 2], [-84, 30], [-54, -14], [-52, 20]]) ion(s, x + a, y + b, "na", 10);
    for (const a of [-14, 24, 62]) stream(s, x + a, y + 40, y - 40, { width: 22 });
  }],
];

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const { width, height } = view;
    const [left, gap] = [218, 26];
    const wide = (width - left - 104 - 2 * gap) / 3;
    const middle = height / 2;
    // The box stands at the left and opens into three arrows, one above each drawing.
    s.rect(1, middle - 62, left - 2, 124, { fill: "#dff1f6", stroke: LOOKS.consistent.colour, "stroke-width": 3, rx: 10 });
    centred(s, left / 2, middle, ["one free", "energy"], { size: 25, weight: 700 });
    const bar = 16;
    s.curve([[left, middle], [left + 34, middle], [left + 34, bar], [left + 104 + 2 * (wide + gap) + wide / 2, bar]], { stroke: INK, "stroke-width": 3 });
    CHANGES.forEach(([words, draw], i) => {
      const x = left + 104 + i * (wide + gap);
      arrow(s, x + wide / 2, bar, x + wide / 2, 48, { width: 3 });
      const high = height - 52 - 62;
      s.rect(x, 52, wide, high, { fill: LIQUID, stroke: EDGE, rx: 8 });
      draw(s, x + wide / 2, 52 + high / 2);
      block(s, x + wide / 2, height - 34, words, wide + 10, { anchor: "middle", weight: 600 });
    });
    return done(s);
  },
};
