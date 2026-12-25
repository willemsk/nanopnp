// D2-02, the 1D model: a chain of three resistors for each ion, under the pore that they stand for.

import { EDGE, INK, PANEL, Sheet } from "./shared/draw.js";
import { ANION, CATION, MEMBRANE, circuit, cut, fixed, ion, leader, mouths, parted, status } from "./shared/pore.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const [x0, x1] = [70, width - 40];
    const middle = (x0 + x1) / 2;
    const slab = [middle - 165, middle + 165];
    const [y0, y1, half] = [148, 296, 44];
    const axis = (y0 + y1) / 2;
    const at = [slab[0] - 34, middle, slab[1] + 34];

    cut(sheet, { x: [x0, x1], y: [y0, y1], slab, axis, half, charges: 10 });
    parted(sheet, slab, axis);

    // The inset: from the axis at its left edge to the charged wall at its right.
    const box = { x: middle - 165, y: 2, wide: 190, tall: 112 };
    const wall = box.x + box.wide - 26;
    // Wide enough for both lines to the inset to pass between the fixed charges.
    const spot = { x: middle - 88, y: axis - half, wide: 46, tall: half };
    leader(sheet, box.x, box.y + box.tall, spot.x, spot.y);
    leader(sheet, box.x + box.wide, box.y + box.tall, spot.x + spot.wide, spot.y);
    sheet.rect(spot.x, spot.y, spot.wide, spot.tall, { fill: "none", stroke: EDGE, "stroke-width": 1.4 });
    sheet.rect(box.x, box.y, box.wide, box.tall, { fill: PANEL });
    sheet.curve([[box.x, box.y], [box.x + box.wide, box.y], [box.x + box.wide, box.y + box.tall], [box.x, box.y + box.tall]], { stroke: EDGE, "stroke-width": 1.4 });
    sheet.rect(wall, box.y + 1, box.x + box.wide - wall - 1, box.tall - 2, { fill: MEMBRANE });
    sheet.line(wall, box.y, wall, box.y + box.tall, { stroke: INK, "stroke-width": 2 });
    for (const k of [0.14, 0.38, 0.62, 0.86]) fixed(sheet, wall + 12, box.y + k * box.tall);
    sheet.line(box.x, box.y, box.x, box.y + box.tall, { stroke: INK, "stroke-width": 1.4, "stroke-dasharray": "14 5 3 5" });
    const bulk = box.y + box.tall * 0.6;
    const curve = (rise) =>
      Array.from({ length: 41 }, (_, i) => {
        const k = i / 40;
        const near = Math.exp(-(1 - k) * 4.2);
        return [box.x + 4 + k * (wall - box.x - 6), bulk - near * rise];
      });
    sheet.curve(curve(box.tall * 0.52), { stroke: CATION, "stroke-width": 2.6 });
    sheet.curve(curve(-box.tall * 0.32), { stroke: ANION, "stroke-width": 2.6, "stroke-dasharray": "7 4" });
    ion(sheet, 1, wall - 46, box.y + 26, 9);
    ion(sheet, -1, wall - 46, box.y + box.tall - 12, 9);
    sheet.lines(box.x + box.wide + 14, box.y + size * 1.7, ["double layer: sets each", "ion's conductance inside"], { weight: 600 });

    // The two chains, each resistor under its part of the pore, with one shading for every mouth.
    const [one, two] = [340, 394];
    circuit(sheet, {
      ends: [x0 + 6, x1 - 6],
      parts: [[at[0], 72], [at[1], 170], [at[2], 72]],
      rows: [{ y: one, colour: CATION, name: "Na⁺" }, { y: two, colour: ANION, name: "Cl⁻" }],
    });
    mouths(sheet, middle, two + 55, "access resistance, bulk electrolyte");
    sheet.text(middle, high - 4, "the model as proposed", { anchor: "middle" });
    status(sheet, high);
    return sheet.finish(high);
  },
};
