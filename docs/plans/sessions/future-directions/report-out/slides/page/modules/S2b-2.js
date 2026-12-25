// S2b-2, first and last row: which model passes with the errors fixed beforehand and as measured.

import { FAIL, INK, MUTED, PASS } from "./shared/draw.js";
import { block, done, sheet } from "./shared/kit.js";

const MODELS = ["Single series", "Corrected ion-specific model"];
const RANGES = ["all pores", "1 nm and above"];
const ROWS = [
  ["Errors fixed beforehand:", "conductance 1%, transport number 0.005"],
  ["Errors measured afterwards, exploratory:", "0.16% and 0.0002"],
];
const REASONS = { M1: "ranks one group wrongly", M4: "loses good pores at the hard threshold" };

export default {
  table: "S2b-2",
  draw(data, state, view) {
    const s = sheet(view);
    const [first, top] = [276, 74];
    const wide = (view.width - first) / 4;
    const high = (view.height - top - 14) / 2;
    MODELS.forEach((name, i) => {
      s.text(first + (2 * i + 1) * wide, 22, name, { anchor: "middle", weight: 650, size: 21 });
      s.line(first + 2 * i * wide + 10, 34, first + (2 * i + 2) * wide - 10, 34, { stroke: INK, "stroke-width": 2 });
      RANGES.forEach((range, k) => s.text(first + (2 * i + k + 0.5) * wide, 60, range, { anchor: "middle", fill: MUTED, size: 19 }));
    });
    [data.rows[0], data.rows.at(-1)].forEach((row, i) => {
      const y = top + i * (high + 8);
      const from = block(s, 14, y + 42, ROWS[i][0], first - 40, { weight: 650, size: 20 });
      block(s, 14, from + 30, ROWS[i][1], first - 40, { size: 19 });
      row.classes.forEach((each, k) => {
        const x = first + k * wide;
        const passes = each.class === "pass";
        const colour = passes ? PASS : FAIL;
        s.rect(x + 5, y + 8, wide - 10, high - 16, { fill: passes ? "#e3f1e8" : "#fbe9e7", stroke: colour, "stroke-width": 1.6, rx: 6 });
        const middle = x + wide / 2;
        const up = y + (passes ? high / 2 + 9 : high / 2 - 26);
        const mark = middle - 58;
        if (passes) s.curve([[mark - 11, up - 9], [mark - 3, up - 1], [mark + 11, up - 18]], { stroke: colour, "stroke-width": 4.5 });
        else for (const way of [1, -1]) s.line(mark - 9, up - 9 - way * 9, mark + 9, up - 9 + way * 9, { stroke: colour, "stroke-width": 4.5 });
        s.text(middle - 36, up, passes ? "passes" : "fails", { weight: 700, size: 27, fill: colour });
        if (!passes) block(s, middle, up + 36, REASONS[each.mark], wide - 26, { anchor: "middle" });
      });
      if (!i) s.rect(1.5, y, view.width - 3, high, { fill: "none", stroke: INK, "stroke-width": 3, rx: 9 });
    });
    return done(s);
  },
};
