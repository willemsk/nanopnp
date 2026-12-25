// The conclusion of Spike 3 recalls 3-b: the water in the empty pore, and where the sphere would be.
import { done, sheet } from "./shared/kit.js";
import { map } from "./3-b.js";

export default {
  size: [400, 360],
  draw(_, state, view) {
    const s = sheet(view);
    map(s, [0, 0, 400, 360], "without");
    return done(s);
  },
};
