// S2-1, the rank agreement of V3's conductance in each cell.

import { Sheet, hatch, heading } from "./shared/draw.js";
import { grid, key } from "./shared/ranks.js";

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const hatched = hatch(sheet, view.title);
    let y = heading(sheet, "S2-1", "registered, mark M1; the two hatched cells are not scored");
    y = key(sheet, { x: 0, y: y + size, width, hatched, floor: data.floor, unscored: "too close to rank" });
    const left = size * 4.6;
    const cell = Math.min(size * 8, (width - left) / 6);
    sheet.text(0, y + size * 1.4, "NaCl, M");
    // An unscored cell gives no value: only what M1 reads is printed.
    const value = (each) => (each.scored ? each.V3 : null);
    const end = grid(sheet, data.cells, value, { x: left, y: y + size * 2, cell, tall: size * 3, floor: data.floor, hatched });
    sheet.text(left + 3 * cell, end + size * 1.5, "pore radius, nm", { anchor: "middle" });
    return sheet.finish(end + size * 2.1);
  },
};
