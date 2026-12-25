// The storyboard's drawing conventions: a pore cut along its axis, which runs from left to right, its
// charged wall, the ions, the three arrows and the resistors. All of it is schematic.

import { EDGE, FRAME, INK, MUTED, PANEL, IONS, SERIES } from "./draw.js";

export const MEMBRANE = "#d3d6de";
/** The two ions take the first two series colours, and differ in sign and in fill as well. */
export const CATION = IONS[0];
export const ANION = IONS[1];
const WATER = SERIES[0];

/** A short bar, the stroke of a sign. */
const bar = (sheet, x, y, r, colour, wide, upright) =>
  sheet.line(x - (upright ? 0 : r), y - (upright ? r : 0), x + (upright ? 0 : r), y + (upright ? r : 0), { stroke: colour, "stroke-width": wide, "stroke-linecap": "round" });

/** Draw a fixed charge just inside the wall's line: a bare sign, so that it is not taken for an ion. */
export function fixed(sheet, x, y, sign = -1, r = 4.5) {
  bar(sheet, x, y, r, INK, 2.2);
  if (sign > 0) bar(sheet, x, y, r, INK, 2.2, true);
}

/** Draw an ion: a cation is a filled circle with a plus, an anion an open one with a minus. */
export function ion(sheet, sign, x, y, r = 10) {
  const colour = sign > 0 ? CATION : ANION;
  sheet.add("circle", { cx: x, cy: y, r, fill: sign > 0 ? colour : PANEL, stroke: colour, "stroke-width": 2 });
  bar(sheet, x, y, r * 0.5, sign > 0 ? PANEL : colour, 2);
  if (sign > 0) bar(sheet, x, y, r * 0.5, PANEL, 2, true);
}

/**
 * Draw the cut: two reservoirs, the membrane between them and the pore through it.
 *
 * ``x`` and ``y`` hold the edges of the cut, ``slab`` those of the membrane, ``half`` the pore's
 * half height about ``axis``, and ``charges`` how many fixed charges stand along each wall.
 */
export function cut(sheet, { x: [x0, x1], y: [y0, y1], slab: [a, b], axis, half, charges, sign = -1, sizes = {} }) {
  sheet.rect(x0, y0, x1 - x0, y1 - y0, { fill: FRAME });
  for (const [top, foot, wall, out] of [[y0, axis - half, axis - half, -1], [axis + half, y1, axis + half, 1]]) {
    sheet.rect(a, top, b - a, foot - top, { fill: MEMBRANE });
    sheet.line(a, wall, b, wall, { stroke: INK, "stroke-width": sizes.wall ?? 2 });
    for (let i = 0; i < charges; i += 1) fixed(sheet, a + ((i + 0.5) * (b - a)) / charges, wall + out * (sizes.away ?? 9), sign, sizes.sign);
  }
}

const head = (sheet, x, y, side, long, wide, fill) => sheet.add("polygon", { points: `${x},${y} ${x - side * long},${y - wide} ${x - side * long},${y + wide}`, fill });

/** An ion's motion: a thin arrow that starts at the ion. */
export function motion(sheet, x, y, long, r = 10) {
  const side = Math.sign(long);
  sheet.line(x + side * (r + 2), y, x + long - side * 6, y, { stroke: INK, "stroke-width": 1.8 });
  head(sheet, x + long, y, side, 9, 4.5, INK);
}

const thick = ([x0, x1], y, w, h, long) => {
  const neck = x1 - Math.sign(x1 - x0) * long;
  return `${x0},${y - w} ${neck},${y - w} ${neck},${y - h} ${x1},${y} ${neck},${y + h} ${neck},${y + w} ${x0},${y + w}`;
};

/** The electric field: a dashed arrow. */
export function field(sheet, [x0, x1], y) {
  const side = Math.sign(x1 - x0);
  sheet.line(x0, y, x1 - side * 11, y, { stroke: INK, "stroke-width": 2, "stroke-dasharray": "8 6" });
  head(sheet, x1, y, side, 13, 5.5, INK);
}

/** A force on a body: a heavy arrow from a dot at the body's centre. */
export function force(sheet, x, y, long, colour = INK) {
  const side = Math.sign(long);
  sheet.add("circle", { cx: x, cy: y, r: 5, fill: colour });
  sheet.line(x, y, x + long - side * 13, y, { stroke: colour, "stroke-width": 4 });
  head(sheet, x + long, y, side, 15, 8, colour);
}

/** An analyte: a large sphere, or its dashed outline where none is in the solve. */
export const analyte = (sheet, x, y, r, { absent = false, ...rest } = {}) =>
  sheet.add("circle", { cx: x, cy: y, r, fill: absent ? "none" : "#dfe2e9", stroke: INK, "stroke-width": 2, "stroke-dasharray": absent ? "7 5" : undefined, ...rest });

/** A further ion: drawn as the salt's own ions are, with a second outline. */
export function further(sheet, sign, x, y, r = 10) {
  ion(sheet, sign, x, y, r);
  sheet.add("circle", { cx: x, cy: y, r: r + 4, fill: "none", stroke: sign > 0 ? CATION : ANION, "stroke-width": 1.6 });
}

