// The conclusion of Spike 5c recalls 5c-a: an acid that splits into its base and a proton.
import { EDGE } from "./shared/draw.js";
import { LIQUID, done, sheet } from "./shared/kit.js";
import { base, both, proton } from "./shared/buffer.js";

export default {
  size: [400, 400],
  draw(_, state, view) {
    const s = sheet(view);
    s.rect(0.5, 0.5, 399, 399, { fill: LIQUID, stroke: EDGE });
    base(s, 200, 108, 58, true);
    both(s, 172, 190, 132, 250);
    both(s, 268, 250, 228, 190);
    base(s, 112, 316, 58, false);
    proton(s, 292, 304, 26);
    return done(s);
  },
};
