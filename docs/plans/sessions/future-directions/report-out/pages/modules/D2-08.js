// D2-08, the model as registered beside the variant that the check tried afterwards.

import { EDGE, INK, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { ANION, CATION, chain, ion, status } from "./shared/pore.js";

const GROUPS = ["all pores", "median group", "lowest group"];

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const wide = width * 0.485;
    const tall = high - size * 1.9;
    const name = size * 1.2;
    const table = tall - size * 7.6;

    const half = (x, words, dash, circuits, numbers) => {
      sheet.rect(x + 1, 1, wide - 2, tall - 2, { fill: PANEL, stroke: INK, "stroke-width": 2, "stroke-dasharray": dash, rx: 6 });
      sheet.lines(x + size * 1.3, size * 2, wrapped(words, name, wide - size * 2.6, { weight: 650 }), { size: name, weight: 650 });
      const [from, to] = [x + size * 4.4, x + wide - size * 2.6];
      const parts = [0.16, 0.5, 0.84].map((k, i) => [from + k * (to - from), i === 1 ? 140 : 72]);
      for (const { y, colour, ions } of circuits) {
        chain(sheet, [from, to], y, parts, colour);
        ions.forEach((sign, i) => ion(sheet, sign, from - size * 1.1, y + (i - (ions.length - 1) / 2) * 26, 10));
      }
      if (circuits.length > 1) for (const end of [from, to]) sheet.line(end, circuits[0].y - 1.3, end, circuits[1].y + 1.3, { stroke: INK, "stroke-width": 2.6 });

      // The ranking test: a column for each group, its score and, under it, its limit.
      const [left, right] = [x + size * 1.3, x + wide - size * 1.3];
      const column = (i) => left + size * 4 + ((i + 0.5) * (right - left - size * 4)) / GROUPS.length;
      GROUPS.forEach((group, i) => sheet.text(column(i), table + size, group, { anchor: "middle", weight: 600 }));
      sheet.line(left, table + size * 1.8, right, table + size * 1.8, { stroke: EDGE });
      numbers.forEach((each, i) => sheet.text(column(i), table + size * 4, each, { anchor: "middle", size: size * 1.75, weight: 650 }));
      sheet.line(left, table + size * 4.9, right, table + size * 4.9);
      sheet.text(left, table + size * 6.3, "limit");
      data.limits.forEach((each, i) => sheet.text(column(i), table + size * 6.3, each, { anchor: "middle" }));
    };
    const centre = (size * 2.6 + table) / 2;
    half(0, "as registered: a chain for each ion", "", [{ y: centre - 28, colour: CATION, ions: [1] }, { y: centre + 28, colour: ANION, ions: [-1] }], data.registered);
    half(width - wide, "exploratory: one chain for the total current", "9 6", [{ y: centre, colour: INK, ions: [1, -1] }], data.exploratory);
    status(sheet, high);
    return sheet.finish(high);
  },
};
