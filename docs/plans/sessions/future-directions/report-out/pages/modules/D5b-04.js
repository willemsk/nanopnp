// D5b-04, the salt flux of each law as a share of v1's, with every bar drawn to scale.

import { EDGE, INK, MUTED, SERIES, Sheet, linear, number, wrapped } from "./shared/draw.js";
import { status } from "./shared/pore.js";

const COLOURS = { v1: "#8f96a5", "diagonal law": SERIES[1], "coupled law": SERIES[0] };
const SAID = {
  v1: () => "v1",
  "diagonal law": (shift) => `diagonal law: ${number(Math.abs(shift), 1)} % lower`,
  "coupled law": () => "coupled law: v1's within\u00a01\u00a0×\u00a010⁻⁴",
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const [x0, x1] = [size * 3.6, width - size];
    const foot = high - size * 3.6;
    const top = size * 6.2;
    const up = linear([0, 100], [foot, top]);
    sheet.text(0, size * 1.1, "salt flux, % of v1's", { weight: 600 });
    sheet.text(width, size * 1.1, "uncharged pore, unequal reservoirs", { anchor: "end" });
    for (const tick of [0, 25, 50, 75, 100]) {
      sheet.line(x0, up(tick), x1, up(tick));
      sheet.text(x0 - 9, up(tick) + size * 0.36, number(tick), { anchor: "end", fill: MUTED });
    }
    const step = (x1 - x0) / data.bars.length;
    const wide = step * 0.56;
    data.bars.forEach(({ model, share, shift }, i) => {
      const middle = x0 + (i + 0.5) * step;
      sheet.rect(middle - wide / 2, up(share), wide, foot - up(share), { fill: COLOURS[model], "data-share": share });
      const lines = wrapped(SAID[model](shift), size, step * 0.92, { weight: 600 });
      sheet.lines(middle, up(share) - size * (0.7 + 1.35 * (lines.length - 1)), lines, { anchor: "middle", weight: 600, halo: "#ffffff" });
    });
    sheet.line(x0, up(100), x1, up(100), { stroke: INK, "stroke-width": 1.4, "stroke-dasharray": "6 5" });
    sheet.line(x0, top - size * 0.4, x0, foot, { stroke: EDGE });
    sheet.line(x0, foot, x1, foot, { stroke: INK, "stroke-width": 1.6 });
    status(sheet, high, "registered");
    return sheet.finish(high);
  },
};
