// D1-02, the chain from the parameters to a result, which one solve runs along and one adjoint back.

import { INK, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { cut, fixed, leader, onward, status } from "./shared/pore.js";

const BOXES = ["5 shape parameters", "mesh: the grid of the solve", "distance to the wall", "the model's equations", "one result, such as the current"];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;

    // The pore in the upper third, with the ring of fixed charge cut twice by the plane.
    const [x0, x1] = [width / 2 - 200, width / 2 + 200];
    const slab = [width / 2 - 95, width / 2 + 95];
    const [axis, half] = [58, 15];
    cut(sheet, { x: [x0, x1], y: [0, 116], slab, axis, half, charges: 6, sizes: { away: 7, sign: 3.6 } });
    const ring = slab[0] + (slab[1] - slab[0]) * 0.72;
    for (const side of [-1, 1]) for (const [a, b] of [[-11, 0], [11, 0], [0, -9], [0, 9]]) fixed(sheet, ring + a, axis + side * 38 + b, -1, 3.8);
    sheet.text(x1 + 34, axis - 26, "ring of fixed charge", { weight: 600 });
    leader(sheet, x1 + 28, axis - 32, ring + 19, axis - 38);

    const gap = 56;
    const wide = (width - 4 * gap - 2) / 5;
    const [top, tall] = [high - 176, 66];
    const left = (i) => 1 + i * (wide + gap);
    const box = (x, y, w, h, words) => {
      sheet.rect(x, y, w, h, { fill: PANEL, stroke: INK, "stroke-width": 2, rx: 6 });
      const lines = wrapped(words, size, w - size * 1.2, { weight: 600 });
      sheet.lines(x + w / 2, y + h / 2 + size * 0.36 - (lines.length - 1) * size * 0.675, lines, { anchor: "middle", weight: 600 });
    };
    BOXES.forEach((words, i) => box(left(i), top, wide, tall, words));
    for (let i = 0; i < 4; i += 1) onward(sheet, [[left(i) + wide + 5, top + tall / 2], [left(i + 1) - 5, top + tall / 2]]);

    // A charge parameter enters the equations straight.
    const upper = top - 62;
    const end = left(3) - gap / 2 + 14;
    box(left(1) + 40, upper, end - left(1) - 40, 40, "6 charge parameters");
    onward(sheet, [[end + 5, upper + 20], [left(3) + wide / 2, upper + 20], [left(3) + wide / 2, top - 5]]);

    // One solve runs along the chain, and one adjoint solve back, with a branch to the charge.
    const over = upper - 20;
    onward(sheet, [[left(0) + 20, over], [left(4) + wide - 20, over]]);
    sheet.text(left(0) + 20, over - size * 0.6, "one solve", { weight: 600 });
    const under = top + tall + 34;
    onward(sheet, [[left(4) + wide / 2, top + tall + 6], [left(4) + wide / 2, under], [left(0) + wide / 2, under], [left(0) + wide / 2, top + tall + 6]], "9 7");
    onward(sheet, [[left(3) - gap / 2, under], [left(3) - gap / 2, upper + 46]], "9 7");
    sheet.text(width / 2, under + size * 1.7, "one adjoint solve: that result's slope in every parameter", { anchor: "middle", weight: 600 });
    status(sheet, high);
    return sheet.finish(high);
  },
};
