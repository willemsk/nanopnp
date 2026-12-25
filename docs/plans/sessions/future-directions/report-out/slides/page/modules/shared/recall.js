// The small picture of a conclusion: a detail of one of its spike's figures, without a label.

import { EDGE } from "./draw.js";
import { done, inside, sheet, tile } from "./kit.js";

/** Return a figure that shows one picture from ``pictures/`` at its size. */
export const recall = (name, width, height, zoom = 1) => ({
  size: [width, height],
  draw(_, state, view) {
    const s = sheet(view);
    inside(s, [0, 0, width, height], () => tile(s, name, (width * (1 - zoom)) / 2, (height * (1 - zoom)) / 2, width * zoom, height * zoom));
    s.rect(0.5, 0.5, width - 1, height - 1, { fill: "none", stroke: EDGE });
    return done(s);
  },
});
