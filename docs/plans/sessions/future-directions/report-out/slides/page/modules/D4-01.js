// D4-01, the problem of Spike 4: whether a box of atoms can supply the numbers that ePNP-NS needs.

import { INK } from "./shared/draw.js";
import { LIQUID, arrow, done, ion, pore, sheet } from "./shared/kit.js";

const PROPERTIES = ["how fast each ion moves", "conductivity", "transport number", "permittivity: how well water screens a charge"];
const HELD = [[-1, 0.15], [-1, 0.42], [-1, 0.7], [1, 0.28], [1, 0.56], [1, 0.84]];

export default {
  size: [1184, 400],
  draw(_, state, view) {
    const s = sheet(view);
    s.add("image", { href: "pictures/box-b1.png", x: 0, y: 8, width: 344, height: (344 * 156.2) / 155.6 });
    s.text(172, 388, "simulated atom by atom", { anchor: "middle", weight: 650, size: 21 });

    // The properties stand on the arrow, and the question over it.
    const [a, b, y] = [368, 846, 226];
    s.add("path", { d: `M${a} ${y - 100}H${b - 74}V${y - 136}L${b} ${y}L${b - 74} ${y + 136}V${y + 100}H${a}Z`, fill: LIQUID, stroke: INK, "stroke-width": 2, "stroke-linejoin": "round" });
    PROPERTIES.forEach((words, i) => s.text(a + 20, y - 54 + i * 42, words, { size: i === 3 ? 18.6 : 20 }));
    s.text((a + b) / 2, 40, "?", { anchor: "middle", size: 44, weight: 700 });
    s.text((a + b) / 2, 74, "at what cost, and how accurate?", { anchor: "middle", weight: 650, size: 21 });

    const box = [872, 10, 312, 342];
    const { middle, top, bottom } = pore(s, box, { half: 62, top: 96, bottom: 266, pitch: 24 });
    for (const [side, share] of HELD) ion(s, middle + side * 44, top + share * (bottom - top), "na", 11);
    ion(s, middle + 4, 210, "cl", 11);
    for (const [x, h, kind] of [[900, 46, "na"], [956, 68, "cl"], [1100, 40, "cl"], [1154, 70, "na"], [906, 312, "cl"], [966, 330, "na"], [1096, 324, "na"], [1150, 300, "cl"]]) ion(s, x, h, kind, 11);
    arrow(s, middle, 160, middle, 60, { width: 5 });
    s.text(middle, 388, "ePNP-NS", { anchor: "middle", weight: 650, size: 21 });
    return done(s);
  },
};
