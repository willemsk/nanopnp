// A1-1, the current's slope along the wall. Each frame is one solved state, and none lies between two.

import { EDGE, FRAME, INK, MUTED, SERIES, Sheet, axisBelow, axisLeft, element, heading, linear, number, wrapped } from "./shared/draw.js";
import { ILLUSTRATION } from "./shared/animation.js";
import { MEMBRANE, fixed, leader } from "./shared/pore.js";
import { round } from "./shared/plot.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  swept: "Bias",
  wall: "Displacement of the wall",
  charge: "Charge of the wall",
  perWall: "change of the current, pA per nm of displacement and nm of wall",
  perCharge: "change of the current, pA per C/m² and nm of wall",
  axis: "position along the wall, nm",
  rim: "the rims of the two mouths",
  spike: "",
  new: "",
  still: "the other concentration",
  zero: "at 0 mV there is no current, whatever the wall: both sensitivities are zero",
};
const PANELS = [
  { key: "per_nm_of_normal_displacement_per_nm", name: "wall", unit: "perWall", colour: SERIES[0], cut: true },
  { key: "per_C_m2_per_nm", name: "charge", unit: "perCharge", colour: SERIES[2] },
];
/** Nearer than this to a rim, in nm, the wall's curve may leave its scale. */
const NEAR = 0.2;

const bias = (frame) => `${frame.bias_mV > 0 ? "+" : ""}${number(frame.bias_mV)} mV`;
const state = (frame) => `${number(frame.concentration_M)} M, ${bias(frame)}`;

/** Return the largest size of a curve, in pA, over the frames that share its scale. */
function largest(data, frame, { key, cut }) {
  const [, end] = data.membrane_nm;
  const like = data.frames.filter((each) => each.concentration_M === frame.concentration_M);
  return Math.max(...like.flatMap((each) => each[key].filter((_, i) => !cut || end - Math.abs(data.z_nm[i]) > NEAR).map(Math.abs))) * 1e12;
}

