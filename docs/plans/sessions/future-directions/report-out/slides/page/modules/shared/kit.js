// What the drawings of the slides share: the upright pore with cis on top, ions, arrows, resistors,
// tiles of solved fields, plots and colour bars. A drawing is made at the slide's own pixels.

import { EDGE, FAIL, INK, IONS, MUTED, PANEL, RAMP, SERIES, Sheet, axisBelow, axisLeft, element, hatch, linear, logarithmic, number, widthOf, wrapped } from "./draw.js";

export const LIQUID = "#eef7fa";
export const SOLID = "#d3d6de";
export const SOLID_EDGE = "#8d93a1";
export const FLOW = "#007fa3";
export const TEAL = "#00607d"; // for words in the teal of FLOW on a tinted ground
export const FLOW_PALE = "#dcf0f5";
export const BODY = "#c9cdd8"; // the sphere that stands for an analyte
export const [NA, CL] = IONS;
export const TYPE = 18;

/** Start a drawing at the size that the slide gives it. */
export function sheet({ width, height, title, description }) {
  const made = new Sheet({ width, size: TYPE, title, description });
  made.height = height;
  return made;
}

/** Fix the height to the slide's and hand the drawing over. */
export const done = (s) => s.finish(s.height);

/** Set a picture from ``pictures/`` at its place. */
export const tile = (s, name, x, y, width, height) =>
  s.add("image", { href: `pictures/${name}.png`, x, y, width, height, preserveAspectRatio: "none" });

/** Draw an arrow with a filled head; ``both`` puts a head at either end. */
export function arrow(s, x1, y1, x2, y2, { colour = INK, width = 3, head = width * 3.4, both = false, dash, opacity } = {}) {
  const length = Math.hypot(x2 - x1, y2 - y1);
  const [ux, uy] = [(x2 - x1) / length, (y2 - y1) / length];
  const tip = (x, y, way) => {
    const [bx, by] = [x - way * ux * head, y - way * uy * head];
    const half = head * 0.48;
    s.add("polygon", { points: [[x, y], [bx - uy * half, by + ux * half], [bx + uy * half, by - ux * half]].map((p) => p.map((v) => v.toFixed(2)).join()).join(" "), fill: colour, opacity });
  };
  const [a, b] = [both ? head * 0.8 : 0, head * 0.8];
  s.line(x1 + ux * a, y1 + uy * a, x2 - ux * b, y2 - uy * b, { stroke: colour, "stroke-width": width, "stroke-dasharray": dash, opacity });
  tip(x2, y2, 1);
  if (both) tip(x1, y1, -1);
}

/** Draw a wide arrow whose body can hold no word: the flow of the water. */
export function stream(s, x, y1, y2, { colour = FLOW, width = 26, fill = FLOW_PALE } = {}) {
  const way = Math.sign(y2 - y1);
  const neck = y2 - way * width * 0.9;
  const [a, b] = [width * 0.28, width * 0.62];
  s.add("path", { d: `M${x - a} ${y1}V${neck}H${x - b}L${x} ${y2}L${x + b} ${neck}H${x + a}V${y1}Z`, fill, stroke: colour, "stroke-width": 2, "stroke-linejoin": "round" });
}

/** Draw an ion: a ball with its sign. */
export function ion(s, x, y, kind, r = 13, attributes = {}) {
  const colour = kind === "na" ? NA : CL;
  s.group(attributes, () => {
    s.add("circle", { cx: x, cy: y, r, fill: colour });
    const a = r * 0.52;
    s.line(x - a, y, x + a, y, { stroke: PANEL, "stroke-width": r * 0.2 });
    if (kind === "na") s.line(x, y - a, x, y + a, { stroke: PANEL, "stroke-width": r * 0.2 });
  });
}

/** Draw the wall's fixed charge: bare minus signs just inside the solid, on one side or both. */
export function signs(s, left, right, top, bottom, { pitch = 26, long = 11 } = {}) {
  const count = Math.max(2, Math.round((bottom - top) / pitch));
  for (let i = 0; i < count; i += 1) {
    const y = top + ((i + 0.5) * (bottom - top)) / count;
    if (left !== null) s.line(left - long - 5, y, left - 5, y, { stroke: INK, "stroke-width": 2.4 });
    if (right !== null) s.line(right + 5, y, right + long + 5, y, { stroke: INK, "stroke-width": 2.4 });
  }
}

