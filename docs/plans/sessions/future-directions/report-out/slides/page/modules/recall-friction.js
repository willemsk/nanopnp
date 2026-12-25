// The conclusion of Spike 5b recalls 5b-b: two ions that move apart, with a spring between them.
import { pair } from "./shared/friction.js";
import { done, sheet } from "./shared/kit.js";

export default {
  size: [400, 440],
  draw(_, state, view) {
    const s = sheet(view);
    pair(s, [0, 0, 400, 440], true, 38);
    return done(s);
  },
};
