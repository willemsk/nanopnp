// The two ions of 5b-01 and 5b-02: large, side by side on the axis and moving towards each other.

import { INK } from "./draw.js";
import { ANION, CATION, cut, field, force, ion, leader, motion } from "./pore.js";

export const R = 50;

/** Draw the faint pore, the field and both ions with what moves and what drives each. */
export function driven(sheet, high, { drag = false } = {}) {
  const { width, size } = sheet;
  const axis = 240;
  const slab = [84, width - 84];
  sheet.group({ opacity: 0.5 }, () => cut(sheet, { x: [0, width], y: [0, high - 34], slab, axis, half: 176, charges: 12 }));
  field(sheet, [slab[0] + 60, slab[1] - 60], axis - 158);
  const places = [212, width - 212];
  places.forEach((x, i) => {
    const [sign, way] = i ? [-1, -1] : [1, 1];
    // The sign stands high in the ion, so that the arrow from its centre leaves it free.
    sheet.add("circle", { cx: x, cy: axis, r: R, fill: sign > 0 ? "#ddd5fb" : "#ffffff", stroke: sign > 0 ? CATION : ANION, "stroke-width": 3 });
    ion(sheet, sign, x - way * 20, axis - 24, 11);
    // The motion arrow starts at the edge, above the middle, and the force at the centre.
    motion(sheet, x + way * R * 0.76, axis - 32, way * 74, 0);
    force(sheet, x, axis, way * 128);
    if (drag) force(sheet, x, axis, -way * 92);
    sheet.text(x, axis - R - size * (drag ? 1.9 : 0.8), sign > 0 ? "Na⁺" : "Cl⁻", { anchor: "middle", weight: 650, size: size * 1.2 });
  });
  const [left, right] = places;
  sheet.text(left + R + 40, axis - 44, "motion", { anchor: "middle", weight: 600 });
  // One label serves both ions' forces, with a line to each.
  const line = axis + (drag ? 134 : 128);
  sheet.text(width / 2, line, "what drives this ion alone", { anchor: "middle", weight: 600, fill: INK });
  leader(sheet, width / 2 - 70, line - size, left + 106, axis + 11);
  leader(sheet, width / 2 + 70, line - size, right - 106, axis + 11);
  return { axis, places, slab };
}
