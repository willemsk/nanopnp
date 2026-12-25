// What the static figures of the spikes share: a series with its markers, a bar with its whisker,
// a plot's frame, and the notes under a drawing. It places what a table holds and computes nothing.

import { EDGE, INK, MUTED, PANEL, SERIES, axisBelow, axisLeft, wrapped } from "./draw.js";

/** The style of a series: a colour, a dash and a marker, so that none is told by colour alone. */
export const STYLE = {
  judged: { colour: SERIES[0], dash: "", shape: "circle" },
  v1: { colour: SERIES[1], dash: "7 4", shape: "square" },
  third: { colour: SERIES[2], dash: "2 4", shape: "up" },
  fourth: { colour: SERIES[3], dash: "9 3 2 3", shape: "down" },
};

/** Return the left edge and the width of each of a figure's columns, one where it is narrow. */
export function columns(width, count, gap, narrow = 700) {
  const across = width < narrow ? 1 : count;
  const wide = (width - (across - 1) * gap) / across;
  return { across, wide, left: (i) => (i % across) * (wide + gap) };
}

/** Draw a plot's axes and grid, and return the y below the axis's title. */
export function frame(sheet, { x0, x1, y0, y1, across, up, xticks, yticks, xlabel, ylabel, title, xtitle, grid = true }) {
  axisLeft(sheet, up, yticks, { x0, x1, y0, y1, title, label: ylabel });
  return axisBelow(sheet, across, xticks, { x0, x1, y: y1, title: xtitle, label: xlabel, grid: grid ? y0 : undefined });
}

/** Draw a marker of a style, open where it stands apart from the marks. */
export function point(sheet, { colour, shape, r: own }, x, y, { r = sheet.size * (own ?? 0.34), open = false, ...rest } = {}) {
  return sheet.marker(shape, x, y, r, { fill: open ? PANEL : colour, stroke: open ? colour : PANEL, "stroke-width": open ? 1.8 : 1, ...rest });
}

/** Draw a series: its line and a marker at every value, open where ``open`` says. */
export function series(sheet, points, style, { open = () => false, line = true, r } = {}) {
  if (line) sheet.curve(points.map(({ x, y }) => [x, y]), { stroke: style.colour, "stroke-dasharray": style.dash, ...style.line });
  for (const each of points) point(sheet, style, each.x, each.y, { open: open(each), r });
}

/** A legend's swatch of a series: its line with its marker. */
export const swatch = (style, open = false) => (sheet, x, y, wide) => {
  if (!open) sheet.line(x, y, x + wide, y, { stroke: style.colour, "stroke-width": 2, "stroke-dasharray": style.dash, ...style.line });
  point(sheet, style, x + wide / 2, y, { open: open || style.open });
};

/** A legend's swatch of one marker of each style, open or as ``put`` draws it. */
export const each = (styles, put = (sheet, style, x, y) => point(sheet, style, x, y, { open: true })) => ({
  swatch: styles.length * 18,
  draw: (sheet, x, y) => styles.forEach((style, i) => put(sheet, style, x + 9 + i * 18, y)),
});

/** Draw a range as a whisker, along x or along y. */
export function whisker(sheet, [a, b], at, { across = true, cap = 4, colour = INK } = {}) {
  const line = (x1, y1, x2, y2) => sheet.line(x1, y1, x2, y2, { stroke: colour, "stroke-width": 1.3 });
  if (across) {
    line(a, at, b, at);
    for (const x of [a, b]) line(x, at - cap, x, at + cap);
  } else {
    line(at, a, at, b);
    for (const y of [a, b]) line(at - cap, y, at + cap, y);
  }
}

/** Draw a registered bound as a line with its words at its end, above it. */
export function bound(sheet, words, { x0, x1, y, end = false, below = false }) {
  sheet.line(x0, y, x1, y, { stroke: INK, "stroke-width": 1.6, "stroke-dasharray": "10 4" });
  sheet.text(end ? x1 : x0 + 6, y + sheet.size * (below ? 1.15 : -0.45), words, { anchor: end ? "end" : undefined, halo: PANEL });
}

/** Write the notes that a figure must carry, under the drawing, and return the y below. */
export function notes(sheet, y, lines) {
  let top = y + sheet.size * 1.2;
  for (const line of lines) top = sheet.lines(0, top, evened(sheet, line), { fill: MUTED }) + sheet.size * 0.15;
  return top;
}

/** Break a note; on a slide its last line holds more than one word, in no more lines. */
function evened(sheet, text) {
  const found = wrapped(text, sheet.size, sheet.width);
  if (!sheet.bare || found.length < 2 || found.at(-1).includes(" ")) return found;
  for (let width = sheet.width - sheet.size; width > sheet.width * 0.7; width -= sheet.size) {
    const tried = wrapped(text, sheet.size, width);
    if (tried.length > found.length) break;
    if (tried.at(-1).includes(" ")) return tried;
  }
  return found;
}

/** Return about ``count`` round ticks inside a domain, and two at least, so that the axis has a scale. */
export function round([d0, d1], count = 5) {
  const rough = (d1 - d0) / count;
  const base = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 5, 10].map((each) => each * base).find((each) => each >= rough * 0.999);
  const found = [];
  for (let k = Math.ceil(d0 / step - 1e-9); k * step <= d1 + step * 1e-9; k += 1) found.push(Number((k * step).toPrecision(6)));
  return found.length < 2 ? round([d0, d1], count + 1) : found;
}

export { EDGE, INK, MUTED };
