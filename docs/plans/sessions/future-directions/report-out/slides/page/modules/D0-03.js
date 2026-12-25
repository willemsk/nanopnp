// D0-03, the eight spikes as questions, in the wave of the plan that each of them served.

import { FRAME, INK } from "./shared/draw.js";
import { LIQUID, SOLID, arrow, block, card, done, ion, resistor, sheet, signs } from "./shared/kit.js";

/** Draw a small upright pore round a place. */
function little(s, x, y, half, charged = false) {
  s.rect(x - 38, y - 38, 76, 76, { fill: LIQUID });
  for (const way of [1, -1]) {
    s.rect(way > 0 ? x + half : x - 38, y - 24, 38 - half, 48, { fill: SOLID });
    s.curve([[x + way * 38, y - 24], [x + way * half, y - 24], [x + way * half, y + 24], [x + way * 38, y + 24]], { stroke: INK, "stroke-width": 1.6 });
  }
  if (charged) signs(s, x - half, x + half, y - 24, y + 24, { pitch: 16, long: 7 });
}

const PICTURES = {
  3: (s, x, y) => {
    little(s, x, y, 19);
    s.add("circle", { cx: x, cy: y - 4, r: 8, fill: INK });
    arrow(s, x, y + 6, x, y + 32, { width: 3, head: 11 });
  },
  "5a": (s, x, y) => {
    little(s, x, y, 19, true);
    for (const [a, b] of [[-14, -14], [-14, 0], [-14, 14], [14, -7], [14, 8]]) ion(s, x + a * 0.85, y + b, "na", 5.5);
  },
  "5b": (s, x, y) => {
    ion(s, x - 14, y + 4, "na", 13);
    ion(s, x + 14, y - 4, "cl", 13);
    arrow(s, x - 14, y - 12, x - 14, y - 34, { width: 3, head: 11 });
    arrow(s, x + 14, y + 12, x + 14, y + 34, { width: 3, head: 11 });
  },
  "5c": (s, x, y) => {
    ion(s, x - 18, y - 18, "na", 13);
    ion(s, x + 18, y - 18, "cl", 13);
    s.rect(x - 30, y + 6, 24, 24, { fill: INK, rx: 3 });
    s.add("polygon", { points: `${x + 18},${y + 4} ${x + 32},${y + 30} ${x + 4},${y + 30}`, fill: INK });
  },
  1: (s, x, y) => {
    s.rect(x - 38, y - 38, 76, 76, { fill: LIQUID });
    const wall = (z) => 20 - 9 * Math.exp(-((z / 11) ** 2));
    for (const way of [1, -1]) {
      const edge = Array.from({ length: 25 }, (_, k) => [x + way * wall(-24 + 2 * k), y - 24 + 2 * k]);
      s.curve([[x + way * 38, y - 24], ...edge, [x + way * 38, y + 24]], { fill: SOLID, stroke: INK, "stroke-width": 1.6 });
      s.line(x + way * 20, y - 24, x + way * 20, y + 24, { stroke: INK, "stroke-width": 1.4, "stroke-dasharray": "4 3" });
    }
  },
  "2, 2b": (s, x, y) => {
    little(s, x, y, 19);
    for (const [a, b] of [[-36, -24], [-24, 24], [24, 36]]) resistor(s, x, y + a, y + b, { amplitude: b - a > 20 ? 7 : 5, turns: b - a > 20 ? 4 : 1, width: 2.4 });
  },
};
const WAVES = [
  ["First wave: better physics", [["3", "Does the empty pore tell us the force on a molecule in it?"], ["5a", "Can a model come to equilibrium when nothing drives it?"], ["5b", "Can we include the friction between the ions?"], ["5c", "What do further salts and a buffer cost?"]]],
  ["Second wave: designing pores", [["1", "Can one solve show how to reshape a pore?"], ["2, 2b", "Can a simple model discard poor pores?"]]],
  ["Third wave: missing data", [["4", "Can molecular dynamics supply properties that nobody has measured?"]]],
];

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const gap = 22;
    const wide = (view.width - 3 * gap - 18) / 4; // the first wave takes two of the four columns
    const [top, high] = [44, (view.height - 44 - gap) / 2];
    let column = 0;
    WAVES.forEach(([name, spikes], wave) => {
      const x = 9 + column * (wide + gap);
      const columns = wave ? 1 : 2;
      s.rect(x - 9, 0, columns * wide + (columns - 1) * gap + 18, view.height, { fill: FRAME, rx: 8 });
      s.text(x + 1, 28, name, { weight: 650, size: 19 });
      spikes.forEach(([spike, question], i) => {
        const [a, b] = [x + (wave ? 0 : (i % 2) * (wide + gap)), top + (wave ? i : Math.floor(i / 2)) * (high + gap - 9)];
        const tall = wave === 2 ? view.height - top - 9 : high;
        card(s, a, b, wide, tall);
        s.text(a + 16, b + 48, spike, { weight: 700, size: 38 });
        if (wave === 2) s.add("image", { href: "pictures/box-b1.png", x: a + 28, y: b + 74, width: wide - 56, height: ((wide - 56) * 156.2) / 155.6 });
        else PICTURES[spike](s, a + wide - 56, b + 52);
        block(s, a + 16, b + (wave === 2 ? 74 + wide - 56 + 34 : 122), question, wide - 28, { size: 19 });
      });
      column += columns;
    });
    return done(s);
  },
};
