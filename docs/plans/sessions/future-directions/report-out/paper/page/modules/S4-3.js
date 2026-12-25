// S4-3, the share of its charge that three walls have compensated, and the distortion against the
// distance to which the ions are counted.

import { EDGE, INK, MUTED, PANEL, SERIES, Sheet, axisBelow, heading, legend, linear, number, wrapped } from "./shared/draw.js";
import { bound, columns, frame, notes, whisker } from "./shared/plot.js";

const LABELS = {
  walls: ["18 sites of −1 e", "24 sites of −0.75 e, the same total charge", "18 sites of −0.75 e"],
  shares: "Charge compensated within 0.575 nm",
  distortion: "Distortion: the share at 18 sites of −1 e over that at 24 of −0.75 e, less one",
  share: "share of the wall's charge",
  axis: "distance to which the ions are counted, nm",
  threshold: "limit of 0.15",
  fixed: "0.575 nm, fixed beforehand",
  curve: "read afterwards",
  replicas: "one of five replicas",
  errors: "Standard errors: 0.004, 0.005 and 0.009.",
  rule: "A verdict allows two standard errors either way.",
  status: "registered: the three shares and the distortion at 0.575 nm; exploratory: every other distance, read after the result",
};
const FILL = "#bfe0e9";
/** A class's mark, told by its shape alone: no colour ranks one. */
const CLASSES = {
  distorts: { name: "distorts", shape: "down", fill: INK },
  undecided: { name: "undecided", shape: "diamond", fill: PANEL },
  "does not": { name: "does not distort at this charge", shape: "square", fill: PANEL },
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    const start = high ? size * 0.1 : heading(sheet, "S4-3", words.status);
    const { across } = columns(width, 2, size * 3);
    const gap = size * 3.2;
    const less = across === 1 ? width : (width - gap) * 0.43;
    const more = across === 1 ? width : width - gap - less;
    const mark = (s, { shape, fill }, x, y) => s.marker(shape, x, y, size * 0.36, { fill, stroke: INK, "stroke-width": 1.6 });
    const title = (x, top, text, wide) => sheet.lines(x, top + size, wrapped(text, size, wide, { weight: 650 }), { weight: 650 });

    // The three shares, each bar with its replicas at five heights, because they nearly coincide.
    let y = title(0, start, words.shares, less);
    y = legend(sheet, [{ name: words.replicas, swatch: size, draw: (s, x, at, wide) => s.marker("circle", x + wide / 2, at, size * 0.2, { fill: INK, stroke: "none" }) }], 0, y + size * 0.2, less);
    const [x0, x1] = [size * 0.4, less - size * 0.6];
    const share = linear([0, 1], [x0, x1]);
    const tall = size * (high ? 2 : 2.2);
    const from = y;
    data.walls.forEach((wall, i) => {
      const lines = wrapped(words.walls[i], size, less);
      y = sheet.lines(x0 + size * 0.4, y + size * 1.1, lines) - size * 0.75;
      sheet.rect(share(0), y, share(wall.share) - share(0), tall, { fill: FILL, stroke: SERIES[0], "stroke-width": 1.4 });
      wall.replicas.forEach((each, k) => sheet.marker("circle", share(each), y + (tall * (k + 0.75)) / 5.5, size * 0.17, { fill: INK, stroke: "none" }));
      sheet.text(share(Math.max(wall.share, ...wall.replicas)) + size * 0.6, y + tall / 2 + size * 0.35, number(wall.share, 3), { weight: 650 });
      y += tall + size * 0.5;
    });
    sheet.line(share(0), from, share(0), y, { stroke: EDGE });
    y = axisBelow(sheet, share, [0, 0.2, 0.4, 0.6, 0.8, 1], { x0, x1, y, title: words.share });
    const one = sheet.lines(0, y + size * 0.9, wrapped(words.errors, size, less), { fill: MUTED });

    // The distortion as one curve, whose registered point alone has its bar.
    const left = across === 1 ? 0 : less + gap;
    let top = title(left, across === 1 ? one + size * 0.4 : start, words.distortion, more);
    top = legend(sheet, Object.values(CLASSES).map((each) => ({ name: each.name, swatch: size, draw: (s, x, at, wide) => mark(s, each, x + wide / 2, at) })), left, top + size * 0.2, more);
    const strip = top + size * 0.5;
    const [a, b] = [left + size * 2.4, left + more - size * 0.8];
    const upper = strip + size * 0.9;
    const lower = high ? high - size * 5.6 : upper + size * 19;
    const at = linear([0.45, 1.5], [a, b]);
    const up = linear([0, 0.5], [lower, upper]);
    const held = data.registered;
    const end = frame(sheet, { x0: a, x1: b, y0: upper, y1: lower, across: at, up, xticks: [0.5, 0.75, 1, 1.25, 1.5], yticks: [0, 0.1, 0.2, 0.3, 0.4, 0.5], xlabel: number, ylabel: number, xtitle: words.axis, grid: false });
    bound(sheet, words.threshold, { x0: a, x1: b, y: up(data.threshold), end: true });
    sheet.line(at(held.nm), strip + size * 0.5, at(held.nm), lower, { stroke: INK, "stroke-width": 1.4 });
    sheet.curve(data.curve.filter(({ nm }) => nm >= 0.45).map(({ nm, distortion }) => [at(nm), up(distortion)]), { stroke: SERIES[0], "stroke-width": 2.6 });
    for (const each of data.marks) mark(sheet, CLASSES[each.class], at(each.nm), strip);
    sheet.text(at(held.nm) + size * 0.6, upper + size * 1.3, words.fixed, { halo: PANEL });
    whisker(sheet, [up(held.distortion - 2 * held.error), up(held.distortion + 2 * held.error)], at(held.nm), { across: false, cap: size * 0.4 });
    sheet.marker("circle", at(held.nm), up(held.distortion), size * 0.36, { fill: SERIES[0] });
    sheet.text(at(held.nm) + size * 0.8, up(held.distortion) - size * 0.3, number(held.distortion, 3), { weight: 650, halo: PANEL });
    const beside = data.curve.find(({ nm }) => nm > 0.76);
    sheet.text(at(beside.nm), up(beside.distortion) - size * 0.7, words.curve, { fill: MUTED, halo: PANEL });
    const two = sheet.lines(left, end + size * 0.9, wrapped(words.rule, size, more), { fill: MUTED });
    if (!high) return sheet.finish(Math.max(one, two));
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
