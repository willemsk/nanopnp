// The scatter of a 1D model against the 2D reference, which Spikes 2 and 2b share.

import { EDGE, INK, MUTED, PANEL, decades, linear, logarithmic, number, power, wrapped } from "./draw.js";

/** One hue from light to dark and a shape for each concentration, the lowest first. */
const SHADES = ["#8cc6d4", "#4aa5bb", "#007fa3", "#045a73", "#03313f"];
const SHAPES = ["circle", "square", "diamond", "up", "down"];

export const salt = (i) => ({ shape: SHAPES[i], fill: SHADES[i] });

const TITLES = { "G/V0": "G/V0", "t+": "t₊", Q: "Q in size, m³/s" };

/**
 * Draw the scatter and return the y below its axes.
 *
 * ``points`` hold ``x`` (the reference), ``y`` (the model), ``salt`` and ``tip``. A logarithmic axis
 * draws the size of a value and an open marker where it is negative, and gives zeros a rail of
 * their own at the axis's foot. ``hollow`` draws every marker as its outline, so that points that lie
 * on one another can all be seen, and ``fine`` says which of them take a smaller and thinner one.
 */
export function scatter(sheet, points, { x, y, wide, tall, observable, model, index, ringed, reference = "2D reference", axes, hollow, fine }) {
  const size = sheet.size;
  const log = observable !== "t+";
  const left = x + size * 3.6;
  const right = x + wide - 6;
  const foot = y + tall;
  const zeros = log && points.some((each) => each.y === 0);
  const rail = zeros ? size * 1.7 : 0;
  const all = (key) => points.map((each) => (log ? Math.abs(each[key]) : each[key])).filter((v) => !log || v > 0);
  const spread = (values) => {
    const [low, high] = [Math.min(...values), Math.max(...values)];
    return log ? [low / 1.35, high * 1.35] : [Math.min(0, low - 0.04), Math.max(1, high + 0.04)];
  };
  const both = [...all("x"), ...all("y")];
  const across = (log ? logarithmic : linear)(spread(index ? all("x") : both), [left, right]);
  const up = (log ? logarithmic : linear)(spread(index ? all("y") : both), [foot - rail, y]);

  const ticks = (scale) => {
    if (log) {
      const found = decades(scale.domain);
      if (found.length < 3) {
        const steps = found.concat(found[0] - 1).flatMap((e) => [1, 2, 5].map((k) => Number((k * 10 ** e).toPrecision(1))));
        const inside = steps.filter((t) => t >= scale.domain[0] && t <= scale.domain[1]).sort((a, b) => a - b);
        if (scale.domain[0] > 1e-3) return inside.map((t) => ({ at: t, words: number(t) }));
      }
      const step = Math.ceil(found.length / 5);
      return found.filter((_, i) => i % step === 0).map((e) => ({ at: 10 ** e, words: power(e) }));
    }
    const [low, high] = scale.domain;
    const step = high - low > 3 ? 2 : 0.25;
    const found = [];
    for (let t = Math.ceil(low / step) * step; t <= high; t += step) found.push({ at: t, words: number(t) });
    return found;
  };
  for (const { at, words } of ticks(up)) {
    sheet.line(left, up(at), right, up(at));
    sheet.text(left - 6, up(at) + size * 0.35, words, { anchor: "end", fill: MUTED });
  }
  for (const { at, words } of ticks(across)) {
    sheet.line(across(at), y, across(at), foot);
    sheet.text(across(at), foot + size * 1.25, words, { anchor: "middle", fill: MUTED });
  }
  if (zeros) {
    sheet.line(left, foot - rail * 0.45, right, foot - rail * 0.45, { "stroke-dasharray": "2 3", stroke: EDGE });
    sheet.text(left - 6, foot - rail * 0.45 + size * 0.35, "0", { anchor: "end", fill: MUTED });
  }
  sheet.line(left, y, left, foot, { stroke: EDGE });
  sheet.line(left, foot, right, foot, { stroke: EDGE });
  if (!index) {
    const low = Math.max(across.domain[0], up.domain[0]);
    const high = Math.min(across.domain[1], up.domain[1]);
    sheet.line(across(low), up(low), across(high), up(high), { stroke: INK, "stroke-width": 1.4, "stroke-dasharray": "6 4" });
  }
  for (const each of points) {
    const { shape, fill } = salt(each.salt);
    const negative = log && (each.x < 0 || each.y < 0);
    const at = log ? Math.abs(each.y) : each.y;
    const top = log && at === 0 ? foot - rail * 0.45 : up(at);
    const side = across(log ? Math.abs(each.x) : each.x);
    if (ringed?.(each)) sheet.marker("circle", side, top, size * 0.5, { fill: "none", stroke: INK, "stroke-width": 1.1 });
    const thin = hollow && fine?.(each);
    sheet.marker(shape, side, top, size * (thin ? 0.16 : 0.25), {
      fill: hollow ? "none" : negative ? PANEL : fill,
      stroke: negative || hollow ? fill : PANEL,
      "stroke-width": thin ? 0.6 : negative || hollow ? 1.4 : 0.6,
      "data-tip": each.tip,
    });
  }
  sheet.text((left + right) / 2, foot + size * 2.7, axes?.x ?? `${TITLES[observable]}, ${reference}`, { anchor: "middle" });
  const said = index ? `the index of ${TITLES[observable].split(" ")[0]}` : `${TITLES[observable]}, ${model}`;
  sheet.text(x, y - size * 0.8, axes?.y ?? said);
  return foot + size * 3;
}

