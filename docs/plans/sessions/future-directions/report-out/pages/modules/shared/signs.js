// The pictograms of the storyboard's diagrams: a meter, a stopwatch, the rented card and the like.
// They stand for a kind of thing and carry no value.

import { EDGE, FRAME, INK, MUTED, PANEL } from "./draw.js";
import { ANION, CATION, MEMBRANE, cut, fixed, ion } from "./pore.js";

const thin = { stroke: INK, "stroke-width": 2, "stroke-linecap": "round", fill: "none" };

/** A meter: a round dial with a needle. */
export function meter(sheet, x, y, r = 26) {
  sheet.add("circle", { cx: x, cy: y, r, fill: PANEL, stroke: INK, "stroke-width": 2.2 });
  const at = (turn, k) => [x + Math.sin(turn) * r * k, y + r * 0.25 - Math.cos(turn) * r * k];
  for (const turn of [-1, -0.5, 0, 0.5, 1]) sheet.line(...at(turn, 0.72), ...at(turn, 0.88), { stroke: MUTED, "stroke-width": 1.6 });
  sheet.line(...at(0, 0), ...at(0.45, 0.82), { ...thin, "stroke-width": 2.6 });
  sheet.add("circle", { cx: x, cy: y + r * 0.25, r: 3, fill: INK });
}

/** A stopwatch, for the time of one solver step. */
export function stopwatch(sheet, x, y, r = 22) {
  sheet.rect(x - r * 0.14, y - r * 1.36, r * 0.28, r * 0.4, { fill: INK });
  sheet.rect(x - r * 0.34, y - r * 1.5, r * 0.68, r * 0.2, { fill: INK, rx: 1.5 });
  sheet.line(x + r * 0.72, y - r * 0.86, x + r * 0.92, y - r * 1.06, { ...thin, "stroke-width": 3 });
  sheet.add("circle", { cx: x, cy: y, r, fill: PANEL, stroke: INK, "stroke-width": 2.4 });
  for (let i = 0; i < 12; i += 1) {
    const turn = (i * Math.PI) / 6;
    const [a, b] = [Math.sin(turn), -Math.cos(turn)];
    sheet.line(x + a * r * 0.78, y + b * r * 0.78, x + a * r * 0.88, y + b * r * 0.88, { stroke: MUTED, "stroke-width": 1.4 });
  }
  sheet.line(x, y, x + r * 0.42, y - r * 0.5, { ...thin, "stroke-width": 2.6 });
  sheet.add("circle", { cx: x, cy: y, r: 2.6, fill: INK });
}

/** A cloud, as the outline of rented machines. */
export const cloud = (sheet, x, y, k = 1) =>
  sheet.add("path", {
    d: "M-34 18 a17 17 0 0 1 2 -34 a24 24 0 0 1 44 -8 a19 19 0 0 1 24 18 a12.5 12.5 0 0 1 -2 24 z",
    transform: `translate(${x} ${y}) scale(${k})`,
    fill: PANEL,
    stroke: INK,
    "stroke-width": 2.2,
    "stroke-linejoin": "round",
  });

/** A graphics card: a board with two fans, joined by a line to a cloud at its right. */
export function rented(sheet, x, y, k = 1) {
  const [wide, tall] = [96 * k, 48 * k];
  sheet.rect(x, y - tall / 2, wide, tall, { fill: PANEL, stroke: INK, "stroke-width": 2.2, rx: 4 });
  sheet.line(x, y - tall / 2 - 5 * k, x, y + tall / 2 + 8 * k, { ...thin, "stroke-width": 3 });
  for (const at of [0.29, 0.73]) {
    const [a, b, r] = [x + at * wide, y, 15 * k];
    sheet.add("circle", { cx: a, cy: b, r, fill: FRAME, stroke: INK, "stroke-width": 1.8 });
    for (const turn of [0, 1, 2]) {
      const way = (turn * 2 * Math.PI) / 3 + 0.4;
      sheet.line(a, b, a + Math.sin(way) * r * 0.8, b - Math.cos(way) * r * 0.8, { ...thin, "stroke-width": 1.8 });
    }
  }
  sheet.line(x + wide + 2, y, x + wide + 28 * k, y, { ...thin, "stroke-dasharray": "2 6" });
  cloud(sheet, x + wide + 66 * k, y + 2 * k, k);
}

/** A box of salt solution: a cube with its ions, and the water's molecules if asked for. */
export function solution(sheet, x, y, side, ions, { water = [], r = 9, deep = side * 0.16 } = {}) {
  sheet.add("polygon", { points: `${x},${y} ${x + deep},${y - deep} ${x + side + deep},${y - deep} ${x + side},${y}`, fill: "#eceef2", stroke: INK, "stroke-width": 1.8, "stroke-linejoin": "round" });
  sheet.add("polygon", { points: `${x + side},${y} ${x + side + deep},${y - deep} ${x + side + deep},${y + side - deep} ${x + side},${y + side}`, fill: "#dfe2e9", stroke: INK, "stroke-width": 1.8, "stroke-linejoin": "round" });
  sheet.rect(x, y, side, side, { fill: FRAME, stroke: INK, "stroke-width": 1.8 });
  for (const [a, b, turn] of water) molecule(sheet, x + a * side, y + b * side, turn);
  for (const [sign, a, b] of ions) ion(sheet, sign, x + a * side, y + b * side, r);
}

