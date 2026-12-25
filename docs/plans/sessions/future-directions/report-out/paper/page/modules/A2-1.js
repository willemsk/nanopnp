// A2-1, the ion cloud at the mouth. Each frame is one solved wall charge, beside the two 1D pictures.

import { INK, MUTED, Sheet, heading, legend, wrapped } from "./shared/draw.js";
import { ILLUSTRATION } from "./shared/animation.js";
import { PICTURES, bands, charge, curves, lines, picture, standing, turned } from "./shared/cloud.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  map: "Na⁺ over its bulk value around the cis mouth",
  solved: "2D reference, solved",
  V3: "original mouth term: bulk electrolyte",
  W2: "corrected mouth term: raised",
  curve: "Na⁺ over its bulk value, on the axis",
  names: { solved: "2D reference", V3: "original mouth term", W2: "corrected mouth term" },
  axis: "position along the axis, nm; the cis mouth is at +3",
};

export default {
  swept: "Wall charge",
  frames: (data) => data.frames.length,
  frameName: (data, i) => charge(data.frames[i]),
  stripFrames: (data) => [0, data.frames.findIndex((frame) => frame.wall_charge_C_m2 === -0.03), data.frames.length - 1],
  stripAcross: false,

  /** ``state.pictures`` names the pictures that a slide shows, on their side. */
  draw(data, state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const frame = data.frames[state.frame];
    const labels = { ...LABELS, ...view.labels };
    if (state.pictures) return turned(sheet, data, frame, state.pictures, labels, view.height);
    let y = heading(sheet, "A2-1", ILLUSTRATION);
    y += size * 1.3;
    sheet.text(0, y, `Wall charge ${charge(frame)}`, { size: size * 1.35, weight: 650 });
    y += size * 1.5;
    y = sheet.lines(0, y, wrapped(standing(frame), size, width), { fill: MUTED }) - size * 1.35;

    y += size * 2;
    sheet.text(0, y, labels.map);
    y += size * 1.6;
    y = legend(sheet, bands(data, size), 0, y, width, 1);

    // Three pictures of one window, the section mirrored about the axis.
    const across = width >= 700 ? 3 : 1;
    const gap = size * 1.4;
    const [reach, top] = data.window_nm;
    const available = (width - (across - 1) * gap) / across;
    const room = view.height && across === 3 ? view.height - y - size * 14.5 : Infinity;
    const scale = Math.min(available / (2 * reach), room / top, across === 3 ? Infinity : (width * 0.8) / (2 * reach));
    const half = data.membrane_nm[1];
    const step = across === 3 ? available + gap : 0;
    PICTURES.forEach((key, i) => {
      const x = across === 3 ? i * step : 0;
      const head = across === 3 ? y + size * 1.2 : y + size * 1.2 + i * (top * scale + size * 2.6);
      sheet.text(x, head, labels[key], { weight: 650 });
      const box = head + size * 0.7;
      const centre = x + reach * scale;
      const matrix = (side) => `${side * scale} 0 0 ${-scale} ${centre} ${box + top * scale}`;
      picture(sheet, `${view.title}-${Math.round(width)}-${i}-window`, frame.bands[key], { x, y: box, wide: 2 * reach * scale, tall: top * scale }, matrix, key);
      const inside = box + (top - half / 2) * scale + size * 0.35;
      sheet.text(x + (reach + 1) * scale + size * 0.5, inside, "membrane", { fill: INK });
      // A bar of 2 nm gives the pictures their scale.
      sheet.line(x + size * 0.7, box + size * 0.9, x + size * 0.7 + 2 * scale, box + size * 0.9, { stroke: INK, "stroke-width": 2 });
      sheet.text(x + size * 0.7, box + size * 2.2, "2 nm");
    });
    y += across === 3 ? size * 1.9 + top * scale : 3 * (top * scale + size * 2.6);

    y += size * 1.9;
    sheet.text(0, y, labels.curve);
    const beside = width >= 560;
    if (!beside) y += size * 1.6;
    const start = beside ? sheet.measure(labels.curve) + size * 2 : 0;
    y = legend(sheet, lines(PICTURES, labels.names), start, y, width - start);
    const plot = y + size * 0.3;
    const tall = view.height ? Math.max(size * 6, view.height - plot - size * 3.6) : Math.min(230, Math.max(170, width * 0.24));
    const words = width >= 560 ? "inside the membrane" : "membrane";
    return sheet.finish(curves(sheet, data, frame, PICTURES, { x0: size * 3.2, x1: width - size * 0.8, y0: plot, y1: plot + tall, title: labels.axis, words }));
  },
};
