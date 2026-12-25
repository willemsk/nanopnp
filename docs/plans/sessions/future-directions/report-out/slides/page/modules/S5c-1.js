// S5c-1, on the working mesh with the direct solver: the time of a step, with each limit.

import { FAIL, INK, MUTED, SERIES, linear, number } from "./shared/draw.js";
import { LOOKS, done, sheet, tag } from "./shared/kit.js";

const BARS = [["A3", "one dilute species: 1.24"], ["A4", "two dilute species: 1.49"], ["A3m", "one ion of a second salt: 1.51"], ["A4m", "two ions of a second salt: 2.33"]];
const mine = (each) => each.mesh === "working";

export default {
  table: "S5c-1",
  draw(data, state, view) {
    const s = sheet(view);
    const { width, height } = view;
    const u = linear([0, 3.25], [2, width - 4]);
    s.text(0, 20, "time of a step over that of ePNP-NS with two ions", { weight: 650, size: 20 });
    const rows = BARS.map(([entry, words]) => [words, data.species.find((each) => mine(each) && each.solver === "umfpack" && each.entry === entry), LOOKS.tied.colour]);
    rows.push(["consistent model: 2.70", data.consistent.find((each) => mine(each) && each.over === "A"), LOOKS.consistent.colour]);
    const [top, foot] = [40, height - 40];
    const step = (foot - top - 22) / rows.length;
    for (const t of [0, 1, 2, 3]) {
      s.line(u(t), top, u(t), foot, t === 1 ? { stroke: INK, "stroke-width": 2 } : {});
      s.text(u(t), foot + 28, number(t), { anchor: t ? "middle" : "start", fill: MUTED, size: 20 });
    }
    rows.forEach(([words, { ratio, bound }, colour], i) => {
      const y = top + i * step + (i === 4 ? 22 : 0);
      const high = step - 44;
      tag(s, 4, y + 26, words, { weight: 650, size: 20, opacity: 1 });
      s.rect(u(0), y + 36, u(ratio) - u(0), high, { fill: colour });
      s.line(u(bound), y + 28, u(bound), y + 44 + high, { stroke: FAIL, "stroke-width": 4 });
      if (i === 0 || i === 4) s.text(u(bound) + (i ? -10 : 12), i ? y + 24 : y + 36 + high / 2 + 7, "our limit", { weight: 650, fill: FAIL, anchor: i ? "end" : "start" });
    });
    s.line(0, top + 4 * step + 10, width, top + 4 * step + 10, { stroke: SERIES[1], "stroke-dasharray": "3 5" });
    return done(s);
  },
};
