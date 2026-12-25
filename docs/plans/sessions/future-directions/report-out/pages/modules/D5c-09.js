// D5c-09, the consistent model's solver step and the two steps it is held against, each with its limit.

import { FRAME, INK, Sheet, wrapped } from "./shared/draw.js";
import { status } from "./shared/pore.js";
import { bracket, stopwatch } from "./shared/signs.js";

const BLOCKS = ["v1", "v1 with dielectric forces switched on", "consistent model, each term built once"];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const type = size * 1.15;
    const [wide, gap] = [310, (width - 3 * 310) / 2];
    const [top, tall] = [150, 160];
    const middle = (i) => i * (wide + gap) + wide / 2;
    BLOCKS.forEach((name, i) => {
      const x = i * (wide + gap);
      sheet.rect(x + 1, top, wide - 2, tall, { fill: i === 2 ? "#ece7ff" : FRAME, stroke: INK, "stroke-width": 2, rx: 6 });
      stopwatch(sheet, middle(i), top + 52, 24);
      const lines = wrapped(name, type, wide - size * 2, { weight: 600 });
      sheet.lines(middle(i), top + 106, lines, { size: type, weight: 600, anchor: "middle" });
    });
    const over = (i, y, words, shift) => {
      bracket(sheet, middle(i), middle(2) + shift, y, top - y - 6);
      sheet.text((middle(i) + middle(2) + shift) / 2, y - size * 0.6, words, { size: type, weight: 600, anchor: "middle" });
    };
    over(0, 36, "limit: 3 times v1's step", 40);
    over(1, 96, "limit: 1.25 times this step", -40);
    sheet.text(width / 2, top + tall + size * 2.5, "timed on the cylinder and on the protein pore ClyA", { size: type, weight: 600, anchor: "middle" });
    status(sheet, high);
    return sheet.finish(high);
  },
};
