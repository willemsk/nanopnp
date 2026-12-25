// D4-01, what molecular dynamics could hand to the full model: the salt's bulk properties.

import { INK, Sheet, wrapped } from "./shared/draw.js";
import { cut, ion, onward, status } from "./shared/pore.js";
import { solution } from "./shared/signs.js";

const WATER = [
  [0.1, 0.12, 0.4], [0.32, 0.09, 2.1], [0.55, 0.13, 5.2], [0.78, 0.08, 1.2], [0.92, 0.22, 3.3], [0.12, 0.36, 4.4], [0.4, 0.3, 0.9], [0.66, 0.34, 2.8], [0.9, 0.46, 0.2],
  [0.09, 0.58, 1.7], [0.3, 0.55, 3.8], [0.52, 0.52, 5.7], [0.74, 0.6, 1.9], [0.14, 0.8, 2.6], [0.36, 0.76, 0.1], [0.56, 0.74, 4.1], [0.9, 0.7, 5.3], [0.08, 0.95, 5.9], [0.28, 0.93, 3.1], [0.5, 0.93, 1.1], [0.7, 0.87, 0.6], [0.9, 0.92, 2.3],
];
const IONS = [[1, 0.24, 0.22], [-1, 0.72, 0.21], [1, 0.8, 0.8], [-1, 0.22, 0.68], [1, 0.52, 0.41], [-1, 0.42, 0.87]];
const LIST = "bulk properties: density, diffusivity, conductivity, cation's share of the current, permittivity";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const side = 196;
    const top = 92;
    solution(sheet, 2, top, side, IONS, { water: WATER, r: 11, deep: 30 });
    const said = (x, y, words, wide, options) => sheet.lines(x, y, wrapped(words, size, wide, { weight: 600 }), { weight: 600, ...options });
    const under = said(2, top + side + size * 1.8, "molecular dynamics: every atom moves", 232);
    said(2, under + size * 0.5, "force field: the rules by which atoms attract and repel", 232);

    const [x0, x1] = [width - 226, width];
    const axis = top + side / 2 - 8;
    cut(sheet, { x: [x0, x1], y: [top - 26, top + side + 10], slab: [x0 + 52, x1 - 52], axis, half: 38, charges: 5 });
    for (const [sign, a, b] of [[1, 22, -44], [-1, 28, 52], [1, 84, -14], [1, 132, 18], [-1, 200, -58], [1, 206, 40]]) ion(sheet, sign, x0 + a, axis + b, 9);
    sheet.text((x0 + x1) / 2, top + side + size * 2.4, "the full model, v1", { anchor: "middle", weight: 600 });

    // The properties pass from the box to the pore, and nothing is known yet of either question.
    const [from, to] = [side + 48, x0 - 12];
    onward(sheet, [[from, axis], [to, axis]]);
    const middle = (from + to) / 2;
    const [head, listed] = LIST.split(": ");
    const parts = listed.split(", ").map((each, i, all) => (i === all.length - 1 ? each : `${each},`));
    const lines = [`${head}:`, ...parts.flatMap((each) => wrapped(each, size, to - from, { weight: 600 }))];
    sheet.lines(middle, axis - size * (0.95 + 1.35 * (lines.length - 1)), lines, { anchor: "middle", weight: 600 });
    sheet.text(middle, axis + size * 3.2, "?", { anchor: "middle", weight: 700, size: size * 2.8, fill: INK });
    said(middle, axis + size * 5.2, "at what cost, and how true?", to - from, { anchor: "middle" });
    status(sheet, high);
    return sheet.finish(high);
  },
};
