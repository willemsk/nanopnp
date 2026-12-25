// The three circuits that a one-dimensional model may lay over a pore, of 2-b and the conclusion.

import { INK } from "./draw.js";
import { CL, FLOW, NA, arrow, inside, pore, resistor, signs, tag } from "./kit.js";

/**
 * Draw a pore and its circuit in a box: ``original`` with a path for each ion, ``series`` with one
 * path, or ``corrected`` with the cloud in the mouths and a branch for the water.
 */
export function circuit(s, [x, y, width, height], kind, { half = width * 0.24, share = 0.42, plain = false } = {}) {
  const top = y + (height * (1 - share)) / 2;
  const bottom = y + (height * (1 + share)) / 2;
  const { middle } = pore(s, [x, y, width, height], { half, top, bottom, charged: false });
  signs(s, middle - half, middle + half, top + 4, bottom - 4, { pitch: 24, long: 9 });
  if (kind === "corrected") {
    inside(s, [x, y, width, height], () => {
      for (const [reach, shade] of [[1.4, 0.12], [1.02, 0.2]]) {
        const r = half * reach;
        for (const [at, way] of [[top, 1], [bottom, 0]]) s.add("path", { d: `M${middle - r} ${at}A${r} ${r * 0.9} 0 0 ${way} ${middle + r} ${at}Z`, fill: NA, "fill-opacity": shade });
      }
    });
  }
  const [from, to] = [y + (plain ? 14 : 40), y + height - 14];
  const heights = [[from, top], [top, bottom], [bottom, to]];
  const paths = kind === "series" ? [[middle, INK, "Na⁺ and Cl⁻"]] : [[middle - half * 0.56, NA, "Na⁺"], [middle + half * 0.56, CL, "Cl⁻"]];
  for (const [at, colour, name] of paths) {
    for (const [a, b] of heights) resistor(s, at, a, b, { colour, amplitude: kind === "corrected" && b - a < bottom - top ? 6 : 9, turns: 4, width: 3.4 });
    for (const end of [from, top, bottom, to]) s.add("circle", { cx: at, cy: end, r: 4.6, fill: colour });
    if (!plain) tag(s, at, y + 26, name, { anchor: "middle", weight: 650, fill: colour, opacity: 1 });
  }
  if (kind === "corrected") arrow(s, middle, to, middle, from, { colour: FLOW, width: 4 });
  return { middle, top, bottom, heights };
}
