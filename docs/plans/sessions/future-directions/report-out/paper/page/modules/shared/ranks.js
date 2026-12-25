// What the figures of Spikes 2 and 2b share: the grid of cells of Spearman's rho, and its legend.

import { FRAME, INK, MUTED, PANEL, RAMP, number } from "./draw.js";

/** The bounds of the grid's steps: 0.6 and 0.9 lie two steps apart. */
export const STEPS = [0, 0.25, 0.5, 0.65, 0.8, 0.9];

/** Return a cell's fill and the ink that reads on it. */
export function shade(rho) {
  const step = STEPS.filter((bound) => rho >= bound).length;
  return { fill: RAMP[step], ink: step >= 5 ? PANEL : INK };
}

/** The type size at which the widest of some values stands clear of its cell's outline. */
export function fitting(sheet, values, cell) {
  const widest = Math.max(...values.map((rho) => (rho === null ? 0 : sheet.measure(number(rho, 3)))));
  return sheet.size * Math.min(1, (cell - 8) / widest);
}

/**
 * Draw one model's grid: a column for each radius and a row for each concentration.
 *
 * A cell prints its rho. One that is not scored is hatched and prints its value apart, on a plain
 * patch, unless its value is null; a scored one under the floor is outlined. The numbers of a grid take one
 * size, ``type``, which figures of several grids give for all of them. ``grey`` says which cells lie
 * outside the range that is judged.
 */
export function grid(sheet, cells, value, { x, y, cell, tall, floor, hatched, type = fitting(sheet, cells.map(value), cell), rows = true, columns = true, grey = () => false }) {
  const radii = [...new Set(cells.map((each) => each.radius_nm))];
  const salts = [...new Set(cells.map((each) => each.concentration_M))];
  const size = sheet.size;
  for (const each of cells) {
    const left = x + radii.indexOf(each.radius_nm) * cell;
    const top = y + salts.indexOf(each.concentration_M) * tall;
    const rho = value(each);
    const words = rho === null ? "" : number(rho, 3);
    const said = [words && `ρ = ${words}`, !each.scored && "not scored"].filter(Boolean).join(", ");
    const tip = `${each.concentration_M} M, ${each.radius_nm} nm: ${said}`;
    const { fill, ink } = shade(rho);
    const out = grey(each);
    const under = !out && each.scored && floor !== undefined && rho < floor;
    sheet.rect(left + 1, top + 1, cell - 2, tall - 2, {
      fill: out ? FRAME : each.scored ? fill : hatched,
      stroke: under ? INK : "#bccbd1",
      "stroke-width": under ? 2.4 : 0.75,
      "data-tip": tip,
      "data-cell": `${each.concentration_M}/${each.radius_nm}`,
    });
    if (!each.scored && words) sheet.rect(left + 4, top + tall / 2 - size * 0.72, cell - 8, size * 1.44, { fill: PANEL, "data-tip": tip });
    if (words) sheet.text(left + cell / 2, top + tall / 2 + size * 0.36, words, {
      anchor: "middle",
      size: type,
      fill: out ? MUTED : each.scored ? ink : INK,
      tip,
    });
  }
  if (rows) salts.forEach((salt, i) => sheet.text(x - 7, y + (i + 0.5) * tall + size * 0.36, number(salt), { anchor: "end" }));
  const below = y + salts.length * tall;
  if (columns) radii.forEach((radius, i) => sheet.text(x + (i + 0.5) * cell, below + size * 1.2, number(radius), { anchor: "middle" }));
  return below + (columns ? size * 1.2 : 0);
}

/**
 * Draw the key of the grid's steps, of its outline and of its hatch; return the y below.
 *
 * ``stacked`` gives the key's name, its outline and its hatch a line each.
 */
export function key(sheet, { x, y, width, hatched, floor, unscored = "not scored, its value shown apart", head = "rank correlation ρ", under = `below the limit of ${floor?.toFixed(2)}`, stacked = false }) {
  const size = sheet.size;
  const names = ["below 0", ...STEPS.slice(1).map((bound, i) => `${number(STEPS[i])} to ${number(bound)}`), "0.9 to 1"];
  const box = size * 1.25;
  let [left, top] = [x, y];
  const put = (draw, words) => {
    const wide = box + 5 + sheet.measure(words) + size * 1.1;
    if (left > x && left + wide - size > x + width) {
      left = x;
      top += size * 1.75;
    }
    draw(left, top - size * 0.98);
    sheet.text(left + box + 5, top, words);
    left += wide;
  };
  sheet.text(left, top, head);
  left += head.length > 1 ? sheet.measure(head) + size : size * 1.2;
  const next = () => {
    if (stacked && left > x) [left, top] = [x, top + size * 1.75];
  };
  next();
  names.forEach((words, i) => put((a, b) => sheet.rect(a, b, box, box, { fill: RAMP[i], stroke: "#bccbd1", "stroke-width": 0.75 }), words));
  if (floor !== undefined) next();
  if (floor !== undefined) put((a, b) => sheet.rect(a + 1, b + 1, box - 2, box - 2, { fill: PANEL, stroke: INK, "stroke-width": 2.4 }), under);
  if (hatched) next();
  if (hatched) put((a, b) => sheet.rect(a, b, box, box, { fill: hatched, stroke: "#bccbd1" }), unscored);
  return top + size * 0.6;
}


