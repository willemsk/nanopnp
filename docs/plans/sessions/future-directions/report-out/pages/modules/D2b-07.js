// D2b-07, the best designs that W2 keeps and loses, with its threshold at the median and below it.

import { INK, PANEL, SERIES, Sheet, number } from "./shared/draw.js";
import { status } from "./shared/pore.js";

const [KEPT, NEAR] = [SERIES[0], SERIES[2]];

const put = {
  kept: (sheet, x, y, r) => sheet.add("circle", { cx: x, cy: y, r, fill: KEPT, stroke: KEPT, "stroke-width": 2 }),
  lost: (sheet, x, y, r) => sheet.add("circle", { cx: x, cy: y, r, fill: PANEL, stroke: KEPT, "stroke-width": 2 }),
  near: (sheet, x, y, r) => sheet.marker("diamond", x, y, r * 0.95, { fill: NEAR, stroke: NEAR, "stroke-width": 1 }),
};
const KEY = [["kept", "kept"], ["lost", "lost"], ["near", "near-best, kept"]];

/** The marks of a row in their order: the best kept, the near-best that counts, the best lost. */
const marks = ({ best, kept, near }) => [...Array(kept).fill("kept"), ...Array(near).fill("near"), ...Array(best - kept).fill("lost")];

export default {
  controls: (data) => [
    {
      key: "threshold",
      label: "threshold",
      opening: "median",
      options: [["median", "at its median (registered)"], ["lower", `at ${number(data.lower_share)} of it (fixed beforehand, outside the verdict)`]],
    },
  ],

  draw(data, { threshold }, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const median = threshold === "median";
    const type = size * 1.15;
    const left = size * 13.5;
    const r = 11;
    const pitch = 33;
    const place = (i) => left + (i + 0.5) * pitch;
    const names = { whole: "all pores", above: `${data.second_range_nm} nm and above` };

    let x = left;
    for (const [kind, words] of KEY) {
      put[kind](sheet, x + r, size * 0.8, r * 0.8);
      sheet.text(x + r * 2.6, size * 1.15, words);
      x += r * 2.6 + sheet.measure(words) + size * 2;
    }
    const step = (high - size * 6.6) / 2;
    data.rows.forEach((row, i) => {
      const y = size * 3.6 + (i + 0.5) * step;
      sheet.text(0, y + type * 0.36, `${names[row.range]}: ${row.best} best`, { size: type, weight: 600 });
      const shown = marks(median ? row : { ...row.lower });
      shown.forEach((kind, k) => put[kind](sheet, place(k), y, r));
      // The least count that meets the limit ends here, whatever the marks before it are.
      const edge = left + row.needed * pitch;
      sheet.line(edge, y - 27, edge, y + 27, { stroke: INK, "stroke-width": 3 });
      sheet.text(edge, y - 27 - size * 0.4, "limit", { anchor: "middle" });
      sheet.text(left + 21 * pitch + size * 1.6, y + type * 0.36, median ? `recall ${row.recall}` : "every best kept", { size: type, weight: 650 });
    });
    const [first, second] = data.W1;
    if (first !== second) throw new Error("W1's recall differs between the ranges.");
    if (median) sheet.text(0, high - size * 1.2, `W1: ${first} on both`, { size: type, weight: 600 });
    status(sheet, high, median ? "registered" : "outside the verdict");
    return sheet.finish(high);
  },

  rows: (data) => [
    {
      title: "The best designs that W2 keeps, by its threshold",
      columns: ["Range", "Threshold", "Best", "Kept", "Near-best, kept", "Recall"],
      rows: data.rows.flatMap((row) =>
        [["at its median (registered)", row], [`at ${number(data.lower_share)} of it, outside the verdict`, row.lower]].map(([where, each]) => [
          row.range === "whole" ? "all pores" : `${data.second_range_nm} nm and above`,
          where,
          number(row.best),
          number(each.kept),
          number(each.near),
          each.recall,
        ]),
      ),
    },
  ],
};