/**
 * Draw a pore cut along its axis, upright, with electrolyte round the membrane.
 *
 * ``box`` is the whole picture, ``half`` the lumen's half-width in px, and ``top`` and ``bottom``
 * the membrane's faces. It returns the places that a drawing needs.
 */
export function pore(s, [x, y, width, height], { half, top, bottom, charged = true, liquid = LIQUID, frame = true, solid = SOLID, pitch, axis = false }) {
  const middle = x + width / 2;
  if (liquid) s.rect(x, y, width, height, { fill: liquid });
  for (const [a, b] of [[x, middle - half], [middle + half, x + width]]) {
    if (solid) s.rect(a, top, b - a, bottom - top, { fill: solid });
    const face = a === x ? b : a;
    const far = a === x ? a : b;
    s.add("path", { d: `M${far} ${top}H${face}V${bottom}H${far}`, fill: "none", stroke: INK, "stroke-width": 1.8 });
  }
  if (charged) signs(s, middle - half, middle + half, top + 4, bottom - 4, { pitch });
  if (axis) s.line(middle, y, middle, y + height, { stroke: INK, "stroke-width": 1.3, "stroke-dasharray": "12 4 3 4" });
  if (frame) s.rect(x, y, width, height, { fill: "none", stroke: EDGE });
  return { middle, left: middle - half, right: middle + half, top, bottom, x, y, width, height };
}

/** Draw a resistor's zigzag from one height to another. */
export function resistor(s, x, y1, y2, { colour = INK, amplitude = 9, turns = 5, width = 3, opacity } = {}) {
  const points = [[x, y1]];
  const step = (y2 - y1) / (turns * 2);
  for (let i = 0; i < turns * 2; i += 1) points.push([x + (i % 2 ? -amplitude : amplitude), y1 + (i + 0.5) * step]);
  points.push([x, y2]);
  s.curve(points, { stroke: colour, "stroke-width": width, opacity });
}

/** Write a label on a ground of its own, so that a field behind it leaves it legible. */
export function tag(s, x, y, text, { anchor = "start", size = TYPE, weight, fill = INK, ground = PANEL, opacity = 0.88 } = {}) {
  const wide = widthOf(text, size, { weight });
  const from = anchor === "middle" ? x - wide / 2 : anchor === "end" ? x - wide : x;
  s.rect(from - 5, y - size * 0.98, wide + 10, size * 1.32, { fill: ground, opacity, rx: 3 });
  s.text(x, y, text, { anchor, size, weight, fill });
}

/** Draw a thin line from a label to what it names, with a dot at its end. */
export function leader(s, x1, y1, x2, y2, colour = INK) {
  s.line(x1, y1, x2, y2, { stroke: colour, "stroke-width": 1.3 });
  s.add("circle", { cx: x2, cy: y2, r: 3.4, fill: colour });
}

/** Fetch pictures that a control will show, so that they stand there at once. */
export const fetched = (...names) => names.map((name) => Object.assign(new Image(), { src: `pictures/${name}.png` }));

/** Draw a scale bar with its label above it. */
export function scaleBar(s, x, y, length, text) {
  s.line(x, y, x + length, y, { stroke: INK, "stroke-width": 3.4 });
  s.text(x + length / 2, y - 8, text, { anchor: "middle" });
}

/** Draw a colour bar that lies on its side, with its ticks. */
export function colourBar(s, x, y, width, colours, ticks, scale, { height = 12, label = String } = {}) {
  const id = `bar-${colours.join("").replaceAll("#", "")}-${Math.round(x)}-${Math.round(y)}`;
  const shades = element("linearGradient", { id });
  colours.forEach((colour, i) => shades.append(element("stop", { offset: i / (colours.length - 1), "stop-color": colour })));
  const defs = element("defs");
  defs.append(shades);
  s.root.append(defs);
  s.rect(x, y, width, height, { fill: `url(#${id})`, stroke: EDGE, "stroke-width": 0.8 });
  for (const tick of ticks) {
    const at = x + scale(tick) * width;
    s.line(at, y + height, at, y + height + 5, { stroke: EDGE });
    s.text(at, y + height + 6 + TYPE * 0.92, label(tick), { anchor: "middle", fill: MUTED, size: 17 });
  }
}

