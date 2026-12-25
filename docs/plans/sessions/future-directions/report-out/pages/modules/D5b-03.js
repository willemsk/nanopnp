// D5b-03, a mesh too coarse for the layer at a charged wall, and what a stabiliser smooths there.

import { EDGE, FRAME, INK, SERIES, Sheet, element, wrapped } from "./shared/draw.js";
import { CATION, MEMBRANE, fixed, ion, leader, motion, status } from "./shared/pore.js";
import { both, warning } from "./shared/signs.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const gap = 36;
    const wide = (width - gap) / 2;
    const top = size * 2.2;
    const wall = high - 78;
    const layer = 34;

    const cells = [0, 1].map((c) => {
      const x0 = c * (wide + gap);
      sheet.rect(x0, top, wide, wall - top, { fill: FRAME });
      // The layer of counter-ions is far thinner than a triangle is high.
      sheet.rect(x0, wall - layer, wide, layer, { fill: CATION, opacity: 0.17 });
      const step = wide / 3;
      const rows = [wall, wall - (wall - top) * 0.52, top];
      const mesh = { stroke: EDGE, "stroke-width": 1.8 };
      const nodes = rows.map((y, r) => Array.from({ length: r === 1 ? 5 : 4 }, (_, i) => [Math.min(x0 + wide, Math.max(x0, x0 + (r === 1 ? i - 0.5 : i) * step)), y]));
      for (const [y] of [[rows[1]], [rows[2]]]) sheet.line(x0, y, x0 + wide, y, mesh);
      for (const r of [0, 2]) nodes[r].forEach(([x, y], i) => [i, i + 1].forEach((k) => sheet.line(x, y, ...nodes[1][k], mesh)));
      for (const x of [x0, x0 + wide]) sheet.line(x, top, x, wall, mesh);
      sheet.rect(x0, wall, wide, 34, { fill: MEMBRANE });
      sheet.line(x0, wall, x0 + wide, wall, { stroke: INK, "stroke-width": 2.4 });
      for (let i = 0; i < 12; i += 1) {
        const x = x0 + ((i + 0.5) * wide) / 12;
        fixed(sheet, x, wall + 13);
        ion(sheet, 1, x, wall - 14 - (i % 2) * 5, 9);
      }
      return x0;
    });

    // At the left: the warning in the lowest triangle, and what the picture's parts are.
    const [one, two] = cells;
    sheet.text(one, size, "mesh, the grid of the solve", { weight: 600 });
    leader(sheet, one + 40, size * 1.4, one + 52, top + 34);
    const heart = one + wide / 2;
    warning(sheet, heart, wall - layer - 58, 22);
    sheet.text(heart + 34, wall - layer - 50, "the solve can abort", { weight: 600, halo: FRAME });
    sheet.text(one, wall + 34 + size * 1.5, "double layer: ions held at the wall", { weight: 600 });
    leader(sheet, one + 190, wall + 34 + size * 0.5, one + 178, wall - 2);

    // At the right: an ion's path straight at the wall, smoothed along it and across it.
    const x = two + wide * 0.4;
    const from = top + 58;
    sheet.add("rect", { x: x - 60, y: top + 4, width: 120, height: wall - layer - top - 8, fill: FRAME, opacity: 0.82 });
    ion(sheet, 1, x, from, 14);
    const down = element("g", { transform: `rotate(90 ${x} ${from})` });
    sheet.into.append(down);
    const outer = sheet.into;
    sheet.into = down;
    motion(sheet, x, from, wall - layer - from - 6, 14);
    sheet.into = outer;
    const colours = [SERIES[2], SERIES[1]];
    for (const y of [from + 34, from + 92]) both(sheet, x - 24, y, x - 24, y + 42, { colour: colours[0], open: 7, wide: 2.8 });
    for (const y of [from + 54, from + 112]) both(sheet, x + 14, y, x + 62, y, { colour: colours[1], open: 7, wide: 2.8 });
    const label = (y, words, colour, to) => {
      const left = two + wide * 0.62;
      const lines = wrapped(words, size, wide * 0.37, { weight: 600 });
      const pad = size * 0.5;
      sheet.rect(left - pad, y - size * 1.15, wide * 0.37 + pad, lines.length * size * 1.35 + size * 0.5, { fill: FRAME, opacity: 0.9 });
      sheet.lines(left, y, lines, { weight: 600, fill: colour });
      leader(sheet, left - pad, y - size * 0.35, ...to);
    };
    label(top + 34, "streamline term: smooths along the ion's path", colours[0], [x - 18, from + 44]);
    label(top + 128, "crosswind term: smooths across it", colours[1], [x + 68, from + 54]);
    status(sheet, high);
    return sheet.finish(high);
  },
};
