// D0-03, which part of the plan each spike serves. A card carries no verdict.

import { FRAME, INK, LINE, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { PARTS } from "./shared/map.js";
import { status } from "./shared/pore.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const gap = size * 1.3;
    const type = size * 1.22;
    const tall = high - size * 1.9;
    const head = type * 2.4;
    const pad = size * 0.9;
    const most = Math.max(...PARTS.map(({ cards }) => cards.length));
    const step = (tall - head - pad) / most;
    let x = 0;
    for (const { name, share, cards } of PARTS) {
      const wide = share * (width - gap * (PARTS.length - 1));
      sheet.rect(x + 1, 1, wide - 2, tall - 2, { fill: FRAME, stroke: INK, "stroke-width": 2, rx: 6 });
      sheet.text(x + pad + 2, type * 1.6, name, { size: type, weight: 650 });
      cards.forEach(([spike, words], i) => {
        const y = head + i * step;
        sheet.rect(x + pad, y, wide - 2 * pad, step - pad, { fill: PANEL, stroke: LINE, "stroke-width": 1.4, rx: 5 });
        const lines = wrapped(words, type, wide - 2 * pad - type * 3.6);
        const base = y + (step - pad) / 2 + type * 0.36 - ((lines.length - 1) * type * 1.35) / 2;
        sheet.text(x + pad + type * 0.7, y + (step - pad) / 2 + type * 0.36, spike, { size: type, weight: 650 });
        sheet.lines(x + pad + type * 2.7, base, lines, { size: type });
      });
      x += wide + gap;
    }
    status(sheet, high);
    return sheet.finish(high);
  },
};