/** Draw the axes of a plot in a box and return its two scales. */
export function plot(s, [x, y, width, height], { across, along, ticks, rungs, label, rung, title, above, log = false, wide = false, grid = true, ground }) {
  if (ground) s.rect(x, y, width, height, { fill: ground });
  const u = (wide ? logarithmic : linear)(across, [x, x + width]);
  const v = (log ? logarithmic : linear)(along, [y + height, y]);
  axisLeft(s, v, rungs, { x0: x, x1: x + width, y0: y, y1: y + height, label: rung });
  if (above) s.text(x, y - TYPE * 0.75, above, { weight: 600 });
  axisBelow(s, u, ticks, { x0: x, x1: x + width, y: y + height, title, label, grid: grid ? y : undefined });
  return { u, v };
}

/** Draw several lines of text centred on a place. */
export function centred(s, x, y, lines, options = {}) {
  const step = (options.size ?? TYPE) * 1.3;
  lines.forEach((line, i) => s.text(x, y + (i - (lines.length - 1) / 2) * step + (options.size ?? TYPE) * 0.35, line, { anchor: "middle", ...options }));
}

/** Draw a card with rounded corners. */
export const card = (s, x, y, width, height, attributes = {}) =>
  s.rect(x, y, width, height, { fill: PANEL, stroke: EDGE, "stroke-width": 1.2, rx: 8, ...attributes });

/** Draw what ``draw`` draws, and show of it only what lies inside a box. */
let windows = 0;
export function inside(s, [x, y, width, height], draw) {
  windows += 1;
  const id = `window-${windows}`;
  const window = element("clipPath", { id });
  window.append(element("rect", { x, y, width, height }));
  const defs = element("defs");
  defs.append(window);
  s.root.append(defs);
  return s.group({ "clip-path": `url(#${id})` }, draw);
}

/** Draw a dimension: a line with a bar at either end. */
export function span(s, x1, y1, x2, y2, colour = INK) {
  s.line(x1, y1, x2, y2, { stroke: colour, "stroke-width": 1.8 });
  const [a, b] = x1 === x2 ? [6, 0] : [0, 6];
  for (const [x, y] of [[x1, y1], [x2, y2]]) s.line(x - a, y - b, x + a, y + b, { stroke: colour, "stroke-width": 1.8 });
}

/** Write a text in lines no wider than a width, centred on a place or from its left. */
export function block(s, x, y, text, width, { anchor, size = TYPE, step = 1.28, ...options } = {}) {
  const lines = wrapped(text, size, width, options);
  lines.forEach((line, i) => s.text(x, y + i * size * step, line, { anchor, size, ...options }));
  return y + (lines.length - 1) * size * step;
}

const DARK = 0.87; // from here on a cell is dark enough for a white number

/**
 * Draw a map of rank correlations: radius across, salt down, a number in every cell.
 *
 * A cell below the limit has a heavy edge, and a cell that was not scored is hatched. ``pick`` makes
 * every cell a button.
 */
