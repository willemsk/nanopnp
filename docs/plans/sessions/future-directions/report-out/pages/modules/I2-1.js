// I2-1, every model, observable and range of Spike 2, with the marks of each.

import { MUTED, Sheet, hatch, heading, legend, number, wrapped } from "./shared/draw.js";
import { marksList, marksRows, observableName } from "./shared/marks.js";
import { grid, key } from "./shared/ranks.js";
import { salts, scatter } from "./shared/scatter.js";

const MODELS = { V3: "V3", V2: "V2", V1: "V1", index: "the index", total: "one series for the total current, exploratory" };
const RANGES = { whole: "the whole set", above: "radii of 1 nm and above" };
const OBSERVABLES = { "G/V0": "conductance, G/V0", "t+": "transport number, t₊", Q: "flow, Q" };
const MARKS = { "G/V0": "M1", "t+": "M2", Q: "M3" };
const EXPLORATORY = "Outside the brief, and tried after the reference was seen, so it carries no verdict. No committed table holds its predictions, and its marks alone are shown.";

const within = (range) => (each) => range === "whole" || each.radius_nm >= 1;

export default {
  controls: () => [
    { key: "model", label: "Model", opening: "V3", options: Object.entries(MODELS) },
    { key: "observable", label: "Observable", opening: "G/V0", options: Object.entries(OBSERVABLES) },
    { key: "range", label: "Range", opening: "whole", options: Object.entries(RANGES) },
  ],

  // The variant has marks alone, which hold every observable, so a choice of one shows nothing.
  barred: (_data, state, control, value) => control === "observable" && state.model === "total" && value !== "G/V0",

  draw(data, state, view) {
    if (state.part === "grid") return ranked(data, state, view);
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const { model, observable, range } = state;
    const total = model === "total";
    let y = heading(sheet, "I2-1", total ? `exploratory; ${RANGES[range]}` : `registered; ${MODELS[model]}, ${RANGES[range]}`) + size * 1.1;
    if (total) {
      sheet.text(0, y, "V3 with one series for the total current", { weight: 650 });
      for (const { mark, text } of data.exploratory[range]) {
        y += size * 1.8;
        sheet.text(0, y, mark, { weight: 650 });
        sheet.text(size * 3, y, text.replaceAll("-", "−"));
      }
      return sheet.finish(sheet.lines(0, y + size * 2.4, wrapped(EXPLORATORY, size, Math.min(width, size * 56)), { fill: MUTED }));
    }
    const index = model === "index";
    const wide = width >= 860;
    const columns = wide ? [0.36, 0.29, 0.35].map((share) => share * width) : [width, width, width];
    const lefts = wide ? [0, columns[0], columns[0] + columns[1]] : [0, 0, 0];
    const pad = wide ? size * 1.6 : 0;
    const hatched = hatch(sheet, view.title);

    const cells = data.cells.filter((each) => each.observable === observable).filter(within(range));
    // M1 alone has a floor, and the marks do not judge the index.
    const floor = observable === "G/V0" && !index ? data.floor : undefined;
    const count = new Set(cells.map((each) => each.radius_nm)).size;
    const left = size * 2.8;
    sheet.text(0, y, `ρ of ${observableName(observable)} in each cell`, { weight: 650 });
    sheet.text(0, y + size * 1.55, "c₀, M");
    const cell = Math.min(size * 5, (columns[0] - pad - left) / count);
    const foot = grid(sheet, cells, (each) => each[model], { x: left, y: y + size * 2, cell, tall: size * 2.5, floor, hatched });
    sheet.text(left + (count * cell) / 2, foot + size * 1.4, "radius, nm", { anchor: "middle" });
    const bottom = key(sheet, { x: 0, y: foot + size * 3.4, width: columns[0] - pad, hatched: cells.some((each) => !each.scored) && hatched, floor });

    const o = data.observables.indexOf(observable);
    const levels = [...new Set(data.designs.map((each) => each.concentration_M))].sort((a, b) => a - b);
    // An uncharged pore has no flow, and the scorer leaves it out.
    const designs = data.designs.filter(within(range)).filter((each) => observable !== "Q" || each.wall_charge_C_m2 !== 0);
    const points = designs.map((each) => ({
      x: each.reference[o],
      y: each[model][o],
      salt: levels.indexOf(each.concentration_M),
      tip: `${each.concentration_M} M, ${each.radius_nm} nm, ${each.thickness_nm} nm thick, ${number(each.wall_charge_C_m2)} C/m²`,
    }));
    const second = wide ? y : bottom + size * 2;
    let end = scatter(sheet, points, { x: lefts[1], y: second + size * 0.8, wide: columns[1] - pad, tall: Math.min(columns[1] * 0.85, size * 19), observable, model, index });
    end = legend(sheet, salts(levels, { index, open: observable === "Q" }), lefts[1], end + size * 1.2, columns[1] - pad);
    const last = marksList(sheet, data.marks[range][model], { x: lefts[2], y: wide ? y : end + size * 1.6, wide: columns[2] - 2, judged: !index });
    return sheet.finish(Math.max(bottom, end, last) + size * 0.4);
  },

  rows(data, state) {
    const { range } = state;
    if (state.part === "grid") return [];
    return [
      marksRows(data.marks[range], `Marks on ${RANGES[range]}`),
      {
        title: `V3 with one series for the total current, exploratory, on ${RANGES[range]}`,
        columns: ["Mark", "Numbers"],
        rows: data.exploratory[range].map(({ mark, text }) => [mark, text.replaceAll("-", "−")]),
      },
    ];
  },
};

