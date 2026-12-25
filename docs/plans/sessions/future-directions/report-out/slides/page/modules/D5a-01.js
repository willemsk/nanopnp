// D5a-01, the problem of Spike 5a: at rest an ion costs the same everywhere, but not in ePNP-NS.

import { FRAME, INK } from "./shared/draw.js";
import { LOOKS, TEAL, block, done, ion, pore, sheet } from "./shared/kit.js";

const HELD = [[-1, 0.1], [-1, 0.32], [-1, 0.54], [-1, 0.76], [-1, 0.95], [1, 0.2], [1, 0.43], [1, 0.65], [1, 0.87]];
const FREE = [[52, 52, "na"], [120, 92, "cl"], [330, 40, "na"], [284, 104, "cl"], [60, 524, "cl"], [130, 470, "na"], [322, 530, "cl"], [290, 472, "na"]];

export default {
  size: [820, 568],
  draw(_, state, view) {
    const s = sheet(view);
    const [top, bottom] = [150, 418];
    const { middle } = pore(s, [0, 4, 376, 560], { half: 74, top, bottom, pitch: 30 });
    for (const [side, share] of HELD) ion(s, middle + side * 55, top + share * (bottom - top), "na");
    for (const [x, y, kind] of FREE) ion(s, x, y, kind);
    for (const y of [34, 552]) s.text(middle, y, "0 mV", { anchor: "middle", weight: 700, size: 22 });
    for (const y of [64, 512]) s.text(middle, y, "same salt on both sides", { anchor: "middle" });

    // The free energy of Na+ at the same heights: straight at rest, with a dip inside the pore.
    const [x, wide] = [420, 400];
    s.rect(x, 84, wide, 480, { fill: FRAME, rx: 6 });
    block(s, x, 24, "free energy to add one Na⁺: its electrochemical potential", wide, { weight: 650, size: 20 });
    const rest = x + 256;
    for (const y of [top, bottom]) s.line(376, y, x + wide, y, { stroke: INK, "stroke-dasharray": "3 6", "stroke-opacity": 0.6 });
    const dip = (y) => 118 / ((1 + Math.exp((top - y) / 11)) * (1 + Math.exp((y - bottom) / 11)));
    const curve = Array.from({ length: 121 }, (_, i) => 96 + i * 3.8).map((y) => [rest - dip(y), y]);
    s.curve([[rest, 96], ...curve, [rest, 552]], { fill: LOOKS.ePNP.colour, "fill-opacity": 0.14, stroke: "none" });
    s.line(rest, 96, rest, 552, { stroke: LOOKS.consistent.colour, "stroke-width": 4.5 });
    s.curve(curve, { stroke: LOOKS.ePNP.colour, "stroke-width": 4.5, "stroke-dasharray": "11 7" });
    s.lines(rest + 14, 258, ["at equilibrium:", "the same", "everywhere"], { fill: TEAL, weight: 650, size: 17 });
    s.lines(x + 16, 262, ["ePNP-NS:", "varies by", "0.32 RT"], { fill: LOOKS.ePNP.colour, weight: 650, size: 20 });
    return done(s);
  },
};
