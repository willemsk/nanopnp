// D5c-06, the way down to no buffer: three amounts that converge and the row of guesses that is cut.
// The numbers are the report's; the axis is not to scale.

import { EDGE, FRAME, INK, PANEL, SERIES, Sheet } from "./shared/draw.js";
import { leader, status } from "./shared/pore.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const strong = { weight: 600 };
    const x0 = 58;
    const zero = high * 0.66;
    const gate = zero + 34;
    const foot = high - size * 2;
    sheet.rect(x0, zero, width - x0, foot - zero, { fill: FRAME });
    sheet.line(x0, 24, x0, foot, { stroke: EDGE, "stroke-width": 1.8 });
    sheet.text(x0 + 10, size * 1.1, "total buffer", strong);
    sheet.line(x0, zero, width, zero, { stroke: INK, "stroke-width": 2.2 });
    sheet.text(x0 - 10, zero + size * 0.36, "zero", { ...strong, anchor: "end" });
    sheet.line(x0, gate, width, gate, { stroke: INK, "stroke-width": 1.8, "stroke-dasharray": "9 6" });
    sheet.text(x0 + 12, gate + size * 1.35, "gate: −10⁻¹² of the salt's concentration", strong);

    // The stairs, each with its tick.
    const long = 208;
    const stairs = [["10 mM", 64], ["1 mM", 132], ["0.1 mM", 200]].map(([name, y], i) => ({ name, y, x: x0 + 26 + i * (long + 22) }));
    stairs.forEach(({ name, y, x }, i) => {
      if (i) sheet.line(x - 22, stairs[i - 1].y, x, y, { stroke: EDGE, "stroke-width": 1.6 });
      sheet.line(x, y, x + long, y, { stroke: SERIES[0], "stroke-width": 6, "stroke-linecap": "round" });
      sheet.text(x + 6, y - size * 0.75, name, { ...strong, size: size * 1.12 });
      sheet.curve([[x + long - 34, y - 21], [x + long - 27, y - 13], [x + long - 13, y - 31]], { stroke: "#1b7043", "stroke-width": 3.4 });
    });
    sheet.text(stairs[1].x + long + 44, stairs[0].y + size * 0.1, "each converges", strong);
    leader(sheet, stairs[1].x + long + 38, stairs[0].y - size * 0.2, stairs[0].x + long + 2, stairs[0].y - 22);
    leader(sheet, stairs[1].x + long + 38, stairs[0].y, stairs[1].x + long - 6, stairs[1].y - 30);
    leader(sheet, stairs[1].x + long + 70, stairs[0].y + size * 0.6, stairs[2].x + long - 20, stairs[2].y - 34);

    // The solver's guesses on the next step, which is cut under the gate.
    const from = stairs[2].x + long;
    // They end at the first one under the gate, where the cross stands on it.
    const end = [width - 150, gate + 38];
    const n = 7;
    for (let i = 1; i <= n; i += 1) {
      const x = from + ((end[0] - from) * i) / n;
      const y = i < n ? stairs[2].y + ((zero - 14 - stairs[2].y) * i) / (n - 1) : end[1];
      sheet.add("circle", { cx: x, cy: y, r: 6, fill: PANEL, stroke: SERIES[1], "stroke-width": 2.2 });
    }
    for (const side of [-1, 1]) sheet.line(end[0] - 11, end[1] - 11 * side, end[0] + 11, end[1] + 11 * side, { stroke: "#b4231a", "stroke-width": 4, "stroke-linecap": "round" });
    sheet.text(from + 34, stairs[2].y - size * 0.75, "next: no buffer", strong);
    sheet.text(end[0] + 22, end[1] + size * 0.36, "the solve stops", strong);
    const said = "one guess: −2.5 × 10⁻⁹ of the salt's concentration";
    sheet.text(end[0] - 26, foot - size * 0.4, said, { ...strong, anchor: "end" });
    leader(sheet, end[0] - 24, foot - size * 0.9, end[0] - 12, end[1] + 13);
    status(sheet, high);
    return sheet.finish(high);
  },
};
