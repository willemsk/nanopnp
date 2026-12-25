// D4-03, the pilot's four questions with the marks that its brief fixed before any run.

import { INK, LINE, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { status } from "./shared/pore.js";
import { both, rented, slab, solution, stopwatch } from "./shared/signs.js";
import { FEW } from "./D4-02.js";

const ruler = (sheet, x, y, wide) => {
  sheet.rect(x, y, wide, 15, { fill: "#ffe9a8", stroke: INK, "stroke-width": 1.6 });
  for (let i = 1; i < 10; i += 1) sheet.line(x + (i * wide) / 10, y, x + (i * wide) / 10, y + (i % 5 ? 5 : 9), { stroke: INK, "stroke-width": 1.3 });
};
const CARDS = [
  { name: "plumbing", picture: (sheet, x, y) => rented(sheet, x - 82, y, 0.9), under: [] },
  {
    name: "cost",
    picture: (sheet, x, y) => {
      solution(sheet, x - 40, y - 28, 62, FEW, { r: 7 });
      stopwatch(sheet, x + 36, y + 18, 17);
    },
    under: ["cheap: up to 50 T4 GPU hours", "rentable: up to 500", "cluster: above"],
    line: true,
  },
  {
    name: "calibration",
    picture: (sheet, x, y) => {
      solution(sheet, x - 32, y - 34, 56, FEW, { r: 7 });
      ruler(sheet, x - 52, y + 30, 104);
    },
    under: ["density 0.5 %", "diffusivity 10 %", "conductivity 10 %, 15 % in dilute salt"],
  },
  { name: "wall", picture: (sheet, x, y) => slab(sheet, x - 44, y - 40, 52, 80, 4, { r: 8, away: 14 }), under: ["distorts", "does not distort at this charge", "undecided"] },
];

/** Draw the four cards in a row, and hand over the place under each: its card, x, y and width. */
export function cards(sheet, under) {
  const { width, size } = sheet;
  const gap = size * 1.4;
  const wide = (width - 3 * gap) / 4;
  const tall = 156;
  CARDS.forEach((card, i) => {
    const x = i * (wide + gap);
    sheet.rect(x + 1, 1, wide - 2, tall, { fill: PANEL, stroke: INK, "stroke-width": 1.8, rx: 6 });
    card.picture(sheet, x + wide / 2, 58);
    sheet.text(x + wide / 2, tall - size * 0.9, card.name, { anchor: "middle", weight: 650, size: size * 1.2 });
    under(card, x, tall + size * 2, wide);
  });
}

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { size } = sheet;
    const high = view.height;
    cards(sheet, ({ under, line }, x, first, wide) => {
      let y = first;
      // The three classes of the cost lie on one line, from the least to the most.
      if (line) both(sheet, x + size * 0.5, y - size, x + size * 0.5, y + size * 4.5);
      for (const words of under) {
        const left = x + size * (line ? 1.5 : 0.4);
        const lines = wrapped(words, size, x + wide - left, { weight: 600 });
        y = sheet.lines(left, y, lines, { weight: 600 }) + size * 0.75;
        if (!line && words !== under.at(-1)) sheet.line(left, y - size * 1.35, x + wide - size * 0.4, y - size * 1.35, { stroke: LINE });
      }
    });
    status(sheet, high, "registered");
    return sheet.finish(high);
  },
};
