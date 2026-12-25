// A5b-1, Cl- beside the wall of pore P as its charge rises, by two runs. Each frame is one solve.

import { EDGE, INK, MUTED, SERIES, Sheet, axisBelow, axisLeft, hatch, heading, linear, number, wrapped } from "./shared/draw.js";
import { ILLUSTRATION } from "./shared/animation.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  none: "without stabilisation",
  sl: "with the streamline term",
  up: "Cl⁻ near the wall, mol/L",
  axis: "z along the wall, nm",
  volts: "bias",
  below: "below zero: impossible",
  failed: "Not a solution: the iterate at which the positivity gate failed",
};
const RUNS = [["none", SERIES[1]], ["sl", SERIES[0]]];
/** One scale for both charts and for every frame, in mol/L. */
const DOMAIN = [-0.05, 0.55];

const charge = ({ wall_charge_C_m2: value }) => `${number(value === 0 ? 0 : value, value === 0 ? 0 : 2)} C/m²`;
const bias = ({ bias_mV: value }) => `${value > 0 ? "+" : ""}${value} mV`;
/** The frame that a run shows: the one asked for, or its last where it stopped before. */
const shown = (run, frame) => run[Math.min(frame, run.length - 1)];

export default {
  swept: "Wall charge, then voltage",
  frames: (data) => data.runs.sl.length,
  frameName: (data, i) => `${charge(data.runs.sl[i])}, ${bias(data.runs.sl[i])}`,
  /** The start, the step on which the first run stops, and the end of the second. */
  stripFrames: (data) => [0, data.runs.none.length - 1, data.runs.sl.length - 1],
  stripAcross: false,

  draw(data, { frame }, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    let y = 0;
    if (view.bare) sheet.text(width, view.height - 4, ILLUSTRATION, { anchor: "end", fill: MUTED });
    else y = heading(sheet, "A5b-1", ILLUSTRATION);
    const gap = size * 2;
    const across = width >= 700 ? 2 : 1;
    const wide = (width - (across - 1) * gap) / across;
    const hatched = hatch(sheet, `${view.title}-${frame}`, "#d9a7a3");
    const start = y;
    RUNS.forEach(([key, colour], i) => {
      const left = across === 2 ? i * (wide + gap) : 0;
      const from = across === 2 ? start : y;
      const run = data.runs[key];
      const at = shown(run, frame);
      const [x0, x1] = [left + size * 3.4, left + wide - size * 1.1];
      const top = from + size * 4.2;
      const tall = view.height ? view.height - top - size * 8.6 : size * 11;
      sheet.text(left, from + size * 1.3, words[key], { weight: 650, size: size * 1.12 });
      const over = linear(data.membrane_nm, [x0, x1]);
      const up = linear(DOMAIN, [top + tall, top]);
      sheet.rect(x0, up(0), x1 - x0, up(DOMAIN[0]) - up(0), { fill: hatched });
      axisLeft(sheet, up, [0, 0.1, 0.2, 0.3, 0.4, 0.5], { x0, x1, y0: top, y1: top + tall });
      sheet.text(left, top - size * 0.8, words.up);
      sheet.line(x0, up(0), x1, up(0), { stroke: INK, "stroke-width": 1.6 });
      const end = axisBelow(sheet, over, [data.membrane_nm[0], -3, 0, 3, data.membrane_nm[1]], { x0, x1, y: top + tall, title: words.axis });
      // The strip's words stand over the chart as its key, where no curve of any frame reaches them.
      const from_x = x1 - sheet.measure(words.below) - size * 2.2;
      sheet.rect(from_x, top - size * 1.6, size * 1.8, size * 0.95, { fill: hatched, stroke: "#d9a7a3" });
      sheet.text(x1, top - size * 0.8, words.below, { anchor: "end" });
      const curve = at.wall_Cl_mol_m3.map((value, k) => [over(data.z_nm[k]), up(value / 1000)]);
      sheet.curve(curve, { stroke: colour, "stroke-width": 2.6, "stroke-dasharray": at.solution ? undefined : "7 4", "data-series": key });

      // How far the run has come; the one that aborts keeps its last frame and says what it is.
      const reached = `wall charge ${charge(at)}, ${words.volts} ${bias(at)}`;
      sheet.text(left, end + size * 1.2, reached, { weight: 650 });
      const lines = at.solution ? [] : wrapped(words.failed, size, wide);
      sheet.lines(left, end + size * 2.6, lines, { weight: 600, fill: INK });
      if (!at.solution) {
        const low = curve.reduce((a, b) => (b[1] > a[1] ? b : a));
        sheet.add("circle", { cx: low[0], cy: low[1], r: size * 0.6, fill: "none", stroke: INK, "stroke-width": 1.8 });
      }
      y = Math.max(y, end + size * (view.height || across === 2 ? 5.4 : 5.8));
      if (i === 0 && across === 2 && !view.bare) sheet.line(left + wide + gap / 2, start + size, left + wide + gap / 2, end, { stroke: EDGE, "stroke-opacity": 0.4 });
    });
    return sheet.finish(view.height ?? y);
  },

  rows(data, { frame }) {
    const both = RUNS.map(([key]) => shown(data.runs[key], frame));
    return [
      {
        title: `Cl⁻ along the wall, mol/L`,
        columns: ["Position, nm", ...RUNS.map(([key], i) => `${LABELS[key]}, ${charge(both[i])}, ${bias(both[i])}${both[i].solution ? "" : ", not a solution"}`)],
        rows: data.z_nm.flatMap((z, k) => (k % 5 ? [] : [[number(z), ...both.map((each) => number(each.wall_Cl_mol_m3[k] / 1000, 4))]])),
      },
    ];
  },
};
