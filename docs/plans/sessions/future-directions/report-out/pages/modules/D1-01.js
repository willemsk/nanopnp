// D1-01, a pore whose wall and charge could change anywhere: each arrow and sign is a parameter.

import { INK, Sheet } from "./shared/draw.js";
import { CATION, current, cut, fixed, leader, status } from "./shared/pore.js";
import { both, meter } from "./shared/signs.js";

const CHARGES = 8;

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const slab = [175, 575];
    const [y0, y1, axis, half] = [2, high - 30, 250, 86];
    cut(sheet, { x: [0, width], y: [y0, y1], slab, axis, half, charges: CHARGES });
    const [wall, foot] = [axis - half, axis + half];
    const step = (slab[1] - slab[0]) / CHARGES;

    // The band along the lower wall: a field that the model computes from the wall's place.
    sheet.rect(slab[0], foot - 30, slab[1] - slab[0], 29, { fill: CATION, opacity: 0.16 });
    sheet.line(slab[0], foot - 30, slab[1], foot - 30, { stroke: CATION, "stroke-width": 1.2, "stroke-dasharray": "3 4" });
    sheet.text((slab[0] + slab[1]) / 2, axis + 28, "distance to the wall, used by the model", { anchor: "middle", weight: 600 });

    // The two kinds of parameter: a move across the wall, and a change of the charge on it.
    for (let i = 1; i < CHARGES; i += 1) both(sheet, slab[0] + i * step, wall - 24, slab[0] + i * step, wall + 24);
    for (let i = 0; i < CHARGES; i += 1) {
      const x = slab[0] + (i + 0.5) * step;
      fixed(sheet, x - 7, wall - 44, i % 2 ? -1 : 1, 5);
      sheet.text(x + 3, wall - 38, "?", { weight: 650 });
    }
    const top = wall - 92;
    sheet.text(slab[0] + 14, top, "move the wall?", { weight: 600 });
    leader(sheet, slab[0] + step - 18, top + 7, slab[0] + step, wall - 28);
    sheet.text(slab[1] - 14, top, "change its charge?", { weight: 600, anchor: "end" });
    leader(sheet, slab[1] - step * 1.5, top + 7, slab[1] - step * 1.5, wall - 54);

    current(sheet, [slab[1] - 70, slab[1] + 44], axis - 14, 5);
    meter(sheet, slab[1] + 78, axis - 14, 30);
    sheet.text(slab[1] + 78, axis + 38, "current", { anchor: "middle", weight: 600 });
    sheet.lines(16, axis - 10, ["20 to 200+", "parameters"], { weight: 650, size: size * 1.35, fill: INK });
    status(sheet, high);
    return sheet.finish(high);
  },
};