export function ranks(s, [x, y, width, height], cells, { value, floor, title, rows = true, columns = true, size = 19, chosen, pick }) {
  const radii = [...new Set(cells.map((each) => each.radius_nm))].sort((a, b) => a - b);
  const salts = [...new Set(cells.map((each) => each.concentration_M))].sort((a, b) => a - b);
  const [w, h] = [width / radii.length, height / salts.length];
  const lined = hatch(s, `unscored-${Math.round(x)}`, "#a9aeb9");
  if (title) s.text(x, y - 14, title, { weight: 650, size: 20 });
  const at = ({ radius_nm: r, concentration_M: c }) => [x + radii.indexOf(r) * w, y + salts.indexOf(c) * h];
  for (const cell of cells) {
    const [a, b] = at(cell);
    const share = Math.max(0, cell[value]);
    const words = `${number(cell.radius_nm)} nm, ${number(cell.concentration_M)} M: ${number(cell[value], 2)}`;
    const given = pick ? { role: "button", tabindex: 0, "aria-label": words, "aria-pressed": chosen === cell, class: "pick" } : {};
    const made = s.group(given, () => {
      s.rect(a + 1.5, b + 1.5, w - 3, h - 3, { fill: cell.scored ? shade(share) : lined });
      const text = number(cell[value], 2);
      if (cell.scored) s.text(a + w / 2, b + h / 2 + size * 0.36, text, { anchor: "middle", size, weight: cell[value] < floor ? 700 : 400, fill: share > DARK ? PANEL : "#000000" });
      else tag(s, a + w / 2, b + h / 2 + size * 0.36, text, { anchor: "middle", size, opacity: 1 });
    });
    if (pick) {
      made.addEventListener("click", () => pick(cell, words));
      made.addEventListener("keydown", (event) => {
        if (event.key !== "Enter" && event.key !== " ") return;
        event.preventDefault();
        pick(cell, words);
      });
    }
  }
  // The edges lie over all cells, so that no neighbour covers them.
  for (const cell of cells.filter((each) => each.scored && each[value] < floor)) {
    const [a, b] = at(cell);
    s.rect(a + 2, b + 2, w - 4, h - 4, { fill: "none", stroke: FAIL, "stroke-width": 3, "pointer-events": "none" });
  }
  if (chosen) {
    const [a, b] = at(chosen);
    s.rect(a - 2, b - 2, w + 4, h + 4, { fill: "none", stroke: INK, "stroke-width": 4, "pointer-events": "none", rx: 3 });
  }
  salts.forEach((salt, i) => rows && s.text(x - 9, y + (i + 0.5) * h + 6, number(salt), { anchor: "end", fill: MUTED }));
  radii.forEach((radius, i) => columns && s.text(x + (i + 0.5) * w, y + height + 22, number(radius), { anchor: "middle", fill: MUTED }));
  if (rows) s.text(x - 9, y - 14, "NaCl, M", { anchor: "end" });
  if (columns) s.text(x + width / 2, y + height + 48, "pore radius, nm", { anchor: "middle" });
}

/** Return the shade of a correlation: white at 0, the darkest teal at 1. */
function shade(share) {
  const at = share * (RAMP.length - 1);
  const [low, high] = [RAMP[Math.floor(at)], RAMP[Math.ceil(at)]].map((colour) => [1, 3, 5].map((k) => parseInt(colour.slice(k, k + 2), 16)));
  return `rgb(${low.map((value, k) => Math.round(value + (high[k] - value) * (at % 1))).join()})`;
}

/** Explain the edge and the hatch of a map of ranks, from left to right. */
export function rankKey(s, x, y, unscored) {
  s.rect(x, y - 16, 26, 20, { fill: PANEL, stroke: FAIL, "stroke-width": 3 });
  s.text(x + 36, y, "below our limit of 0.5");
  const next = x + 36 + widthOf("below our limit of 0.5", TYPE) + 34;
  s.rect(next, y - 16, 26, 20, { fill: hatch(s, "key", "#a9aeb9"), stroke: EDGE });
  s.text(next + 36, y, unscored);
}

/** Write the key of a plot in one line that ends at ``right``: a stroke and its words, each. */
export function key(s, right, y, entries, { gap = 28, swatch = 34 } = {}) {
  let x = right;
  for (const [words, attributes] of [...entries].reverse()) {
    x -= widthOf(words, TYPE);
    s.text(x, y, words);
    x -= swatch + 8;
    s.line(x, y - 6, x + swatch, y - 6, { "stroke-width": 3.4, ...attributes });
    x -= gap;
  }
}

/** Each model of the electrolyte keeps its colour and its shape in every picture of the deck. */
export const LOOKS = {
  ePNP: { colour: SERIES[1], shape: "square" },
  consistent: { colour: SERIES[0], shape: "circle" },
  coupled: { colour: SERIES[2], shape: "up" },
  tied: { colour: SERIES[3], shape: "down" },
};