/** Draw one model's grid with the three numbers of its mark, as a slide has them. */
function ranked(data, { model, observable, range }, view) {
  const sheet = new Sheet(view);
  const { width, size } = sheet;
  const { labels } = view;
  const cells = data.cells.filter((each) => each.observable === observable);
  const judged = observable === "G/V0";
  const left = size * 3.6;
  const [cell, top] = [size * 5.6, size * 1.9];
  const tall = (view.height - top - size * 4.2) / 5;
  sheet.text(0, size * 1.1, labels.salt);
  const value = (each) => (each.scored ? each[model] : null);
  const hatched = hatch(sheet, view.title);
  const end = grid(sheet, cells, value, { x: left, y: top, cell, tall, floor: judged ? data.floor : undefined, hatched, grey: (each) => !within(range)(each) });
  sheet.text(left + 3 * cell, end + size * 1.6, "radius, nm", { anchor: "middle" });

  // The three numbers of the observable's mark, each with its limit where the brief sets one.
  const x = left + 6 * cell + size * 2.6;
  const large = size * 1.3;
  const { numbers } = data.marks[range][model].find(({ mark }) => mark === MARKS[observable]);
  let y = size * 1.4;
  for (const { name, text, limit, fails } of numbers) {
    sheet.text(x, y, labels[name], { size: large });
    sheet.text(x + large * 13.4, y, text.replace("-", "−"), { size: large, weight: 650, anchor: "end" });
    if (limit) sheet.text(x + large * 14.4, y, `limit ${limit.replace("≥ ", "")}`, { size: large });
    if (fails) sheet.text(x + large * 19.2, y, "misses", { size: large, weight: 650 });
    y += large * 1.75;
  }
  const { under, scored } = data.under_floor;
  const told = range === "whole" ? `${labels.under}: ${under} of ${scored} scored groups` : labels.under;
  key(sheet, { x, y: y + size * 1.6, width: width - x, hatched: judged && hatched, unscored: labels.unscored, floor: judged ? data.floor : undefined, head: labels.head, under: told, stacked: true });
  sheet.text(width, view.height - 4, "registered", { anchor: "end", fill: MUTED });
  return sheet.finish(view.height);
}