/** The legend's entries for the concentrations, the line of equality and the open markers. */
export function salts(values, { open, index, hollow }) {
  const entries = values.map((value, i) => ({
    name: `${number(value)} M`,
    swatch: 10,
    draw: (sheet, x, y) => sheet.marker(salt(i).shape, x + 5, y, sheet.size * 0.34, hollow ? { fill: "none", stroke: salt(i).fill, "stroke-width": 1.6 } : { fill: salt(i).fill }),
  }));
  if (!index) {
    entries.push({
      name: "equal",
      draw: (sheet, x, y, wide) => sheet.line(x, y, x + wide, y, { stroke: INK, "stroke-width": 1.4, "stroke-dasharray": "6 4" }),
    });
  }
  if (open) {
    entries.push({
      name: "open: a negative value",
      swatch: 10,
      draw: (sheet, x, y) => sheet.marker("circle", x + 5, y, sheet.size * 0.3, { fill: PANEL, stroke: MUTED, "stroke-width": 1.4 }),
    });
  }
  return entries;
}



/** Below the bulk value by both, the points crowd along the line of equality; the ringed ones stay. */
export const crowded = (each) => each.x < 1 && each.y < 1 && !each.strongest;

/** The legend of a scatter whose markers are outlines, with its rings and its smaller markers. */
export function ringedSalts(levels, ringed) {
  const entries = salts(levels, { hollow: true });
  entries.push({
    name: ringed,
    swatch: 14,
    draw: (s, x, at) => {
      s.marker("circle", x + 7, at, s.size * 0.5, { fill: "none", stroke: INK, "stroke-width": 1.1 });
      s.marker("square", x + 7, at, s.size * 0.25, { fill: "none", stroke: "#4aa5bb", "stroke-width": 1.4 });
    },
  });
  entries.push({
    name: "smaller where both are below 1 and the points crowd",
    swatch: 10,
    draw: (s, x, at) => s.marker("up", x + 5, at, s.size * 0.16, { fill: "none", stroke: "#045a73", "stroke-width": 0.6 }),
  });
  return entries;
}

/** Write the legend's entries one under another beside the plot, and return the last one's y. */
export function beside(sheet, entries, x, y) {
  const { size, width } = sheet;
  let at = y;
  sheet.text(x, at, "Concentration", { weight: 650 });
  for (const entry of entries) {
    at += size * 1.7;
    entry.draw(sheet, x, at - size * 0.36, entry.swatch ?? size * 1.9);
    at = sheet.lines(x + size * 2.4, at, wrapped(entry.name, size, width - x - size * 2.6)) - size * 1.35;
  }
  return at;
}

/** Write a status at the lower right of a slide's drawing, on as many lines as it needs. */
export function stated(sheet, words, x, end) {
  const lines = wrapped(words, sheet.size, sheet.width - x);
  sheet.lines(sheet.width, end - 4 - (lines.length - 1) * sheet.size * 1.35, lines, { anchor: "end", fill: MUTED });
}
