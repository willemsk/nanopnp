// D5a-05, what the consistent model changes, in per cent of ePNP-NS.

import { INK, MUTED, linear, number } from "./shared/draw.js";
import { LOOKS, arrow, done, ion, pore, sheet } from "./shared/kit.js";

/** Draw a little pore, charged and under a bias or uncharged between unequal reservoirs. */
function little(s, x, y, charged) {
  const box = [x, y, 150, 176];
  const { middle, top, bottom } = pore(s, box, { half: 30, top: y + 50, bottom: y + 126, charged, pitch: 19 });
  if (charged) {
    for (const [a, b] of [[-19, 62], [-19, 88], [-19, 114], [19, 74], [19, 102]]) ion(s, middle + a, y + b, "na", 7.5);
    arrow(s, middle, bottom + 26, middle, top - 26, { width: 4 });
    return;
  }
  for (const [a, b] of [[18, 16], [46, 34], [74, 14], [100, 34], [130, 16]]) {
    ion(s, x + a - 7, y + b, "na", 7.5);
    ion(s, x + a + 8, y + b + 2, "cl", 7.5);
  }
  ion(s, x + 105, y + 152, "na", 7.5);
  ion(s, x + 120, y + 154, "cl", 7.5);
  arrow(s, middle, top - 4, middle, bottom + 24, { width: 4 });
}

export default {
  table: "D5a-05",
  size: [820, 560],
  draw(data, state, view) {
    const s = sheet(view);
    const u = linear([-25, 2.4], [196, 812]);
    s.text(196, 20, "change from ePNP-NS, %", { weight: 650, size: 20 });
    for (const t of [-20, -10, 0]) {
      s.line(u(t), 44, u(t), 522, t ? {} : { stroke: INK, "stroke-width": 2.4 });
      s.text(u(t), 550, number(t), { anchor: "middle", fill: MUTED, size: 20 });
    }
    const { colour } = LOOKS.consistent;
    const bar = (y, from, to, words) => {
      s.text(u(0) - 14, y - 11, words, { anchor: "end", weight: 650, size: 20 });
      s.rect(u(Math.min(from, to)), y, Math.abs(u(to) - u(from)), 32, { fill: colour });
    };
    little(s, 0, 88, true);
    s.text(196, 74, "charged pore, equal reservoirs", { weight: 600, size: 20, fill: colour });
    bar(116, -data.current_within, data.current_within, "current: within 0.8%");
    const [least, most] = data.flow_low_salt;
    bar(196, 0, least, "water flow at 0.1 M: −4 to −6%");
    s.rect(u(most), 196, u(least) - u(most), 32, { fill: "#a9d5e0", stroke: colour, "stroke-width": 2, "stroke-dasharray": "5 4" });
    bar(276, 0, data.flow_high_salt, "water flow at 1 M: −12%");
    s.line(0, 340, 812, 340);
    little(s, 0, 356, false);
    s.text(196, 376, "uncharged pore, 1 M against 0.15 M", { weight: 600, size: 20, fill: colour });
    bar(436, 0, data.salt_uncharged, "salt flux: −24%");
    return done(s);
  },
};
