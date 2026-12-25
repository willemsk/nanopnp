// D2-04, the filter test: how recall counts the pores that a filter keeps.

import { EDGE, FRAME, INK, PANEL, SERIES, Sheet, wrapped } from "./shared/draw.js";
import { MEMBRANE, status } from "./shared/pore.js";

const COUNT = 20;
const [BEST, NEAR] = [SERIES[0], SERIES[2]];

/** What is followed from the full model's order to the 1D model's: a place, a place, its kind. */
const FOLLOWED = [
  { from: 0, to: 1, kind: "best" },
  { from: 1, to: 9, kind: "best" },
  { from: 2, to: 4, kind: "near" },
];
const KEPT = 6;

/** The 1D model's order: the followed pores at their places, and the others in turn. */
const second = Array(COUNT).fill(null);
FOLLOWED.forEach(({ from, to }) => (second[to] = from));
const others = [4, 3, 6, 5, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15, 18, 17, 19];
second.forEach((held, i) => held === null && (second[i] = others.shift()));

/** Half of a pore's opening, which is only drawn. */
const half = (pore) => 2.5 + ((pore * 7) % 5) * 1.3;

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const aside = 300;
    const pitch = (width - aside - 50) / COUNT;
    const x = (i) => (i + 0.5) * pitch;
    const [one, two] = [size * 5.2, size * 13];
    const kinds = Object.fromEntries(FOLLOWED.map(({ from, kind }) => [from, kind]));

    // What the filter keeps stands on one ground, so that no line crosses a bracket's edge.
    const box = { left: 2, right: KEPT * pitch - 2, top: two - 28, foot: two + 28 };
    sheet.rect(box.left, box.top, box.right - box.left, box.foot - box.top, { fill: "#ece7ff", rx: 6 });
    for (const { from, to, kind } of FOLLOWED) sheet.line(x(from), one + 19, x(to), two - 19, { stroke: kind === "best" ? BEST : NEAR, "stroke-width": 2.4, "stroke-dasharray": kind === "best" ? "" : "7 4" });

    const pore = (which, at, y) => {
      const kind = kinds[which];
      if (kind === "best") sheet.add("circle", { cx: at, cy: y, r: 18.5, fill: PANEL, stroke: BEST, "stroke-width": 2.6 });
      if (kind === "near") sheet.marker("diamond", at, y, 18.5, { fill: PANEL, stroke: NEAR, "stroke-width": 2.6 });
      const [w, h] = kind === "near" ? [14, 20] : [18, kind ? 24 : 30];
      const open = half(which);
      sheet.rect(at - w / 2, y - h / 2, w, h, { fill: FRAME });
      for (const [top, foot] of [[y - h / 2, y - open], [y + open, y + h / 2]]) sheet.rect(at - w / 2, top, w, foot - top, { fill: MEMBRANE, stroke: EDGE, "stroke-width": 0.8 });
    };
    for (let i = 0; i < COUNT; i += 1) {
      pore(i, x(i), one);
      pore(second[i], x(i), two);
    }

    sheet.text(0, size * 1.1, "full model's order", { weight: 600 });
    const bracket = (from, to, y, side) => sheet.curve([[from, y + side * 8], [from, y], [to, y], [to, y + side * 8]], { stroke: INK, "stroke-width": 2 });
    // Over the first two pores, and over the third.
    const names = one - 30;
    bracket(x(0) - 17, x(1) + 17, names, 1);
    sheet.text(x(0) - 17, names - size * 0.6, "best: top tenth", { weight: 600, fill: BEST });
    sheet.line(x(2), names + 8, x(2) + 24, names - 3, { stroke: INK, "stroke-width": 1.4 });
    sheet.text(x(2) + 30, names + size * 0.2, "near-best", { weight: 600, fill: "#006782" });
    bracket(box.left, box.right, box.foot + 14, -1);
    sheet.text(box.left, box.foot + 14 + size * 1.5, "kept: 1D model's top three tenths", { weight: 600 });
    const large = size * 1.25;
    sheet.text(x(8), box.foot + 14 + size * 4.6, "recall: (1 best + 1 near-best) of 2", { weight: 650, size: large, anchor: "middle" });

    const left = width - aside;
    sheet.line(left - 26, 4, left - 26, high - size * 2.6, { stroke: EDGE });
    let y = size * 1.1;
    // The three goals, each with a rule between them; "best by" stands before the first alone.
    ["best by: conductance over its bulk value", "cation's share of current", "that share among pores conducting at least the median"].forEach((goal, i) => {
      if (i) sheet.line(left, y - size * 1.5, width, y - size * 1.5);
      y = sheet.lines(left, y + (i ? size * 0.5 : 0), wrapped(goal, size * 1.1, aside), { size: size * 1.1 }) + size * 1.4;
    });
    status(sheet, high);
    return sheet.finish(high);
  },
};
