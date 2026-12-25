// D2-01, the problem of Spike 2: many candidate pores, and a sieve in front of the full model.

import { FRAME, INK, MUTED, SERIES } from "./shared/draw.js";
import { LIQUID, SOLID, arrow, block, card, done, sheet, signs } from "./shared/kit.js";

// Each candidate: its place, the half-width of its lumen, its height, and whether its wall is charged.
const FALLING = [[52, 74, 5, 40, 1], [146, 62, 13, 26, 0], [240, 82, 9, 54, 1], [338, 60, 18, 34, 1], [440, 76, 7, 46, 0], [92, 156, 16, 48, 1], [196, 172, 6, 30, 1], [296, 160, 12, 44, 0], [398, 170, 10, 28, 1], [490, 154, 17, 50, 1]];
const PASSED = [[180, 372, 12, 44, 1], [270, 372, 9, 30, 1], [360, 372, 16, 40, 1]];
const ASIDE = [[484, 268, 7, 34, 0], [498, 330, 15, 26, 0], [476, 392, 5, 44, 1]];
const PANEL_WORDS = ["radius 0.5 to 5 nm", "membrane 4 to 12 nm", "NaCl 0.01 to 1 M", "wall charge −0.1\u00a0to\u00a0+0.03\u00a0C/m²"];

function candidate(s, [x, y, half, high, charged], opacity) {
  s.group({ opacity }, () => {
    s.rect(x - 34, y - 32, 68, 64, { fill: LIQUID });
    for (const way of [1, -1]) {
      s.rect(way > 0 ? x + half : x - 34, y - high / 2, 34 - half, high, { fill: SOLID });
      s.curve([[x + way * 34, y - high / 2], [x + way * half, y - high / 2], [x + way * half, y + high / 2], [x + way * 34, y + high / 2]], { stroke: INK, "stroke-width": 1.6 });
    }
    if (charged) signs(s, x - half, x + half, y - high / 2, y + high / 2, { pitch: 13, long: 6 });
  });
}

export default {
  size: [820, 568],
  draw(_, state, view) {
    const s = sheet(view);
    s.text(270, 20, "candidate pores", { anchor: "middle", weight: 650, size: 20 });
    for (const each of FALLING) candidate(s, each);

    // The sieve: a tray with gaps, through which a few fall and off which the others slide.
    const y = 234;
    s.curve([[60, y - 22], [60, y], [432, y]], { stroke: SERIES[0], "stroke-width": 5 });
    for (let x = 84; x < 432; x += 24) s.line(x, y - 5, x, y + 5, { stroke: SERIES[0], "stroke-width": 3 });
    block(s, 30, y + 40, "1D model: less than a millisecond", 330, { weight: 650, size: 20, fill: SERIES[0] });
    s.curve([[432, y], [484, y - 2]], { stroke: SERIES[0], "stroke-width": 5 });
    for (const x of [180, 270, 360]) arrow(s, x, 288, x, 332, { width: 3 });
    for (const each of PASSED) candidate(s, each);
    for (const each of ASIDE) candidate(s, each, 0.42);
    s.text(488, 446, "discarded", { anchor: "middle", weight: 650, size: 20, fill: MUTED });
    arrow(s, 270, 412, 270, 458, { width: 4 });
    card(s, 60, 466, 420, 92, { stroke: INK, "stroke-width": 2 });
    s.text(270, 504, "full model in two dimensions:", { anchor: "middle", weight: 650, size: 20 });
    s.text(270, 534, "seconds to minutes", { anchor: "middle", weight: 650, size: 20 });

    s.rect(572, 40, 248, 300, { fill: FRAME, rx: 8 });
    let at = block(s, 592, 74, "450 pores in the first study", 212, { weight: 650, size: 20 }) + 44;
    for (const words of PANEL_WORDS) at = block(s, 592, at, words, 212) + 40;
    return done(s);
  },
};
