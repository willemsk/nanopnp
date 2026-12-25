// D5a-02, the prototype: three changes to v1 that stand on one free energy.

import { EDGE, FRAME, INK, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { CATION, field, force, ion, motion, onward, status } from "./shared/pore.js";
import { atRest } from "./shared/signs.js";

const SPREAD = [[-26, -20], [-34, 8], [-14, 28], [12, 30], [-4, -32], [18, -26]];

/** Diffusion tied to mobility: an ion's motion and its cloud, joined by a link. */
function tied(sheet, x, y) {
  const [a, b] = [x - 62, x + 52];
  ion(sheet, 1, a - 6, y, 13);
  motion(sheet, a - 6, y, 58, 13);
  sheet.group({ opacity: 0.42 }, () => {
    for (const [dx, dy] of SPREAD) ion(sheet, 1, b + dx * 0.95 + 14, y + dy * 0.95, 7);
  });
  ion(sheet, 1, b + 14, y, 9);
  // The link: two rings on a bar over both.
  const top = y - 48;
  sheet.curve([[a - 6, y - 20], [a - 6, top], [b + 14, top], [b + 14, y - 40]], { stroke: INK, "stroke-width": 2, "stroke-linejoin": "miter" });
  for (const side of [-7, 7]) sheet.add("ellipse", { cx: (a + b) / 2 + 4 + side, cy: top, rx: 11, ry: 6.5, fill: "none", stroke: INK, "stroke-width": 2.4 });
}

/** The permittivity in an ion's energy: an ion between dashed arrows of the field. */
function dielectric(sheet, x, y) {
  field(sheet, [x - 84, x + 84], y - 34);
  field(sheet, [x - 84, x + 84], y + 34);
  ion(sheet, 1, x - 14, y, 14);
  sheet.text(x + 14, y + 9, "ε", { size: sheet.size * 1.7, weight: 600 });
}

/** The push on the water: a force from the centre of a small square of it. */
function pushed(sheet, x, y) {
  sheet.rect(x - 58, y - 34, 68, 68, { fill: "#dff0f5", stroke: "#007fa3", "stroke-width": 2 });
  force(sheet, x - 24, y, 96);
}

const BLOCKS = [
  ["diffusion tied to mobility", tied],
  ["permittivity's drop with salt, in each ion's energy", dielectric],
  ["water pushed by charge and by concentration differences alone", pushed],
];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const base = 744;
    const foot = high - size * 2.4;
    const top = foot - 58;
    sheet.rect(1, top, base, 57, { fill: "#ece7ff", stroke: CATION, "stroke-width": 2 });
    sheet.text(base / 2, top + 28 + size * 0.45, "one free energy", { anchor: "middle", weight: 650, size: size * 1.3 });
    const gap = size;
    const wide = (base - 2 * gap) / 3;
    BLOCKS.forEach(([words, picture], i) => {
      const x = 1 + i * (wide + gap);
      sheet.rect(x, 4, wide, top - 5, { fill: PANEL, stroke: INK, "stroke-width": 1.8 });
      picture(sheet, x + wide / 2, 96);
      sheet.line(x + size, 178, x + wide - size, 178, { stroke: EDGE });
      sheet.lines(x + size, 178 + size * 1.6, wrapped(words, size, wide - size * 2, { weight: 600 }), { weight: 600 });
    });

    // The pore at rest, drawn as on 5a-01, with what the structure promises under it.
    const [x0, x1] = [base + 84, width];
    atRest(sheet, { x: [x0, x1], y: [62, 208], slab: [x0 + 92, x1 - 92], half: 42, charges: 5, r: 8 });
    const line = 208 + 44;
    sheet.rect(x0, line - 22, x1 - x0, 44, { fill: FRAME });
    sheet.line(x0 + 8, line, x1 - 8, line, { stroke: INK, "stroke-width": 2.8 });
    sheet.text((x0 + x1) / 2, line + 22 + size * 1.5, "at rest: flat", { anchor: "middle", weight: 600 });
    onward(sheet, [[base + 6, top + 28], [base + 44, top + 28], [base + 44, 135], [x0 - 5, 135]]);
    status(sheet, high);
    return sheet.finish(high);
  },
};
