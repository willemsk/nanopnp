// D4-02, the pilot: two salt solutions, two force fields and one charged wall, on rented cards.

import { INK, PANEL, Sheet } from "./shared/draw.js";
import { ion, leader, status } from "./shared/pore.js";
import { rented, slab, solution } from "./shared/signs.js";

export const FEW = [[1, 0.3, 0.34], [-1, 0.68, 0.66]];
export const MANY = [[1, 0.14, 0.18], [-1, 0.4, 0.14], [1, 0.66, 0.2], [-1, 0.88, 0.3], [1, 0.24, 0.46], [-1, 0.52, 0.42], [1, 0.8, 0.54], [-1, 0.14, 0.72], [1, 0.42, 0.7], [-1, 0.66, 0.78], [1, 0.88, 0.86], [-1, 0.32, 0.9]];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    rented(sheet, width / 2 - 200, 42, 1.15);
    sheet.text(width / 2 + 66, 42 + size * 0.4, "rented GPUs, unattended", { weight: 600, size: size * 1.2 });

    const side = 158;
    const top = 118;
    const places = [70, 334];
    [["0.1 mol/kg", FEW], ["1 mol/kg", MANY]].forEach(([name, ions], i) => {
      solution(sheet, places[i], top, side, ions, { r: 10 });
      sheet.text(places[i] + side / 2, top + side + size * 1.6, name, { anchor: "middle", weight: 600 });
    });
    // Both force fields serve both solutions, so one bracket spans the pair and holds both tags.
    const [near, far] = [places[0] - 12, places[1] + side + 12];
    const bar = top + side + size * 2.7;
    sheet.curve([[near, bar - 10], [near, bar], [far, bar], [far, bar - 10]], { stroke: INK, "stroke-width": 2 });
    sheet.line((near + far) / 2, bar, (near + far) / 2, bar + 14, { stroke: INK, "stroke-width": 2 });
    const line = bar + 14;
    [["scaled-charge ions", "#ece7ff"], ["whole-charge ions", PANEL]].forEach(([name, fill], i) => {
      const [x, y] = [(near + far) / 2, line + i * size * 2.5];
      sheet.rect(x - 116, y, 232, size * 2.1, { fill, stroke: INK, "stroke-width": 1.6, rx: size });
      sheet.text(x, y + size * 1.42, name, { anchor: "middle", weight: 600 });
    });

    const x = 800;
    const tall = side + 74;
    slab(sheet, x, top - 24, 96, tall, 8, { r: 10, away: 17 });
    sheet.text(x + 48, top + tall - 24 + size * 1.6, "charged wall", { anchor: "middle", weight: 600 });
    const step = tall / 8;
    leader(sheet, x - 14, top - 24 + step * 2.5, x + 78, top - 24 + step * 2.5);
    sheet.text(x - 20, top - 24 + step * 2.5 + size * 0.36, "whole wall charges", { anchor: "end", weight: 600 });
    leader(sheet, x + 96 + 40, top - 24 + step * 4.5, x + 96 + 78, top - 24 + step * 4.5);
    sheet.text(x + 96 + 84, top - 24 + step * 4.5 + size * 0.36, "scaled ions", { weight: 600 });
    for (const [sign, a, b] of [[-1, 60, 1.4], [1, 118, 2.6], [-1, 84, 6.6], [1, 150, 7.3], [-1, 170, 0.8]]) ion(sheet, sign, x + 96 + a, top - 24 + step * b, 10);
    status(sheet, high);
    return sheet.finish(high);
  },
};
