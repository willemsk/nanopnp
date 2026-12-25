// Two ions in a field or down a gradient of salt, of 5b-b and the conclusion of Spike 5b.

import { EDGE, INK, element } from "./draw.js";
import { FLOW, LIQUID, arrow, ion } from "./kit.js";

/** Draw a spring between two places. */
function spring(s, [x1, y1], [x2, y2], { width = 3, sway = 9, turns = 7 } = {}) {
  const [dx, dy] = [x2 - x1, y2 - y1];
  const long = Math.hypot(dx, dy);
  const points = [[x1, y1]];
  for (let i = 0; i <= 2 * turns; i += 1) {
    const share = 0.14 + (0.72 * i) / (2 * turns);
    const by = i % 2 ? sway : -sway;
    points.push([x1 + share * dx - (by * dy) / long, y1 + share * dy + (by * dx) / long]);
  }
  s.curve([...points, [x2, y2]], { stroke: INK, "stroke-width": width });
}

/**
 * Draw the two ions in a box, upright: in a field they pass each other, and down a gradient of salt
 * they move together. The dark arrows are their motion and the blue ones the drag of the water.
 */
export function pair(s, [x, y, width, height], apart, r = 24) {
  s.rect(x, y, width, height, { fill: LIQUID });
  if (!apart) {
    const shades = element("linearGradient", { id: "salt", x1: 0, y1: 0, x2: 0, y2: 1 });
    shades.append(element("stop", { offset: 0, "stop-color": "#bfe0e9" }), element("stop", { offset: 1, "stop-color": LIQUID }));
    const defs = element("defs");
    defs.append(shades);
    s.root.append(defs);
    s.rect(x, y, width, height, { fill: "url(#salt)" });
  }
  s.rect(x, y, width, height, { fill: "none", stroke: EDGE });
  const middle = x + width / 2;
  const [near, far] = [middle - width * 0.13, middle + width * 0.13];
  const centre = y + height / 2;
  const by = apart ? height * 0.05 : 0;
  const places = [[near, centre - by, -1, "na"], [far, centre + by, 1, "cl"]];
  if (apart) spring(s, [near + r * 0.8, centre - by], [far - r * 0.8, centre + by], { sway: r * 0.42, width: r * 0.13 });
  for (const [a, b, way, kind] of places) {
    const moves = apart ? way : 1;
    arrow(s, a, b + moves * r, a, b + moves * (height * 0.39), { width: r * 0.24 });
    arrow(s, a, b - moves * r, a, b - moves * (height * 0.27), { width: r * 0.16, colour: FLOW });
    ion(s, a, b, kind, r);
  }
  return { near, far, centre, by, r };
}
