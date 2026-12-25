// D2-01, a cheap model as a sieve in front of the full one.

import { INK, PANEL, Sheet } from "./shared/draw.js";
import { cut, onward, status } from "./shared/pore.js";

/** The candidates: half height of the pore, fixed charges along a wall, and whether it passes. */
const PORES = [
  { half: 7, charges: 3, passes: true },
  { half: 20, charges: 1, passes: false },
  { half: 13, charges: 4, passes: true },
  { half: 5, charges: 1, passes: false },
  { half: 23, charges: 4, passes: true },
  { half: 12, charges: 2, passes: false },
];
const [WIDE, HIGH] = [104, 78];

const small = (sheet, { half, charges }, x, y) =>
  cut(sheet, { x: [x, x + WIDE], y: [y, y + HIGH], slab: [x + 24, x + WIDE - 24], axis: y + HIGH / 2, half, charges, sizes: { wall: 1.6, away: 7, sign: 3.4 } });

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const place = (i) => (i * (width - WIDE)) / (PORES.length - 1);
    sheet.text(0, size, "candidate pores", { weight: 600 });
    const top = size * 1.7;
    PORES.forEach((pore, i) => small(sheet, pore, place(i), top));

    // What the sieve stops leaves beside it, in two columns.
    const right = width - 2 * WIDE - 14 - 30;
    const [y0, y1] = [top + HIGH + 46, top + HIGH + 122];
    const middle = right / 2;
    sheet.curve([[1, y0], [right, y0], [right - 34, y1], [34, y1]], { fill: "#ece7ff" });
    sheet.curve([[1, y0], [34, y1]], { stroke: INK, "stroke-width": 2.6 });
    sheet.curve([[right, y0], [right - 34, y1]], { stroke: INK, "stroke-width": 2.6 });
    sheet.line(34, y1, right - 34, y1, { stroke: INK, "stroke-width": 5, "stroke-dasharray": "13 9" });
    sheet.text(52, (y0 + y1) / 2 + size * 0.4, "cheap 1D model", { weight: 600, size: size * 1.15 });

    const out = PORES.filter((each) => !each.passes);
    sheet.group({ opacity: 0.38 }, () => out.forEach((pore, i) => small(sheet, pore, right + 30 + (i % 2) * (WIDE + 14), y0 - 6 + Math.floor(i / 2) * (HIGH + 14))));
    sheet.text(right + 30 + WIDE + 14, y0 - 6 + HIGH + 14 + size * 2.6, "discarded", { weight: 600 });

    const on = PORES.filter((each) => each.passes);
    const row = y1 + 32;
    const box = row + HIGH + 34;
    // The arrow runs behind the pore in the middle.
    onward(sheet, [[middle, top + HIGH + 14], [middle, box - 4]]);
    on.forEach((pore, i) => small(sheet, pore, middle + (i - 1) * (WIDE + 38) - WIDE / 2, row));
    sheet.rect(1, box, right - 2, high - box - size * 2, { fill: PANEL, stroke: INK, "stroke-width": 2, rx: 6 });
    sheet.text(middle, box + (high - box - size * 2) / 2 + size * 0.42, "full 2D model: seconds to tens of minutes each", { anchor: "middle", weight: 600, size: size * 1.15 });
    status(sheet, high);
    return sheet.finish(high);
  },
};
