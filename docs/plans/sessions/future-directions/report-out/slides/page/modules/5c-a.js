// 5c-a, the idea of Spike 5c: two reactions share a proton, and two sums stay as they are.

import { SERIES } from "./shared/draw.js";
import { done, sheet } from "./shared/kit.js";
import { base, both, hydroxide, proton } from "./shared/buffer.js";

const [TOTAL, EXCESS] = [SERIES[3], SERIES[0]];

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const { width, height } = view;
    const y = height * 0.46;
    const [b, hb, h, oh] = [0.13, 0.39, 0.64, 0.88].map((share) => share * width);
    const r = 32;
    // The frames overlap at the acid, whose proton counts in the excess.
    s.rect(4, 34, hb + 118 - 4, height - 38, { fill: TOTAL, "fill-opacity": 0.1, stroke: TOTAL, "stroke-width": 3, rx: 16 });
    s.rect(hb - 118, 40, width - 4 - (hb - 118), height - 50, { fill: EXCESS, "fill-opacity": 0.09, stroke: EXCESS, "stroke-width": 3, "stroke-dasharray": "11 6", rx: 16 });
    s.text(4, 22, "total buffer", { weight: 700, size: 21, fill: TOTAL });
    s.text(width - 4, 22, "excess of protons", { anchor: "end", weight: 700, size: 21, fill: EXCESS });
    base(s, b, y, r, false);
    base(s, hb, y, r, true);
    proton(s, h, y, 17);
    hydroxide(s, oh - 6, y - 6, 26, false);
    both(s, b + 66, y, hb - 58, y);
    both(s, hb + 62, y, h - 34, y);
    both(s, h + 34, y, oh - 48, y);
    for (const [x, words] of [[b, "base, B"], [hb, "acid, HB"], [h, "proton, H⁺"], [oh, "hydroxide, OH⁻"]]) s.text(x, y + 66, words, { anchor: "middle", weight: 650, size: 20 });
    return done(s);
  },
};
