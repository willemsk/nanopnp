// S3-2, the current blockade along the axis at two ratios, for the uncharged and the charged sphere.

import { EDGE, FRAME, INK, MUTED, PANEL, Sheet, heading, legend, linear, number } from "./shared/draw.js";
import { STYLE, columns, each, frame, notes, series, swatch } from "./shared/plot.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  C1: "C1, the excluded section",
  C2: "C2, the slice formula",
  reference: "the blocked-pore reference",
  open: "a position that L3 does not judge",
  sphere: "sphere",
  inside: "lumen",
  up: "blockade, % of the open pore's current",
  note: "A negative blockade is a current above the open pore's. The routes count only the part of the sphere inside the lumen.",
  status: "registered, mark L3 inside the lumen; the values at the mouths and outside are reported beside it",
};

const ROUTES = [
  ["C1", { ...STYLE.v1, dash: "", r: 0.5 }],
  ["C2", { ...STYLE.third, r: 0.3 }],
  ["reference", STYLE.judged],
];
/** Each panel has its own scale, so that the smaller ratio can be read. */
const SCALES = {
  "0.1/0": { domain: [-0.02, 0.07], ticks: [0, 0.02, 0.04, 0.06], digits: 2 },
  "0.1/-4": { domain: [-0.42, 0.33], ticks: [-0.4, -0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3], digits: 1 },
  "0.3/0": { domain: [-0.2, 1.7], ticks: [0, 0.5, 1, 1.5], digits: 1 },
  "0.3/-4": { domain: [-0.2, 2], ticks: [0, 0.5, 1, 1.5, 2], digits: 1 },
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? 0 : heading(sheet, "S3-2", words.status);
    const entries = [ROUTES[2], ROUTES[0], ROUTES[1]].map(([key, style]) => ({ name: words[key], draw: swatch(style) }));
    entries.push({ name: `open: ${words.open}`, ...each(ROUTES.map(([, style]) => style).reverse()) });
    y = legend(sheet, entries, 0, y + size * (view.height ? 1.05 : 0.9), width);

    if (words.all) sheet.text(0, y + size * 0.6, words.all);
    // A slide sets the four panels side by side, which leaves each its height.
    const { across, wide, left } = columns(width, high ? 4 : 2, size * (high ? 1.4 : 2.2));
    let top = y + size * (high ? 1.7 : 0.6);
    const tall = high ? high - top - size * 10.9 : size * 14;
    data.panels.forEach((panel, i) => {
      const x0 = left(i) + size * 3.4;
      const x1 = left(i) + wide - size * 0.4;
      const sphere = panel.charge_e ? `the ${words.sphere} with ${number(panel.charge_e)} e` : `the uncharged ${words.sphere}`;
      sheet.text(left(i), top + size, `Ratio ${panel.ratio}, ${sphere}`, { weight: 650 });
      const y0 = top + size * 3.4;
      const { domain, ticks, digits } = SCALES[`${panel.ratio}/${panel.charge_e}`];
      const at = linear([-15, 15], [x0, x1]);
      const along = `${words.sphere}'s position on the axis, nm`;
      const up = linear(domain, [y0 + tall, y0]);
      const [a, b] = data.lumen_nm;
      sheet.rect(at(a), y0, at(b) - at(a), tall, { fill: FRAME });
      y = frame(sheet, { x0, x1, y0, y1: y0 + tall, across: at, up, xticks: high ? [-14, a, 0, b, 14] : [-14, -10, a, 0, b, 10, 14], yticks: ticks, ylabel: (t) => number(t, digits), title: high && i ? undefined : words.up, xtitle: high ? undefined : along, grid: false });
      if (high) {
        y += size * 1.35;
        sheet.text(left(i) + wide, y - size * 0.2, along, { anchor: "end" });
      }
      for (const mouth of [a, b]) sheet.line(at(mouth), y0, at(mouth), y0 + tall, { stroke: EDGE, "stroke-dasharray": "3 3" });
      sheet.line(x0, up(0), x1, up(0), { stroke: INK, "stroke-width": 1 });
      // On a slide the four grounds are alike, and one of them is named, where its curves leave room.
      if (!high) sheet.text(at(0), y0 + size * 1.2, words.inside, { anchor: "middle", fill: MUTED, halo: FRAME });
      else if (i === 0) sheet.lines(at(0), up(0) - size * 1.75, words.inside.split(" the ").map((each, k) => (k ? `the ${each}` : each)), { anchor: "middle", fill: MUTED, halo: FRAME });
      for (const [key, style] of ROUTES) {
        const points = panel.z_nm.map((z, k) => ({ x: at(z), y: up(panel[key][k]), judged: panel.judged[k] }));
        series(sheet, points, style, { open: (one) => !one.judged });
      }
      if (panel.ratio === 0.1 && panel.charge_e && high) {
        const [first, second] = [a, b].map((mouth) => panel.reference[panel.z_nm.indexOf(mouth)]);
        sheet.lines(left(i) + wide, up(-0.2), ["at the mouths:", `${number(first, 2)} and +${number(second, 2)} %`], { weight: 650, halo: PANEL, anchor: "end" });
      } else if (panel.ratio === 0.1 && panel.charge_e) {
        for (const [mouth, side] of [[a, 1], [b, -1]]) {
          const k = panel.z_nm.indexOf(mouth);
          const value = panel.reference[k];
          // Outside the lumen, beside its own marker.
          const x = at(mouth) - side * size * 0.7;
          const first = up(value) + size * (side > 0 ? 1.5 : -1);
          const look = { weight: 650, halo: PANEL, anchor: side > 0 ? "end" : undefined };
          sheet.lines(x, first, [`${value > 0 ? "+" : ""}${number(value, 2)} %`, "at the mouth"], look);
        }
      }
      if (!high && (across === 1 || i % 2 === 1)) top = y + size * 1.2;
    });
    y = notes(sheet, y, [`Each panel has its own vertical scale. ${words.note}`]);
    if (!high) return sheet.finish(y);
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
