// D2b-03, the repair W1: one chain of three resistors for both ions together.

import { INK, Sheet } from "./shared/draw.js";
import { circuit, cut, mouths, parted, status } from "./shared/pore.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    // The pore stands as on D2-02, from which this drawing differs by its one chain.
    const [x0, x1] = [70, width - 40];
    const middle = (x0 + x1) / 2;
    const slab = [middle - 165, middle + 165];
    const [y0, y1, half] = [20, 188, 44];
    const axis = (y0 + y1) / 2;
    cut(sheet, { x: [x0, x1], y: [y0, y1], slab, axis, half, charges: 10 });
    parted(sheet, slab, axis);

    const y = 256;
    circuit(sheet, { ends: [x0 + 6, x1 - 6], parts: [[slab[0] - 34, 72], [middle, 170], [slab[1] + 34, 72]], rows: [{ y, colour: INK }] });
    sheet.text(middle, y + size * 2, "both ions together", { anchor: "middle", weight: 600 });
    mouths(sheet, middle, y + size * 4.4, "bulk electrolyte");
    sheet.text(middle, y + size * 7.6, "W1", { anchor: "middle", weight: 650, size: size * 1.6 });
    status(sheet, high);
    return sheet.finish(high);
  },
};
