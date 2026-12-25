// D3-02, the force and the current read off a pore that holds no analyte.

import { INK, Sheet, hatch } from "./shared/draw.js";
import { analyte, cut, field, fixed, force, leader, status, water } from "./shared/pore.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const slab = [175, 605];
    const [y0, y1, axis, half] = [30, high - 88, 214, 112];
    const middle = (slab[0] + slab[1]) / 2;
    sheet.text(middle, size, "empty pore, solved once", { anchor: "middle", weight: 600 });
    cut(sheet, { x: [0, width], y: [y0, y1], slab, axis, half, charges: 7 });

    // The two fields run along the channel, above and under the outline.
    for (const [y, draw, name] of [[axis - 82, water, "water flow"], [axis + 84, field, "electric field"]]) {
      draw(sheet, [slab[0] - 58, middle - 82], y);
      draw(sheet, [middle + 82, slab[1] + 40], y);
      sheet.text(slab[0] - 66, y + size * 0.36, name, { anchor: "end", weight: 600 });
    }

    // Where the analyte would be: an outline that also bounds the volume it would block.
    const r = 58;
    const lined = hatch(sheet, view.title, "#c3c7d1");
    sheet.add("circle", { cx: middle, cy: axis, r, fill: lined });
    analyte(sheet, middle, axis, r, { absent: true });
    sheet.group({ opacity: 0.55 }, () => {
      for (const [x, y] of [[-20, -34], [18, -36], [2, 36]]) fixed(sheet, middle + x, axis + y);
    });
    force(sheet, middle, axis, 104);
    force(sheet, middle, axis, -104);
    sheet.lines(middle + 112, axis - 8, ["flow's part:", "the water drags it"], { weight: 600 });
    sheet.lines(middle - 112, axis - 8, ["charge's part:", "the field pulls its charge"], { weight: 600, anchor: "end" });

    const top = y0 + size * 1.5;
    sheet.text(middle, top, "where a negative analyte would be", { anchor: "middle", weight: 600 });
    // Beside the middle charge, because a line through a minus reads as a plus.
    leader(sheet, middle + 30, top + 6, middle + 30, axis - Math.sqrt(r * r - 30 * 30) - 3);
    const foot = y1 + size * 1.7;
    leader(sheet, middle + 16, axis + r - 12, middle + 16, foot - size);
    sheet.text(middle, foot, "blocked volume", { anchor: "middle", weight: 600 });
    sheet.text(middle, foot + size * 1.5, "× 3/2: the field bends round it", { anchor: "middle", weight: 600, fill: INK });
    status(sheet, high);
    return sheet.finish(high);
  },
};
