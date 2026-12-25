// D5c-01, the problem of Spike 5c: more kinds of species in the pore, and three questions.

import { INK, PANEL } from "./shared/draw.js";
import { CL, LOOKS, NA, block, card, done, ion, leader, pore, sheet } from "./shared/kit.js";

const SECOND = LOOKS.tied.colour;
const PLACES = {
  na: [[60, 40], [196, 74], [280, 34], [92, 516], [236, 540], [300, 478], [134, 190], [136, 262], [132, 334], [134, 400], [206, 212], [208, 300], [204, 372]],
  cl: [[112, 88], [250, 100], [44, 500], [170, 478], [172, 246]],
  second: [[28, 96], [150, 34], [316, 96], [268, 508], [170, 330], [30, 462]],
  buffer: [[80, 124], [222, 36], [306, 60], [122, 462], [200, 516], [170, 176], [172, 286], [170, 392], [66, 548]],
};
const DRAW = {
  na: (s, x, y) => ion(s, x, y, "na", 12),
  cl: (s, x, y) => ion(s, x, y, "cl", 12),
  second: (s, x, y) => s.add("polygon", { points: `${x},${y - 14} ${x + 14},${y} ${x},${y + 14} ${x - 14},${y}`, fill: SECOND, stroke: PANEL }),
  buffer: (s, x, y) => {
    s.add("circle", { cx: x, cy: y, r: 6.5, fill: PANEL, stroke: INK, "stroke-width": 2.4 });
    s.add("circle", { cx: x + 13, cy: y - 7, r: 3.2, fill: INK });
  },
};
const KEY = [["na", "Na⁺", NA], ["cl", "Cl⁻", CL], ["second", "ion of a second salt", SECOND], ["buffer", "buffer and protons", INK]];
const QUESTIONS = [["What does a further species cost?", 170, 330], ["Are two equations enough for a buffer?", 172, 286], ["What does the consistent model cost?"]];

export default {
  size: [820, 568],
  draw(_, state, view) {
    const s = sheet(view);
    pore(s, [0, 4, 340, 560], { half: 54, top: 150, bottom: 430, pitch: 28 });
    for (const [kind, places] of Object.entries(PLACES)) for (const [x, y] of places) DRAW[kind](s, x, y);
    KEY.forEach(([kind, words], i) => {
      const [x, y] = [392 + (i % 2) * 118, 24 + Math.floor(i / 2) * 36];
      const at = i > 1 ? [392 + (i - 2) * 218, 60] : [x, y];
      DRAW[kind](s, at[0], at[1]);
      s.text(at[0] + 26, at[1] + 6, words, { weight: 600 });
    });
    QUESTIONS.forEach(([words, x, y], i) => {
      const top = 112 + i * 154;
      card(s, 436, top, 384, 124, { stroke: INK, "stroke-width": 2 });
      block(s, 628, top + 58, words, 330, { anchor: "middle", weight: 650, size: 23 });
      if (i < 2) leader(s, 436, top + 62, x + 16, y);
    });
    // The last question is about the equations in the whole pore, not about one species.
    s.rect(112, 146, 116, 288, { fill: "none", stroke: LOOKS.consistent.colour, "stroke-width": 3.4, "stroke-dasharray": "9 6", rx: 6 });
    leader(s, 436, 112 + 2 * 154 + 62, 230, 418, LOOKS.consistent.colour);
    return done(s);
  },
};
