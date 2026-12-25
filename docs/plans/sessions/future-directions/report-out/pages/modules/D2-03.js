// D2-03, the ranking test: 30 groups of pores, and the order of a few of them in two models.

import { EDGE, INK, MUTED, PANEL, SERIES, Sheet, number, wrapped } from "./shared/draw.js";
import { cut, leader, status } from "./shared/pore.js";

/** The pores that both columns list, in the full model's order, and the places the 1D model gives. */
const PORES = [
  { half: 5, charges: 4 },
  { half: 9, charges: 3 },
  { half: 6, charges: 2 },
  { half: 12, charges: 2 },
  { half: 10, charges: 1 },
];
const PLACES = [0, 2, 1, 3, 4];

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const { radius_nm: radii, concentration_M: salts } = data;

    // The grid: one small cut of a pore for each of a group's pores.
    const left = size * 3.4;
    const [cell, tall] = [84, 48];
    const top = size * 4.4;
    const foot = top + salts.length * tall;
    const right = left + radii.length * cell;
    sheet.text(0, top - size * 0.7, "NaCl concentration, M");
    salts.forEach((salt, j) => sheet.text(left - 9, top + (j + 0.5) * tall + size * 0.36, number(salt), { anchor: "end", fill: MUTED }));
    radii.forEach((radius, i) => {
      sheet.text(left + (i + 0.5) * cell, foot + size * 1.3, number(radius), { anchor: "middle", fill: MUTED });
      salts.forEach((_, j) => {
        const [x, y] = [left + i * cell, top + j * tall];
        sheet.rect(x + 3, y + 3, cell - 6, tall - 6, { fill: PANEL, stroke: EDGE, "stroke-width": 1, rx: 4 });
        for (let k = 0; k < data.wall_charges * data.thicknesses; k += 1) {
          const [a, b] = [x + 10 + (k % data.wall_charges) * 13.2, y + 8 + Math.floor(k / data.wall_charges) * 11.6];
          sheet.rect(a, b, 10, 3.2, { fill: "#8f96a5" });
          sheet.rect(a, b + 5.6, 10, 3.2, { fill: "#8f96a5" });
        }
      });
    });
    sheet.text((left + right) / 2, foot + size * 2.7, "radius, nm", { anchor: "middle" });

    // One group is picked out and named; the tag stands on the grid's upper edge.
    const one = [left + 1.5, foot - tall + 1.5];
    sheet.rect(...one, cell - 3, tall - 3, { fill: "none", stroke: SERIES[0], "stroke-width": 2.4, rx: 5 });
    leader(sheet, left + 14, foot, left + 14, foot + size * 3.4);
    sheet.text(0, foot + size * 4.6, "one group: 15 pores", { weight: 600 });
    const tag = "scored: pores span 5 reference errors or more";
    const long = sheet.measure(tag, { weight: 600 }) + size * 1.4;
    sheet.rect(right - long, 1, long, size * 1.9, { fill: "#ece7ff", stroke: SERIES[0], "stroke-width": 1.2, rx: 5 });
    sheet.text(right - long + size * 0.7, size * 1.3, tag, { weight: 600 });
    leader(sheet, right - size * 2, size * 1.9 + 1, right - size * 2, top + 3);

    // Two orders of the same pores.
    const [wide, deep] = [86, 38];
    const [first, second] = [right + 74, right + 300];
    const step = (foot - top) / PORES.length;
    const row = (i) => top + (i + 0.5) * step;
    const small = ({ half, charges }, x, y) => cut(sheet, { x: [x, x + wide], y: [y - deep / 2, y + deep / 2], slab: [x + 20, x + wide - 20], axis: y, half, charges, sizes: { wall: 1.6, away: 5, sign: 3 } });
    const crossed = PLACES.map((place, i) => place !== i);
    PORES.forEach((_, i) => sheet.line(first + wide + 5, row(i), second - 5, row(PLACES[i]), { stroke: crossed[i] ? INK : EDGE, "stroke-width": crossed[i] ? 2.4 : 1.6 }));
    PORES.forEach((pore, i) => {
      small(pore, first, row(i));
      small(pore, second, row(PLACES[i]));
    });
    sheet.text(first + wide / 2, top - size * 0.7, "full 2D model", { anchor: "middle", weight: 600 });
    sheet.text(second + wide / 2, top - size * 0.7, "1D model", { anchor: "middle", weight: 600 });

    // The scale of the measure, with a pointer whose place is only drawn.
    const x = second + wide + 86;
    sheet.line(x, row(0) - step / 2 + 8, x, row(4) + step / 2 - 8, { stroke: INK, "stroke-width": 2 });
    const [y0, y1] = [row(0) - step / 2 + 8, row(4) + step / 2 - 8];
    [1, 0, -1].forEach((tick, i) => {
      const y = y0 + (i * (y1 - y0)) / 2;
      sheet.line(x - 6, y, x + 6, y, { stroke: INK, "stroke-width": 2 });
      sheet.text(x - 12, y + size * 0.36, number(tick), { anchor: "end" });
    });
    const at = y0 + (y1 - y0) * 0.13;
    sheet.add("polygon", { points: `${x + 5},${at} ${x + 18},${at - 7} ${x + 18},${at + 7}`, fill: SERIES[0] });
    wrapped("rank agreement", size, size * 5, { weight: 600 }).forEach((line, i) => sheet.text(x + 26, at + size * (0.36 + i * 1.35), line, { weight: 600 }));

    const asked = `asked: ${data.limits[0]} overall, ${data.limits[1]} in the median group, ${data.limits[2]} in every scored group`;
    sheet.lines(first, foot + size * 2.7, wrapped(asked, size, 415, { weight: 600 }), { weight: 600 });
    status(sheet, high);
    return sheet.finish(high);
  },
};
