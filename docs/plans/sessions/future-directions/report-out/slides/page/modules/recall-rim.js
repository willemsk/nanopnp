// The conclusion of Spike 5a recalls 5a-b: the force at a sharp rim of the membrane.
import { EDGE, INK } from "./shared/draw.js";
import { SOLID, done, inside, sheet, tile } from "./shared/kit.js";

export default {
  size: [400, 400],
  draw(_, state, view) {
    const s = sheet(view);
    inside(s, [0, 0, 400, 400], () => {
      tile(s, "rim-sharp", 0, 0, 400, 400);
      s.rect(200, 200, 210, 210, { fill: SOLID, stroke: INK, "stroke-width": 2 });
    });
    s.rect(0.5, 0.5, 399, 399, { fill: "none", stroke: EDGE });
    return done(s);
  },
};
