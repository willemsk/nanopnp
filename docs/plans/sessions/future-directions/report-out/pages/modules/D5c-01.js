// D5c-01, a pore with four kinds of species in it, and the three questions of the spike round it.

import { INK, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { cut, dot, further, ion, leader, status } from "./shared/pore.js";

/** Where each kind stands, from the pore's centre in px; the number of each is only drawn. */
const SALT = [[1, -160, -34], [-1, -112, 14], [1, -52, 40], [-1, 62, -38], [1, 118, 34], [-1, 166, -8]];
const FURTHER = [[1, -14, -30], [-1, 34, 36]];
const DOTS = [[-190, 26], [-134, 46], [-84, -44], [-72, 2], [8, 8], [18, -52], [72, 8], [92, -12], [128, -44], [154, 44], [-30, 12], [186, 28]];
const TAGS = [
  ["Part I:", "what does a further species cost?"],
  ["Part II:", "is a shortcut for the buffer sound?"],
  ["Part III:", "what does Spike 5a's consistent model cost?"],
];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const [x0, x1] = [330, width - 330];
    const [y0, y1] = [size * 3.6, high - size * 1.9];
    const axis = (y0 + y1) / 2;
    const middle = width / 2;
    const half = 66;
    cut(sheet, { x: [x0, x1], y: [y0, y1], slab: [middle - 210, middle + 210], axis, half, charges: 11 });
    for (const [x, y] of DOTS) dot(sheet, middle + x, axis + y);
    for (const [sign, x, y] of SALT) ion(sheet, sign, middle + x, axis + y);
    for (const [sign, x, y] of FURTHER) further(sheet, sign, middle + x, axis + y);

    // The names stand in the membrane, each with a line to one of its kind.
    const label = (x, up, words, points) => {
      const y = axis + (up ? -1 : 1) * (half + size * 2.6) + size * 0.36;
      for (const [a, b] of points) leader(sheet, x, y + (up ? size * 0.4 : -size), middle + a, axis + b);
      sheet.text(x, y, words, { anchor: "middle", weight: 600 });
    };
    // Each name stands where its lines pass between the fixed charges.
    label(middle - 172, true, "Na⁺", [[-160, -46]]);
    label(middle + 66, true, "Cl⁻", [[63, -50]]);
    label(middle + 19, false, "further ions", [[34, 51], [-10, -15]]);
    label(middle - 116, false, "buffer and H⁺", [[-133, 52], [-189, 32]]);

    // Each question is a tag, at the left, over and at the right of the pore.
    const tag = (x, y, wide, [part, asked], anchor = "start") => {
      const lines = wrapped(asked, size * 1.1, wide - size * 1.8, { weight: 600 });
      const tall = (lines.length + 1) * size * 1.485 + size * 0.9;
      const top = y - tall / 2;
      sheet.rect(x, top, wide, tall, { fill: PANEL, stroke: INK, "stroke-width": 1.8, rx: 6 });
      sheet.lines(anchor === "middle" ? x + wide / 2 : x + size * 0.9, top + size * 1.65, [part, ...lines], { size: size * 1.1, weight: 600, anchor });
    };
    tag(1, axis, 292, TAGS[0]);
    const over = `${TAGS[1].join(" ")}`;
    const wide = sheet.measure(over, { size: size * 1.1, weight: 600 }) + size * 2;
    sheet.rect(middle - wide / 2, 1, wide, size * 2.3, { fill: PANEL, stroke: INK, "stroke-width": 1.8, rx: 6 });
    sheet.text(middle, 1 + size * 1.55, over, { size: size * 1.1, weight: 600, anchor: "middle" });
    tag(width - 293, axis, 292, TAGS[2]);
    status(sheet, high);
    return sheet.finish(high);
  },
};
