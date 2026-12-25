// D0-01, what goes into nanopnp and what comes out: a pore between two reservoirs under a voltage.

import { EDGE, INK, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { current, cut, ion, leader, motion, status, water } from "./shared/pore.js";

const RETURNS = "what the model returns";
const RETURNED = ["conductance", "cation's share of the current", "water flow rate"];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const [x1, y0, y1] = [width * 0.655, 62, high];
    const slab = [x1 * 0.285, x1 * 0.715];
    const axis = (y0 + y1) / 2;
    const half = (y1 - y0) * 0.29;
    const middle = (slab[0] + slab[1]) / 2;

    cut(sheet, { x: [0, x1], y: [y0, y1], slab, axis, half, charges: 11 });

    // The voltage source: its long plate, the positive one, stands at the left.
    const wire = { stroke: INK, "stroke-width": 2, fill: "none" };
    const [left, right, top] = [44, x1 - 44, 26];
    sheet.curve([[left, y0 + 24], [left, top], [middle - 7, top]], wire);
    sheet.curve([[middle + 7, top], [right, top], [right, y0 + 24]], wire);
    sheet.line(middle - 7, top - 18, middle - 7, top + 18, { stroke: INK, "stroke-width": 2.4 });
    sheet.line(middle + 7, top - 9, middle + 7, top + 9, { stroke: INK, "stroke-width": 5 });
    sheet.line(middle - 30, top - 13, middle - 18, top - 13, { stroke: INK, "stroke-width": 2 });
    sheet.line(middle - 24, top - 19, middle - 24, top - 7, { stroke: INK, "stroke-width": 2 });
    sheet.line(middle + 18, top - 13, middle + 30, top - 13, { stroke: INK, "stroke-width": 2 });
    sheet.text(middle + 44, top - 8, "voltage", { weight: 600 });
    for (const x of [left, right]) sheet.line(x, y0 + 24, x, y0 + 78, { stroke: INK, "stroke-width": 5 });
    sheet.line(0, axis, x1, axis, { stroke: EDGE, "stroke-width": 1.4, "stroke-dasharray": "14 5 3 5" });

    // The ions: as many of one as of the other outside, and more cations than anions in the pore.
    const wide = slab[1] - slab[0];
    const inside = (k) => slab[0] + k * wide;
    const row = half - 17;
    for (const k of [0.08, 0.24, 0.42, 0.6, 0.76, 0.92]) ion(sheet, 1, inside(k), axis - row);
    for (const k of [0.1, 0.27, 0.44, 0.61, 0.9]) ion(sheet, 1, inside(k), axis + row);
    const lane = row - 27;
    ion(sheet, 1, inside(0.3), axis - lane);
    motion(sheet, inside(0.3), axis - lane, 62);
    ion(sheet, -1, inside(0.72), axis + lane);
    motion(sheet, inside(0.72), axis + lane, -62);
    const places = [[108, y0 + 44, 1], [176, y0 + 92, -1], [134, axis - 46, -1], [64, axis - 74, 1], [70, axis + 52, 1], [160, axis + 40, -1], [118, axis + 88, 1], [40, axis + 100, -1]];
    for (const [x, y, sign] of places) ion(sheet, sign, x, y);
    const far = [[608, y0 + 40, 1], [662, y0 + 84, -1], [596, axis - 64, -1], [690, axis - 62, 1], [600, axis + 74, 1], [676, axis + 66, -1], [738, axis + 92, 1], [640, axis + 112, -1]];
    for (const [x, y, sign] of far) ion(sheet, sign, x, y);
    sheet.text(108 + 15, y0 + 44 + 6, "Na⁺", { weight: 600 });
    sheet.text(176 - 15, y0 + 92 + 6, "Cl⁻", { weight: 600, anchor: "end" });

    // One electric current and the water, each from one mouth to beyond the other.
    const along = [inside(0.06), slab[1] + 34];
    current(sheet, along, axis - 18);
    water(sheet, along, axis + 18);
    sheet.text(along[1] + 9, axis - 18 + 6, "electric current", { weight: 600 });
    sheet.text(along[1] + 9, axis + 18 + 6, "water flow", { weight: 600 });

    sheet.text(8, axis - 9, "axis of symmetry");
    for (const x of [slab[0] / 2, (slab[1] + x1) / 2]) sheet.text(x, y1 - 14, "reservoir", { anchor: "middle", weight: 600 });
    sheet.text(middle, y0 + (axis - half - y0) / 2, "membrane", { anchor: "middle", weight: 600 });
    const foot = y1 - 16;
    sheet.text(inside(0.18), foot, "pore", { anchor: "middle", weight: 600 });
    leader(sheet, inside(0.18), foot - size, inside(0.18), axis + row - 4);
    sheet.text(inside(0.68), foot, "charged wall", { anchor: "middle", weight: 600 });
    // The line passes between two fixed charges, so that no sign reads as a plus.
    leader(sheet, inside(0.636), foot - size, inside(0.636), axis + half + 1);

    // What the model returns.
    const from = x1 + size * 2.4;
    const named = size * 3;
    const each = (y1 - y0 - size * 1.8 - named) / RETURNED.length;
    sheet.rect(from, y0 + 1, width - from - 1, named + each * RETURNED.length, { fill: PANEL, stroke: INK, "stroke-width": 1.6, rx: 6 });
    sheet.text(from + size * 1.5, y0 + size * 1.95, RETURNS, { size: size * 1.1 });
    RETURNED.forEach((name, i) => {
      const top = y0 + named + i * each;
      sheet.line(from + size, top, width - size, top, i ? {} : { stroke: INK, "stroke-width": 1.4 });
      const large = size * 1.45;
      const lines = wrapped(name, large, width - from - size * 3, { weight: 600 });
      sheet.lines(from + size * 1.5, top + each / 2 + large * (0.35 - 0.675 * (lines.length - 1)), lines, { size: large, weight: 600 });
    });
    status(sheet, high);
    return sheet.finish(high);
  },
};
