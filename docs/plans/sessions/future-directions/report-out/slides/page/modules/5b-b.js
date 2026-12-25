// 5b-b, the idea of Spike 5b: two ions that pass each other rub, and two that travel together do not.

import { INK, PANEL, hatch } from "./shared/draw.js";
import { FLOW, TEAL, block, done, leader, sheet } from "./shared/kit.js";
import { pair } from "./shared/friction.js";

const SHARE = 26; // per cent, the stand-in of Spike 5b

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const gap = 26;
    const wide = (view.width - gap) / 2;
    const high = view.height - 138;
    ["in a field", "down a gradient of salt"].forEach((title, i) => {
      const x = i * (wide + gap);
      s.text(x, 20, title, { weight: 650, size: 21 });
      const { near, far, centre, by, r } = pair(s, [x, 32, wide, high], !i);
      const y = 32 + high;
      s.lines(x + wide - 100, i ? 62 : 32 + high * 0.17, ["friction with", "the water"], { fill: TEAL, weight: 600, size: 16.5 });
      leader(s, x + wide - 104, (i ? 62 : 32 + high * 0.17) + 6, far + 4, centre + (i ? -1 : -1) * (r + high * 0.1) + by, FLOW);
      if (!i) {
        s.lines(x + 10, centre + high * 0.27, ["friction", "between", "the ions"], { weight: 650, size: 16.5 });
        leader(s, x + 80, centre + high * 0.27 - 10, (near + far) / 2 - 4, centre + 8);
      } else s.lines(x + 10, centre - 18, ["no friction", "between", "the ions"], { weight: 650, size: 16.5 });
      const bar = y + 16;
      const water = i ? 1 : 1 - SHARE / 100;
      s.rect(x, bar, water * wide, 30, { fill: FLOW, stroke: INK, "stroke-width": 1.4 });
      if (!i) s.rect(x + water * wide, bar, (SHARE / 100) * wide, 30, { fill: hatch(s, "rub", INK), stroke: INK, "stroke-width": 1.4 });
      s.text(x + (water * wide) / 2, bar + 21, "friction with the water", { anchor: "middle", fill: PANEL, weight: 600, size: 17 });
      if (!i) block(s, x, bar + 54, "resistance to the current at 1 M: 26% is friction between the ions (stand-in)", wide + gap + 40, { size: 17 });
    });
    return done(s);
  },
};
