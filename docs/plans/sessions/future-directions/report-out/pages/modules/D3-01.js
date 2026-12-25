// D3-01, an analyte on the pore's axis: one full solve holds one position of it.

import { Sheet } from "./shared/draw.js";
import { analyte, current, cut, force, leader, status } from "./shared/pore.js";
import { meter } from "./shared/signs.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const slab = [205, 545];
    const [y0, y1, axis, half] = [2, high - 74, 214, 92];
    cut(sheet, { x: [0, width], y: [y0, y1], slab, axis, half, charges: 7 });
    const middle = (slab[0] + slab[1]) / 2;
    const r = 34;
    const others = [58, 154, 262, 488, 596, 692];
    sheet.group({ opacity: 0.3 }, () => {
      for (const x of others) analyte(sheet, x, axis, r);
    });
    analyte(sheet, middle, axis, r);
    force(sheet, middle, axis, 66);
    sheet.text(middle, axis - r - size * 0.7, "analyte", { anchor: "middle", weight: 600 });
    sheet.text(middle + 57, axis + size * 1.7, "force", { anchor: "middle", weight: 600 });

    const line = axis + half + 66;
    sheet.text(106, line, "other positions", { anchor: "middle", weight: 600 });
    for (const x of [others[0], others[1]]) leader(sheet, 106, line - size, x, axis + r + 6);

    // The meter reads the pore's ion current above the axis, clear of the faint copies.
    current(sheet, [slab[1] - 78, slab[1] + 40], axis - 62, 5);
    meter(sheet, slab[1] + 74, axis - 62, 28);
    sheet.text(slab[1] + 112, axis - 56, "current", { weight: 600 });
    sheet.text(width / 2, high - 38, "one full solve: one position, one voltage, one charge", { anchor: "middle", weight: 600, size: size * 1.2 });
    status(sheet, high);
    return sheet.finish(high);
  },
};
