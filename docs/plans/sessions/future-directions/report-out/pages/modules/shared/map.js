// The map of the plan: its three parts, each with a card for every spike that serves it. A card
// carries no verdict, and a faint one is only taken up elsewhere.

import { FRAME, INK, LINE, MUTED, PANEL, Sheet } from "./draw.js";
import { status } from "./pore.js";

/** The parts of the plan with their share of the width, and their cards: a spike and its words. */
export const PARTS = [
  { name: "electrolyte physics, analyte motion", share: 0.42, cards: [["3", "analyte forces"], ["5a", "ions in balance at rest"], ["5b", "friction between ions"], ["5c", "more species, buffer"]] },
  { name: "pore design", share: 0.32, cards: [["1", "shape, charge sensitivity"], ["2", "fast 1D model"], ["2b", "repaired model"]] },
  { name: "molecular dynamics", share: 0.26, cards: [["4", "simulated salt"]] },
];

/** Draw the three parts one under another, with the cards of the ``full`` spikes in full. */
export function stacked(view, full) {
  const sheet = new Sheet(view);
  const { width, size } = sheet;
  const high = view.height;
  const gap = size * 0.7;
  const pad = size * 0.6;
  const head = size * 1.9;
  const count = PARTS.reduce((sum, { cards }) => sum + cards.length, 0);
  const step = (high - size * 1.8 - 2 * gap - PARTS.length * (head + pad * 0.2)) / count;
  let y = 1;
  for (const { name, cards } of PARTS) {
    const tall = head + cards.length * step + pad * 0.2;
    sheet.rect(1, y, width - 2, tall, { fill: FRAME, stroke: INK, "stroke-width": 1.8, rx: 6 });
    sheet.text(pad + 3, y + size * 1.35, name, { weight: 650 });
    cards.forEach(([spike, words], i) => {
      const bright = full.includes(spike);
      const top = y + head + i * step;
      const base = top + (step - pad) / 2 + size * 0.36;
      sheet.rect(pad, top, width - 2 * pad, step - pad, { fill: bright ? PANEL : "none", stroke: bright ? INK : LINE, "stroke-width": bright ? 1.6 : 1.2, rx: 5, "data-card": spike });
      sheet.text(pad + size * 0.7, base, spike, { weight: bright ? 650 : undefined, fill: bright ? INK : MUTED });
      sheet.text(pad + size * 3, base, words, { fill: bright ? INK : MUTED });
    });
    y += tall + gap;
  }
  status(sheet, high);
  return sheet.finish(high);
}