/** A molecule of water, bent, turned by an angle. */
export function molecule(sheet, x, y, turn = 0) {
  const arm = (way) => [x + Math.sin(turn + way) * 7, y - Math.cos(turn + way) * 7];
  for (const way of [-0.9, 0.9]) {
    const [a, b] = arm(way);
    sheet.line(x, y, a, b, { stroke: EDGE, "stroke-width": 2 });
    sheet.add("circle", { cx: a, cy: b, r: 2.4, fill: PANEL, stroke: EDGE, "stroke-width": 1.2 });
  }
  sheet.add("circle", { cx: x, cy: y, r: 4.2, fill: EDGE });
}

/** A charged slab with a row of bare minus signs on its right face and cations against it. */
export function slab(sheet, x, y, wide, tall, count, { r = 9, away = 16 } = {}) {
  sheet.rect(x, y, wide, tall, { fill: MEMBRANE });
  sheet.line(x + wide, y, x + wide, y + tall, { stroke: INK, "stroke-width": 2 });
  for (let i = 0; i < count; i += 1) {
    const at = y + ((i + 0.5) * tall) / count;
    fixed(sheet, x + wide - 11, at);
    ion(sheet, 1, x + wide + away + (i % 2) * r * 1.1, at, r);
  }
}

/** A warning: a triangle with an exclamation mark. */
export function warning(sheet, x, y, r = 17) {
  sheet.add("polygon", { points: `${x},${y - r} ${x + r * 1.05},${y + r * 0.8} ${x - r * 1.05},${y + r * 0.8}`, fill: "#ffe9a8", stroke: INK, "stroke-width": 2.2, "stroke-linejoin": "round" });
  sheet.line(x, y - r * 0.38, x, y + r * 0.22, { ...thin, "stroke-width": 3 });
  sheet.add("circle", { cx: x, cy: y + r * 0.53, r: 1.9, fill: INK });
}

/** A double-headed arrow without a fill, which is a change of place and none of the conventions' arrows. */
export function both(sheet, x0, y0, x1, y1, { colour = INK, open = 5, wide = 2 } = {}) {
  const long = Math.hypot(x1 - x0, y1 - y0);
  const [a, b] = [(x1 - x0) / long, (y1 - y0) / long];
  const look = { stroke: colour, "stroke-width": wide };
  sheet.line(x0, y0, x1, y1, look);
  for (const [x, y, s] of [[x0, y0, 1], [x1, y1, -1]]) {
    const wing = (k) => [x + s * a * open - k * b * open, y + s * b * open + k * a * open];
    sheet.curve([wing(-1), [x, y], wing(1)], look);
  }
}

/** A pore at rest: its ions, no arrow, and a source between the reservoirs that reads zero. */
export function atRest(sheet, { x: [x0, x1], y: [y0, y1], slab: [a, b], half, charges, r = 10 }) {
  const axis = (y0 + y1) / 2;
  const middle = (a + b) / 2;
  const top = y0 - 30;
  cut(sheet, { x: [x0, x1], y: [y0, y1], slab: [a, b], axis, half, charges });
  const wire = { stroke: INK, "stroke-width": 2, fill: "none" };
  const [left, right] = [x0 + 26, x1 - 26];
  sheet.curve([[left, y0 + 14], [left, top], [middle - 24, top]], wire);
  sheet.curve([[middle + 24, top], [right, top], [right, y0 + 14]], wire);
  for (const x of [left, right]) sheet.line(x, y0 + 14, x, y0 + 54, { stroke: INK, "stroke-width": 5 });
  sheet.rect(middle - 24, top - 24, 48, 48, { fill: PANEL, stroke: INK, "stroke-width": 2, rx: 24 });
  sheet.text(middle, top + sheet.size * 0.36, "0 V", { anchor: "middle", weight: 600 });
  // More cations than anions stand in the pore, and as many of one as of the other outside.
  const wide = b - a;
  const row = half - r - 5;
  for (const k of [0.1, 0.34, 0.6, 0.86]) ion(sheet, 1, a + k * wide, axis - row, r);
  for (const k of [0.2, 0.46, 0.74]) ion(sheet, 1, a + k * wide, axis + row, r);
  for (const k of [0.3, 0.7]) ion(sheet, -1, a + k * wide, axis, r);
  const out = (a - x0) / 2;
  for (const [sign, k, up] of [[1, 0.9, 0.42], [-1, 1.35, -0.05], [1, 1.2, -0.62], [-1, 1.3, 0.78]]) {
    ion(sheet, sign, x0 + k * out, axis + (up * (y1 - y0)) / 2, r);
    ion(sheet, -sign, x1 - k * out, axis - (up * (y1 - y0)) / 2, r);
  }
}

/** A bracket over or beside what it holds together, from ``a`` to ``b`` along x at ``y``. */
export const bracket = (sheet, a, b, y, deep) => sheet.curve([[a, y + deep], [a, y], [b, y], [b, y + deep]], { stroke: INK, "stroke-width": 2, "stroke-linejoin": "miter" });

export { ANION, CATION };