export default {
  swept: "Bias",
  frames: (data) => data.frames.length,
  frameName: (data, i) => state(data.frames[i]),
  /** The two ends of the sweep and the still frame. */
  stripFrames: (data) => [0, data.frames.findIndex((frame) => frame.bias_mV === 100), data.frames.length - 1],
  stripAcross: true,

  draw(data, { frame: at }, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const frame = data.frames[at];
    const still = frame.concentration_M !== data.frames[0].concentration_M;
    const wide = width >= 700;
    let y = 0;
    if (view.bare) sheet.text(width, view.height - 4, ILLUSTRATION, { anchor: "end", fill: MUTED });
    else y = heading(sheet, "A1-1", ILLUSTRATION);
    y += size * 1.35;
    const title = `${words.swept} ${bias(frame)} at ${number(frame.concentration_M)} M`;
    sheet.text(0, y, title, { size: size * 1.35, weight: 650 });
    const said = [words[frame.origin], still && words.still].filter(Boolean).join("; ");
    if (wide) sheet.text(sheet.measure(title, { size: size * 1.35, weight: 650 }) + size, y, said, { fill: MUTED });
    else sheet.text(0, (y += size * 1.4), said, { fill: MUTED });

    // The pore's outline over the panels, whose horizontal axis is the pore's own.
    const [z0, z1] = data.membrane_nm;
    const [x0, x1] = [size * 3.6, width - size * 0.8];
    const across = linear([z0 - 0.25, z1 + 0.25], [x0, x1]);
    const [a, b] = [across(z0), across(z1)];
    y += size * 0.9;
    const [top, slab, half] = [y, size * 1.5, size * 0.85];
    sheet.rect(x0, top, x1 - x0, 2 * (slab + half), { fill: FRAME });
    for (const [from, wall, out] of [[top, top + slab, -1], [top + slab + 2 * half, top + slab + 2 * half, 1]]) {
      sheet.rect(a, from, b - a, slab, { fill: MEMBRANE });
      sheet.line(a, wall, b, wall, { stroke: INK, "stroke-width": 2 });
      for (let i = 0; i < 12; i += 1) fixed(sheet, a + ((i + 0.5) * (b - a)) / 12, wall + out * size * 0.6, -1, size * 0.24);
    }
    y = top + 2 * (slab + half);
    if (wide) {
      // One label names both rims, with a line from it to each.
      const [middle, line] = [(a + b) / 2, y + size * 0.9];
      const long = sheet.measure(words.rim) / 2 + size * 0.6;
      for (const [x, way] of [[a, -1], [b, 1]]) {
        leader(sheet, x, top + slab + 2 * half, x, line);
        leader(sheet, x, line, middle + way * long, line);
      }
      sheet.text(middle, y + size * 1.25, words.rim, { anchor: "middle" });
      y += size * 1.3;
    }

    const under = size * 3.1;
    const over = size * (wide ? 2.7 : 4.9);
    const tall = view.height ? (view.height - y - under - 2 * over - size * 1.1) / 2 : size * 9;
    PANELS.forEach((panel, i) => {
      const y0 = y + over;
      const most = largest(data, frame, panel) * (panel.cut ? 1 : 1.08);
      const up = linear([-most, most], [y0 + tall, y0]);
      const [head, unit] = [words[panel.name], words[panel.unit]];
      sheet.text(0, y0 - size * (wide ? 0.75 : wrapped(unit, size * 0.9, width).length > 1 ? 3.25 : 2.05), head, { weight: 650 });
      if (wide) sheet.text(sheet.measure(head, { weight: 650 }) + size, y0 - size * 0.75, unit);
      else {
        const lines = wrapped(unit, size * 0.9, width);
        sheet.lines(0, y0 - size * (lines.length > 1 ? 1.95 : 0.75), lines, { size: size * 0.9 });
      }
      sheet.rect(a, y0, b - a, tall, { fill: FRAME });
      axisLeft(sheet, up, round([-most, most], tall < size * 8 ? 4 : 6), { x0, x1, y0, y1: y0 + tall });
      sheet.line(x0, up(0), x1, up(0), { stroke: INK, "stroke-width": 1.2 });
      for (const x of [a, b]) sheet.line(x, y0, x, y0 + tall, { stroke: EDGE, "stroke-dasharray": "3 3" });
      const id = `${view.title}-${Math.round(width)}-${at}-${i}-window`;
      const defs = element("defs");
      const window = element("clipPath", { id });
      window.append(element("rect", { x: x0, y: y0, width: x1 - x0, height: tall }));
      defs.append(window);
      sheet.root.append(defs);
      const values = frame[panel.key].map((value) => value * 1e12);
      sheet.curve(data.z_nm.map((z, k) => [across(z), up(values[k])]), { stroke: panel.colour, "stroke-width": 2.4, "clip-path": `url(#${id})`, "data-series": panel.name });
      // The still frame's curve fills its half of a slide's panel, so the words stand in the other.
      const spare = up(0) + size * 1.2;
      // Where the curve is cut at the panel's edge the drawing says so.
      if (wide && values.some((value) => Math.abs(value) > most)) {
        const low = values.find((value) => Math.abs(value) > most) < 0;
        for (const [x, anchor, way] of [[a, "start", 1], [b, "end", -1]]) sheet.text(x + way * size * 2.9, still ? spare : low ? y0 + tall - size * 0.55 : y0 + size * 1.1, "off the scale", { anchor, fill: MUTED, halo: FRAME });
      }
      if (still) sheet.text((x0 + x1) / 2, view.height && panel.cut ? spare : y0 + size * 1.3, "another scale", { anchor: "middle", weight: 600, halo: FRAME });
      if (frame.bias_mV === 0 && i === 0) sheet.text((x0 + x1) / 2, y0 + tall * 0.3, words.zero, { anchor: "middle", weight: 600 });
      y = y0 + tall;
    });
    const end = axisBelow(sheet, across, [-3, -2, -1, 0, 1, 2, 3], { x0, x1, y, title: words.axis });
    return sheet.finish(view.height ?? end);
  },

  rows(data, { frame: at }) {
    const frame = data.frames[at];
    const pico = (value) => number(Number((value * 1e12).toPrecision(3)));
    return [
      {
        title: `The current's slope along the wall at ${state(frame)}`,
        columns: ["Position, nm", "Per nm of wall moved, pA/nm per nm", "Per unit of charge, pA per C/m² per nm"],
        rows: data.z_nm.map((z, i) => [number(z, 3), ...PANELS.map(({ key }) => pico(frame[key][i]))]),
      },
    ];
  },
};