/** A dilute species or a proton: a small dot without a sign. */
export const dot = (sheet, x, y, r = 5) => sheet.add("circle", { cx: x, cy: y, r, fill: WATER });

/** An electric current: a thick solid arrow, the way that positive charge is carried. */
export const current = (sheet, along, y, w = 5) => sheet.add("polygon", { points: thick(along, y, w, w * 2.5, w * 4), fill: INK });

/** The water's flow: a hollow arrow. */
export const water = (sheet, along, y, w = 5) => sheet.add("polygon", { points: thick(along, y, w, w * 2.5, w * 4), fill: PANEL, stroke: WATER, "stroke-width": 2, "stroke-linejoin": "round" });

/** The order of steps, which is none of the other arrows: a grey line through points, open head. */
export function onward(sheet, points, dash) {
  const look = { stroke: MUTED, "stroke-width": 2.4 };
  sheet.curve(points, { ...look, "stroke-dasharray": dash });
  const [[xa, ya], [x, y]] = points.slice(-2);
  const [across, down] = [Math.sign(x - xa), Math.sign(y - ya)];
  const back = (side) => [x - across * 9 + down * side * 8, y - down * 9 + across * side * 8];
  sheet.curve([back(-1), [x, y], back(1)], look);
}

/** Draw a resistor centred on ``x``, with its leads to the ends of ``from`` and ``to``. */
export function resistor(sheet, x, y, wide, colour, high = 9) {
  const step = wide / 12;
  const points = [[x - wide / 2, y]];
  for (let i = 0; i < 6; i += 1) points.push([x - wide / 2 + step * (2 * i + 1), y + (i % 2 ? high : -high)]);
  points.push([x + wide / 2, y]);
  sheet.curve(points, { stroke: colour, "stroke-width": 2.6, "stroke-linejoin": "miter", "stroke-linecap": "butt" });
}

/** Draw a chain of resistors from ``x0`` to ``x1``; ``parts`` hold the centre, the width and, if set, the height of each. */
export function chain(sheet, [x0, x1], y, parts, colour) {
  let from = x0;
  for (const [x, wide, high] of parts) {
    sheet.line(from, y, x - wide / 2, y, { stroke: colour, "stroke-width": 2.6 });
    resistor(sheet, x, y, wide, colour, high);
    from = x + wide / 2;
  }
  sheet.line(from, y, x1, y, { stroke: colour, "stroke-width": 2.6 });
}

/** The ground that marks the mouths' resistors as of one kind. */
const PAD = { fill: "#ece7ff", stroke: CATION, "stroke-width": 1 };

/**
 * Draw the circuit under a pore: a chain for each of ``rows``, joined at both ends.
 *
 * ``parts`` hold the centre and width of the resistors of a mouth, the interior and a mouth, and
 * ``marked`` puts one ground under every mouth's.
 */
export function circuit(sheet, { ends, parts, rows, marked = true }) {
  const [top, foot] = [rows[0].y, rows.at(-1).y];
  if (marked) for (const [x] of [parts[0], parts.at(-1)]) sheet.rect(x - 50, top - 24, 100, foot - top + 48, { ...PAD, rx: 6 });
  for (const { y, colour, name } of rows) {
    chain(sheet, ends, y, parts, colour);
    if (name) sheet.text(ends[0] - 16, y + sheet.size * 0.36, name, { anchor: "end", weight: 600 });
  }
  for (const x of ends) {
    if (foot > top) sheet.line(x, top - 1.3, x, foot + 1.3, { stroke: INK, "stroke-width": 2.6 });
    sheet.add("circle", { cx: x, cy: (top + foot) / 2, r: 4.5, fill: INK });
  }
}

/** Write what the ground of the mouths' resistors stands for, centred on ``x``. */
export function mouths(sheet, x, y, words) {
  const from = x - (sheet.measure(words, { weight: 600 }) + 34) / 2;
  sheet.rect(from, y - 15, 24, 18, { ...PAD, rx: 4 });
  sheet.text(from + 34, y, words, { weight: 600 });
}

/** Name the pore's interior and its two mouths, inside the cut. */
export function parted(sheet, slab, axis) {
  const y = axis + sheet.size * 0.36;
  sheet.text((slab[0] + slab[1]) / 2 + 22, y, "pore interior", { anchor: "middle", weight: 600 });
  sheet.text(slab[0] - 12, y, "mouth", { anchor: "end", weight: 600 });
  sheet.text(slab[1] + 12, y, "mouth", { weight: 600 });
}

/** Write the drawing's status at its lower right corner, where every diagram has it. */
export const status = (sheet, height, word = "Schematic") => sheet.text(sheet.width, height - 4, word, { anchor: "end", fill: MUTED });

/** A thin line from a label to what it names. */
export const leader = (sheet, x0, y0, x1, y1) => sheet.line(x0, y0, x1, y1, { stroke: EDGE, "stroke-width": 1.2 });
