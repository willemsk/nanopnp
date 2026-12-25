// The species of a buffer as small drawings: the acid is the base with a proton in its notch.

import { EDGE, INK, PANEL } from "./draw.js";
import { arrow } from "./kit.js";

const BODY = "#e3dcb6";

/** Draw a proton. */
export function proton(s, x, y, r = 13) {
  s.add("circle", { cx: x, cy: y, r, fill: INK });
  s.line(x - r * 0.5, y, x + r * 0.5, y, { stroke: PANEL, "stroke-width": r * 0.2 });
  s.line(x, y - r * 0.5, x, y + r * 0.5, { stroke: PANEL, "stroke-width": r * 0.2 });
}

/** Draw the base, with its proton where it is the acid. */
export function base(s, x, y, r, held) {
  s.add("circle", { cx: x, cy: y, r, fill: BODY, stroke: INK, "stroke-width": 2 });
  const [a, b] = [x + r * 0.72, y - r * 0.62];
  s.add("circle", { cx: a, cy: b, r: r * 0.44, fill: PANEL, stroke: INK, "stroke-width": 1.6, "stroke-dasharray": held ? "" : "3 3" });
  if (held) proton(s, a, b, r * 0.36);
}

/** Draw a hydroxide, or a water where it holds one more proton. */
export function hydroxide(s, x, y, r, water) {
  s.add("circle", { cx: x + r * 0.95, cy: y + r * 0.5, r: r * 0.5, fill: PANEL, stroke: INK, "stroke-width": 1.8 });
  if (water) s.add("circle", { cx: x - r * 0.95, cy: y + r * 0.5, r: r * 0.5, fill: PANEL, stroke: INK, "stroke-width": 1.8 });
  s.add("circle", { cx: x, cy: y, r, fill: "#8fc4d4", stroke: INK, "stroke-width": 2 });
}

/** Draw the two arrows of a reaction that runs both ways. */
export function both(s, x1, y1, x2, y2) {
  const long = Math.hypot(x2 - x1, y2 - y1);
  const [nx, ny] = [(-(y2 - y1) / long) * 6, ((x2 - x1) / long) * 6];
  arrow(s, x1 - nx, y1 - ny, x2 - nx, y2 - ny, { width: 2.6, head: 10, colour: INK });
  arrow(s, x2 + nx, y2 + ny, x1 + nx, y1 + ny, { width: 2.6, head: 10, colour: EDGE });
}
