// D2b-07, why a hard threshold loses good pores: a schematic axis, and the 12 best pores.

import { EDGE, FAIL, FRAME, INK, PASS, SERIES } from "./shared/draw.js";
import { arrow, done, sheet } from "./shared/kit.js";

const [MEDIAN, FULL, SIMPLE] = [0.6, 0.655, 0.553]; // places on the schematic axis

export default {
  table: "D2b-07",
  controls: () => [{ key: "at", label: "Threshold", opening: "hard", options: [["hard", "at the median"], ["lower", "at 0.8 of the median"]] }],

  draw(data, { at }, view) {
    const s = sheet(view);
    const { width } = view;
    const place = (share) => 20 + share * (width - 60);
    const line = place(at === "hard" ? MEDIAN : 0.8 * MEDIAN);
    const y = 236;
    // Every pore right of the threshold is kept.
    s.rect(line, 44, width - line, y - 44, { fill: "#e3f1e8" });
    arrow(s, 10, y, width, y, { width: 3 });
    s.text(10, y + 32, "conductance", { size: 20 });
    s.line(line, 38, line, y + 12, { stroke: INK, "stroke-width": 4 });
    s.text(line, y + 34, "threshold", { anchor: "middle", weight: 650, size: 20 });

    const [full, simple] = [place(FULL), place(SIMPLE)];
    s.add("circle", { cx: full, cy: 96, r: 13, fill: INK });
    s.text(full + 26, 103, "by the full model", { size: 20 });
    s.add("circle", { cx: simple, cy: 178, r: 13, fill: SERIES[0] });
    // The label keeps clear of the threshold, on whichever side of it the pore stands.
    if (at === "hard") s.text(simple - 26, 185, "by the simple model", { anchor: "end", size: 20 });
    else s.text(simple + 24, 189, "by the simple model", { size: 20 });
    arrow(s, full - 9, 111, simple + 12, 162, { width: 2.6, head: 12, colour: EDGE });

    const row = data.rows.find((each) => each.range === "above");
    const kept = at === "hard" ? row.kept : row.lower.kept;
    const [top, step] = [334, (width - 60) / row.best];
    s.rect(0, top - 40, width, view.height - top + 40, { fill: FRAME, rx: 8 });
    s.text(20, top - 6, "the 12 best pores with radii of 1 nm and above", { weight: 650, size: 20 });
    for (let i = 0; i < row.best; i += 1) {
      const [x, on] = [30 + (i + 0.5) * step, i < kept];
      s.add("circle", { cx: x, cy: top + 50, r: 22, fill: on ? PASS : "#ffffff", stroke: on ? PASS : FAIL, "stroke-width": 3.5, "stroke-dasharray": on ? "" : "6 4" });
      if (on) s.curve([[x - 9, top + 51], [x - 2, top + 58], [x + 10, top + 42]], { stroke: "#ffffff", "stroke-width": 4 });
      else for (const way of [1, -1]) s.line(x - 8, top + 50 - way * 8, x + 8, top + 50 + way * 8, { stroke: FAIL, "stroke-width": 3.5 });
    }
    s.text(30, top + 110, `${kept} kept`, { weight: 700, size: 23, fill: PASS });
    if (kept < row.best) s.text(30 + row.best * step, top + 110, `${row.best - kept} lost`, { anchor: "end", weight: 700, size: 23, fill: FAIL });
    return done(s);
  },
};
