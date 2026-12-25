// D5b-04, the salt flux of the three models through an uncharged pore between unequal reservoirs.

import { INK, MUTED, linear, number } from "./shared/draw.js";
import { LOOKS, arrow, done, ion, pore, sheet } from "./shared/kit.js";

const MODELS = [["ePNP", "ePNP-NS"], ["consistent", "consistent model: −21.9%"], ["coupled", "coupled-flux model: the same within 0.01%"]];
const DENSE = [[34, 78], [80, 44], [128, 88], [176, 40], [222, 86], [268, 50], [58, 122], [250, 126]];
const THIN = [[70, 508], [232, 484]];

export default {
  table: "D5b-04",
  size: [820, 560],
  draw(data, state, view) {
    const s = sheet(view);
    const { middle } = pore(s, [0, 2, 300, 526], { half: 46, top: 156, bottom: 372, charged: false });
    for (const [x, y] of [...DENSE, ...THIN]) {
      ion(s, x - 9, y, "na", 10);
      ion(s, x + 11, y + 4, "cl", 10);
    }
    for (const y of [186, 340]) {
      ion(s, middle - 12, y, "na", 10);
      ion(s, middle + 12, y, "cl", 10);
    }
    arrow(s, middle, 214, middle, 318, { width: 6 });
    s.text(12, 26, "1 M", { weight: 700, size: 22 });
    s.text(12, 440, "0.15 M", { weight: 700, size: 22 });
    s.text(middle, 554, "no current flows", { anchor: "middle", weight: 600, size: 20 });

    const u = linear([0, 104], [344, 816]);
    s.text(344, 22, "salt flux, % of ePNP-NS", { weight: 650, size: 20 });
    for (const t of [0, 50, 100]) {
      s.line(u(t), 40, u(t), 520, t === 100 ? { stroke: INK, "stroke-dasharray": "6 5", "stroke-width": 1.8 } : {});
      s.text(u(t), 546, number(t), { anchor: "middle", fill: MUTED, size: 20 });
    }
    data.bars.forEach(({ share }, i) => {
      const y = 100 + i * 156;
      const [look, words] = MODELS[i];
      s.text(344, y - 12, words, { weight: 650, size: 20 });
      s.rect(344, y, u(share) - 344, 62, { fill: LOOKS[look].colour });
    });
    s.line(344, 40, 344, 520, { stroke: INK, "stroke-width": 2 });
    return done(s);
  },
};
