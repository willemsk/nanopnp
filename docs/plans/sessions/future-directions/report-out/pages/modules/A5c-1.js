// A5c-1, pH through the pore. Each frame is one solved bias, and nothing is drawn between two.

import { DASHES, EDGE, FRAME, INK, MUTED, SERIES, Sheet, axisBelow, axisLeft, heading, linear, number, stroke } from "./shared/draw.js";
import { ILLUSTRATION } from "./shared/animation.js";

const MODELS = [["Bf", 0], ["s=1", 1], ["s=0", 2]];
/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  Bf: "the reduction",
  "s=1": "reacting species, published rate",
  "s=0": "no reaction",
  swept: "Bias",
  steps: "iterations",
  pH: "pH on the axis",
  gap: "pH less the reduction's",
  axis: "z along the axis, nm",
};
const ORIGIN = { spike: "the spike's point", new: "a new point" };

// One scale for every frame.
const PH = [3.55, 4.1];
const GAP = [-0.05, 0.2];

const bias = (frame) => `${frame.bias_mV > 0 ? "+" : ""}${number(frame.bias_mV)} mV`;

export default {
  swept: "Bias",
  frames: (data) => data.frames.length,
  frameName: (data, i) => bias(data.frames[i]),
  /** The ends of the sweep, and the rest from which every path starts. */
  stripFrames: (data) => [0, data.frames.findIndex((frame) => frame.bias_mV === 0), data.frames.length - 1],
  stripAcross: true,

  draw(data, state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const frame = data.frames[state.frame];
    const words = { ...LABELS, ...view.labels };
    let y = 0;
    if (view.bare) sheet.text(width, view.height - 4, ILLUSTRATION, { anchor: "end", fill: MUTED });
    else y = heading(sheet, "A5c-1", ILLUSTRATION);
    y += size * 1.3;
    sheet.text(0, y, `${words.swept} ${bias(frame)}`, { size: size * 1.35, weight: 650 });
    y += size * 0.5;

    const wide = width >= 700;
    for (const [key, i] of MODELS) {
      const { origin, solver } = frame.models[key];
      const swatch = size * 2.2;
      y += size * 1.5;
      stroke(SERIES[i], DASHES[i])(sheet, 0, y - size * 0.35, swatch);
      sheet.text(swatch + 7, y, words[key]);
      const said = `${ORIGIN[origin]}; ${wide ? "converged, " : ""}${solver.iterations} ${words.steps}`;
      if (wide) sheet.text(size * (view.bare ? 25 : 20), y, said, { fill: MUTED });
      else {
        y += size * 1.3;
        sheet.text(swatch + 7, y, said, { fill: MUTED });
      }
    }

    const left = size * 3.4;
    const right = width - size * 0.8;
    const across = linear([-6, 6], [left, right]);
    const room = view.height ? view.height - y - size * 9.8 : null;
    const upper = room ? room * 0.62 : Math.min(260, Math.max(190, width * 0.3));
    const lower = room ? room * 0.38 : upper * 0.6;

    const panel = (top, tall, domain, ticks, title, label, draw) => {
      const up = linear(domain, [top + tall, top]);
      const [a, b] = data.membrane_nm;
      sheet.rect(across(a), top, across(b) - across(a), tall, { fill: FRAME });
      for (const face of [a, b]) sheet.line(across(face), top, across(face), top + tall, { stroke: EDGE, "stroke-dasharray": "3 3" });
      axisLeft(sheet, up, ticks, { x0: left, x1: right, y0: top, y1: top + tall, title, label });
      draw(up);
    };
    const curve = (up, key, i, list) =>
      sheet.curve(list.map((value, k) => [across(data.z_nm[k]), up(value)]), { stroke: SERIES[i], "stroke-dasharray": DASHES[i], "stroke-width": 2.2, "data-model": key });

    const first = y + size * 2.6;
    panel(first, upper, PH, [3.6, 3.7, 3.8, 3.9, 4.0, 4.1], words.pH, (t) => number(t, 1), (up) => {
      for (const [key, i] of MODELS) curve(up, key, i, frame.models[key].pH);
      sheet.text(across(0), first + size * 1.3, wide ? "inside the membrane" : "membrane", { anchor: "middle", fill: MUTED });
    });
    const second = first + upper + size * 2.6;
    panel(second, lower, GAP, [0, 0.1, 0.2], words.gap, (t) => number(t, 1), (up) => {
      sheet.line(left, up(0), right, up(0), { stroke: INK, "stroke-width": 1 });
      for (const [key, i] of MODELS.slice(1)) curve(up, key, i, frame.models[key].gap);
    });
    const end = axisBelow(sheet, across, [-6, -3, 0, 3, 6], { x0: left, x1: right, y: second + lower, title: words.axis });
    return sheet.finish(view.height ?? end);
  },
};
