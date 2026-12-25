// G3, a solution on the base pore: four fields under +50 mV, at one salt or the other.

import { EDGE, INK, MUTED, PANEL, number } from "./shared/draw.js";
import { SOLID, colourBar, done, fetched, inside, leader, sheet, span, tag, tile } from "./shared/kit.js";

const REACH = 4.6;
const TALL = 4.05; // of the 5.2 nm that a picture holds on either side of the middle
const HELD = 5.2;
const LOG = (value) => Math.log10(value);
const FIELDS = [
  ["potential", ["Electric potential, mV"], ["#053061", "#4393c3", "#f7f7f7", "#d6604d", "#67001f"], [-50, 0, 50], (v) => (v + 60) / 120],
  ["na", ["Na⁺ over its bulk value"], ["#ffffff", "#d8cefb", "#a28fea", "#6a51cb", "#2f1f7a"], [1, 2, 5, 10], LOG],
  ["cl", ["Cl⁻ over its bulk value"], ["#ffffff", "#fbe0ca", "#f4c39c", "#e59a5f", "#cd6a24"], [0, 0.5, 1], (v) => v],
  ["flow", ["Water velocity", "along the pore, m/s"], ["#ffffff", "#cfe9ef", "#7fc3d3", "#1f8ea9", "#04475c"], [0, 0.04, 0.08], (v) => v / 0.08],
];
const DEBYE = { 0.1: "0.96", 1: "0.30" };
const SHARE = { 0.1: "87%", 1: "51%" };

export default {
  ready: fetched(...FIELDS.flatMap(([name]) => ["0.1", "1"].map((salt) => `base-${name}-${salt}M`))),
  controls: () => [{ key: "salt", label: "Salt", opening: "0.1", options: [["0.1", "0.1 M"], ["1", "1 M"]] }],

  draw(_, { salt }, view) {
    const s = sheet(view);
    const gap = 26;
    const wide = (view.width - 3 * gap) / 4;
    const top = 52;
    const px = wide / (2 * REACH);
    const py = px; // one scale in both directions
    const [cut, full] = [2 * TALL * py, 2 * HELD * py];
    FIELDS.forEach(([name, title, colours, ticks, scale], i) => {
      const x = i * (wide + gap);
      const middle = x + wide / 2;
      title.forEach((line, k) => s.text(x, 40 - (title.length - 1 - k) * 22, line, { weight: 650 }));
      inside(s, [x, top, wide, cut], () => tile(s, `base-${name}-${salt}M`, x, top - (full - cut) / 2, wide, full));
      const [a, b] = [top + (TALL - 3) * py, 6 * py];
      for (const [from, across] of [[x, wide / 2 - 2 * px], [middle + 2 * px, wide / 2 - 2 * px]]) {
        s.rect(from, a, across, b, { fill: SOLID, stroke: INK, "stroke-width": 1.4 });
      }
      s.rect(x, top, wide, cut, { fill: "none", stroke: EDGE });
      colourBar(s, x + 20, top + cut + 12, wide - 40, colours, ticks, scale, { label: (t) => number(t) });
      if (i === 0) {
        tag(s, x + 8, top + 22, "0 mV", { size: 17 });
        tag(s, x + 8, top + cut - 10, "+50 mV", { size: 17 });
        const [left, right] = [middle - 2 * px, middle + 2 * px];
        s.text(middle + 3.3 * px, top + cut / 2, "membrane", { anchor: "middle", rotate: -90 });
        span(s, middle, a + 22, right, a + 22);
        tag(s, middle + 4, a + 48, "radius", { size: 16, anchor: "middle" });
        tag(s, middle + 4, a + 68, "2 nm", { size: 16, anchor: "middle" });
        span(s, left - 14, a, left - 14, a + b);
        s.text(left - 24, top + cut / 2, "6 nm", { anchor: "middle", rotate: -90 });
      }
      if (i === 1) {
        const long = Number(DEBYE[salt]) * px;
        const y = top + cut / 2;
        s.line(middle + 2 * px - long, y, middle + 2 * px, y, { stroke: PANEL, "stroke-width": 9 });
        s.line(middle + 2 * px - long, y, middle + 2 * px, y, { stroke: INK, "stroke-width": 5 });
        leader(s, middle + 2 * px - long / 2, top + cut - 26, middle + 2 * px - long / 2, y);
        tag(s, middle, top + cut - 10, `reach of the ion cloud: ${DEBYE[salt]} nm`, { anchor: "middle", size: 17 });
      }
    });
    s.text(view.width / 2, view.height - 6, `Na⁺ carries ${SHARE[salt]} of the current`, { anchor: "middle", size: 23, weight: 650 });
    return done(s);
  },
};
