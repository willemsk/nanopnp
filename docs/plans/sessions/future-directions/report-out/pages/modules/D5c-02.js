// D5c-02, one solver step timed with two kinds of added species, and the limit set for each kind.

import { INK, Sheet } from "./shared/draw.js";
import { cut, dot, further, ion, status } from "./shared/pore.js";
import { stopwatch } from "./shared/signs.js";

const PAIR = [[1, -92, -14], [-1, -46, 14], [1, 22, -16], [-1, 88, 12]];
const KINDS = [
  { name: "two ions" },
  { name: "tracers: dilute, ignored by the corrections", limit: "limit with one: 1.4, with two: 1.8", draw: (sheet, x, y) => [[-12, 8], [54, -8]].forEach(([a, b]) => dot(sheet, x + a, y + b)) },
  { name: "further ions: read by the corrections", limit: "limit with one: 1.8, with two: 2.6", draw: (sheet, x, y) => [[1, -14, 6], [-1, 55, -8]].forEach(([sign, a, b]) => further(sheet, sign, x + a, y + b)) },
];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const step = width / 3;
    const said = "time of one solver step";
    const type = size * 1.12;
    const long = 60 + sheet.measure(said, { size: type, weight: 600 });
    stopwatch(sheet, width / 2 - long / 2 + 22, 44, 26);
    sheet.text(width / 2 - long / 2 + 60, 44 + type * 0.36, said, { size: type, weight: 600 });

    const [top, tall] = [94, 146];
    const axis = top + tall / 2;
    // A bracket over the row: the same step is timed for each pore.
    KINDS.forEach(({ name, limit, draw }, i) => {
      const middle = (i + 0.5) * step;
      cut(sheet, { x: [middle - 176, middle + 176], y: [top, top + tall], slab: [middle - 128, middle + 128], axis, half: 38, charges: 8 });
      for (const [sign, a, b] of PAIR) ion(sheet, sign, middle + a, axis + b);
      draw?.(sheet, middle, axis);
      sheet.text(middle, top + tall + size * 1.7, name, { anchor: "middle", weight: 600 });
      if (!limit) return;
      const y = top + tall + size * 3.5;
      sheet.line(middle - 140, y, middle + 140, y, { stroke: INK, "stroke-width": 2.4 });
      sheet.text(middle, y + size * 1.6, limit, { anchor: "middle", weight: 600 });
    });
    sheet.text(width * (2 / 3), top + tall + size * 7, "times the two-ion step, direct solver", { anchor: "middle", weight: 600 });
    status(sheet, high);
    return sheet.finish(high);
  },
};
