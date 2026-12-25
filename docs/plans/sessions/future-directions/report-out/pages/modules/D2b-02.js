// D2b-02, the salt that the water carries: two currents that cancel, put into two chains.

import { INK, MUTED, Sheet } from "./shared/draw.js";
import { ANION, CATION, circuit, current, cut, ion, motion, status, water } from "./shared/pore.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const [x0, x1] = [70, width - 40];
    const middle = (x0 + x1) / 2;
    const slab = [middle - 208, middle + 208];
    const [y0, y1, half] = [30, 288, 98];
    const axis = (y0 + y1) / 2;

    sheet.text(middle, size, "wide pore, 0.1 M and above", { anchor: "middle", weight: 600 });
    cut(sheet, { x: [x0, x1], y: [y0, y1], slab, axis, half, charges: 12 });
    const flow = axis - 62;
    water(sheet, [slab[0] - 60, slab[1] + 26], flow);
    sheet.text(slab[1] + 34, flow + size * 0.36, "water flow", { weight: 600 });

    // The two ions move the same way, and the currents they carry are equal and opposite.
    const lanes = [axis - 20, axis + 18];
    const [left, right] = [slab[0] + 34, middle + 38];
    [1, -1].forEach((sign, i) => {
      ion(sheet, sign, left, lanes[i]);
      motion(sheet, left, lanes[i], 78);
      current(sheet, sign > 0 ? [right, right + 104] : [right + 104, right], lanes[i]);
    });
    const foot = axis + 54;
    sheet.text(left - 14, foot, "bulk salt, carried along", { weight: 600 });
    sheet.lines(right - 4, foot, ["equal and opposite", "currents: they cancel"], { weight: 600 });

    // Each chain takes one of the two currents, and a bracket ties it to that chain's own mouths.
    const at = [slab[0] - 34, middle, slab[1] + 34];
    const rows = [{ y: 350, colour: CATION, name: "Na⁺" }, { y: 410, colour: ANION, name: "Cl⁻" }];
    circuit(sheet, { ends: [x0 + 6, x1 - 6], parts: [[at[0], 72], [at[1], 170], [at[2], 72]], rows, marked: false });
    rows.forEach(({ y }, i) => {
      const side = i ? 1 : -1;
      const [near, far] = [y + side * 13, y + side * 29];
      const along = [middle - 42, middle + 42];
      along.forEach((x, k) => sheet.curve([[x + (k ? 8 : -8), far], [at[2 * k], far], [at[2 * k], near]], { stroke: MUTED, "stroke-width": 1.8 }));
      current(sheet, i ? along.reverse() : along, far);
    });
    sheet.text(middle, rows[1].y + 29 + size * 1.9, "each meets its own mouths: no longer cancel", { anchor: "middle", weight: 600, fill: INK });
    status(sheet, high);
    return sheet.finish(high);
  },
};
