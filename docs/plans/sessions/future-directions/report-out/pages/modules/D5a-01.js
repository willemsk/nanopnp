// D5a-01, a pore at zero voltage, and the potential of Na+ along it: flat in balance, not in v1.

import { INK, SERIES, Sheet } from "./shared/draw.js";
import { status } from "./shared/pore.js";
import { atRest } from "./shared/signs.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const slab = [230, 550];
    atRest(sheet, { x: [0, width], y: [58, 238], slab, half: 54, charges: 9 });

    // The strip under the pore, on its horizontal scale. Its height has no scale.
    const top = 238 + size * 2.4;
    sheet.text(0, top, "electrochemical potential of Na⁺", { weight: 600 });
    const [flat, low] = [top + 34, top + 124];
    sheet.line(0, flat, width, flat, { stroke: INK, "stroke-width": 2.4, "stroke-dasharray": "9 6" });
    const fall = (x) => {
      const near = (face) => 1 / (1 + Math.exp((face - x) / 7));
      return flat + 1.5 + (low - flat) * (near(slab[0]) - near(slab[1]));
    };
    sheet.curve(Array.from({ length: 261 }, (_, i) => [i * 3, fall(i * 3)]), { stroke: SERIES[1], "stroke-width": 3.2 });
    sheet.text(width, flat - size * 0.7, "in balance: flat", { anchor: "end", weight: 600 });
    sheet.text(slab[1] + size * 1.2, low, "v1: not flat", { weight: 600, fill: SERIES[1] });

    // The two brackets' ends are the two lines over the middle of the pore.
    const middle = (slab[0] + slab[1]) / 2 - 60;
    sheet.curve([[middle + 8, flat + 5], [middle, flat + 5], [middle, low - 3], [middle + 8, low - 3]], { stroke: INK, "stroke-width": 2, "stroke-linejoin": "miter" });
    sheet.text(middle + size, (flat + low) / 2 + size * 0.4, "spread: 0.32 RT", { weight: 650, size: size * 1.2 });
    sheet.text((slab[0] + slab[1]) / 2, low + size * 2.2, "RT: the thermal energy per mole", { anchor: "middle" });
    status(sheet, high);
    return sheet.finish(high);
  },
};
