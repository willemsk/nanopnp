// D0-01, what nanopnp computes: a charged pore between two reservoirs under a voltage, and the results.

import { INK } from "./shared/draw.js";
import { arrow, block, card, done, ion, pore, sheet, stream } from "./shared/kit.js";

// The places of the ions are only drawn; in the lumen the cations keep to the charged wall.
const FREE = {
  na: [[92, 78], [206, 36], [400, 104], [470, 52], [92, 486], [206, 536], [410, 462], [462, 522]],
  cl: [[140, 118], [330, 104], [448, 118], [80, 130], [150, 462], [330, 462], [270, 532], [470, 452]],
};
const HELD = [[200, 192], [202, 240], [199, 288], [201, 336], [203, 384], [372, 176], [370, 224], [373, 272], [371, 320], [372, 368]];
const RESULTS = [
  ["current", "", (s, x, y) => arrow(s, x, y + 32, x, y - 32, { width: 6 })],
  ["transport number:", "the share that Na⁺ carries", (s, x, y) => { ion(s, x, y - 18, "na", 18); ion(s, x, y + 23, "cl", 13); }],
  ["electro-osmotic flow:", "the water that the field sets in motion", (s, x, y) => stream(s, x, y + 34, y - 34)],
];

export default {
  size: [820, 568],
  draw(_, state, view) {
    const s = sheet(view);
    pore(s, [56, 4, 460, 560], { half: 104, top: 150, bottom: 418, pitch: 30 });
    for (const [kind, places] of Object.entries(FREE)) for (const [x, y] of places) ion(s, x, y, kind);
    for (const [x, y] of HELD) ion(s, x, y, "na");
    // One ion of each kind shows which way the field pulls it.
    ion(s, 234, 322, "na", 15);
    arrow(s, 234, 302, 234, 262, { width: 3.4 });
    ion(s, 338, 236, "cl", 15);
    arrow(s, 338, 256, 338, 296, { width: 3.4 });
    stream(s, 268, 412, 72, { width: 24 });
    arrow(s, 303, 412, 303, 66, { width: 7 });
    s.text(252, 98, "water flow", { anchor: "end", weight: 600 });
    s.text(319, 80, "electric current", { weight: 600 });
    s.text(70, 32, "reservoir");
    s.text(504, 552, "reservoir", { anchor: "end" });
    s.text(112, 290, "membrane", { anchor: "middle" });
    s.text(286, 440, "pore", { anchor: "middle", weight: 600 });
    s.text(456, 278, "charged", { anchor: "middle" });
    s.text(456, 302, "wall", { anchor: "middle" });

    // The electrodes and the source stand outside the electrolyte, the positive side at the bottom.
    s.curve([[80, 44], [16, 44], [16, 276]], { stroke: INK });
    s.curve([[80, 524], [16, 524], [16, 290]], { stroke: INK });
    for (const y of [44, 524]) s.line(80, y, 108, y, { stroke: INK, "stroke-width": 7 });
    s.line(7, 276, 25, 276, { stroke: INK, "stroke-width": 5 });
    s.line(1, 290, 31, 290, { stroke: INK, "stroke-width": 3 });
    s.text(42, 186, "voltage", { weight: 600, anchor: "middle", rotate: -90 });
    s.text(22, 268, "−", { size: 20 });
    s.text(22, 312, "+", { size: 20 });

    s.text(534, 26, "What the program returns", { weight: 650, size: 20 });
    RESULTS.forEach(([name, words, draw], i) => {
      const y = 48 + i * 176;
      card(s, 534, y, 284, 158);
      draw(s, 572, y + 79);
      s.text(612, y + (words ? 48 : 86), name, { weight: 650 });
      if (words) block(s, 612, y + 76, words, 196);
    });
    return done(s);
  },
};
