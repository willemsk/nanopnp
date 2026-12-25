// I2b-1, every term, observable, range and reference of Spike 2b.

import { Sheet, hatch, heading, legend, number, wrapped } from "./shared/draw.js";
import { marksList, marksRows, observableName } from "./shared/marks.js";
import { grid, key } from "./shared/ranks.js";
import { beside, crowded, ringedSalts, salts, scatter, stated } from "./shared/scatter.js";

const RANGES = { whole: "the whole set", above: "radii of 1 nm and above", block: "the block outside" };
const inRange = { whole: (d) => d.set === "factorial", above: (d) => d.set === "factorial" && d.radius_nm >= 1, block: (d) => d.set === "block" };
const BLOCK = "The block extends the thickness and the charge alone; its concentrations and radii lie inside the ranges.";

const APART = "A block of 48 designs with a membrane of 20 nm or a wall charge of −0.15 C/m², beyond Spike 2's ranges, is scored apart and tests more.";

// The brief fixed this measure outside the verdict, so it stands apart from the marks, unjudged.
const TOLERANT = "Outside the verdict, fixed in the brief:";
const tolerantWords = ({ share, recall, regret }) => [TOLERANT, `the fourth objective at ${share} of the median:`, `recall ${recall}, regret ${regret}`];

const chosenCells = (data, { reference, observable, range }) =>
  data.cells[reference].filter((each) => each.observable === observable && (range === "whole" || each.radius_nm >= 1));

export default {
  controls: () => [
    { key: "model", label: "Model", opening: "W2", options: [["W1", "W1"], ["W2", "W2"], ["V3", "V3, the control"], ["index", "the index"]] },
    { key: "observable", label: "Observable", opening: "G/V0", options: [["G/V0", "conductance, G/V0"], ["t+", "transport number, t₊"], ["Q", "flow, Q"]] },
    { key: "range", label: "Range", opening: "whole", options: Object.entries(RANGES) },
    { key: "reference", label: "Reference", opening: "corrected", options: [["corrected", "corrected"], ["uncorrected", "uncorrected"]] },
  ],

  // The reservoir correction acts on the current alone, so the flow has one reference column.
  barred: (_data, state, control, value) =>
    (control === "observable" && value === "Q" && state.reference === "uncorrected") ||
    (control === "reference" && value === "uncorrected" && state.observable === "Q"),

  draw(data, state, view) {
    if (state.part === "scatter") return alone(data, state, view);
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const { model, observable, range, reference } = state;
    const hatched = hatch(sheet, view.title);
    const index = model === "index";
    const block = range === "block";
    const wide = width >= 860;
    let y = heading(sheet, "I2b-1", `registered; ${index ? "the index" : model}, ${RANGES[range]}, ${reference} reference`);
    y += size * (view.height ? 0.7 : 1.1);

    const o = data.observables.indexOf(observable);
    const designs = data.designs.filter(inRange[range]).filter((d) => observable !== "Q" || d.wall_charge_C_m2 !== 0);
    const levels = [...new Set(designs.map((d) => d.concentration_M))].sort((a, b) => a - b);
    const every = [...new Set(data.designs.map((d) => d.concentration_M))].sort((a, b) => a - b);
    const points = designs.map((d) => ({
      x: d[reference][o],
      y: d[model][o],
      salt: every.indexOf(d.concentration_M),
      tip: `${d.concentration_M} M, ${d.radius_nm} nm, ${d.thickness_nm} nm thick, ${number(d.wall_charge_C_m2)} C/m²`,
    }));

    const columns = wide ? [0.36, 0.29, 0.35].map((share) => share * width) : [width, width, width];
    const lefts = wide ? [0, columns[0], columns[0] + columns[1]] : [0, 0, 0];
    const pad = wide ? size * 1.6 : 0;

    // The grid of cells, or the block's rho, which enters no cell.
    let bottom;
    if (block) {
      sheet.text(0, y, `ρ of ${observableName(observable)}`, { weight: 650 });
      let top = y + size * 0.4;
      const found = data.block[reference].filter((each) => each.model === model && each.observable === observable);
      for (const level of levels) {
        const each = found.find((one) => one.concentration_M === level);
        top += size * 1.7;
        sheet.text(0, top, `${number(level)} M`);
        sheet.text(size * 5, top, each ? each.text : "not scored", { weight: each ? 650 : undefined });
      }
      const told = wrapped(BLOCK, size, columns[0] - pad);
      bottom = sheet.lines(0, top + size * 2.4, told);
    } else {
      const cells = chosenCells(data, state);
      // M1 alone has a floor, and the marks do not judge the index.
      const floor = observable === "G/V0" && !index ? data.floor : undefined;
      const count = new Set(cells.map((each) => each.radius_nm)).size;
      const left = size * 2.8;
      sheet.text(0, y, `ρ of ${observableName(observable)} in each cell`, { weight: 650 });
      const cell = Math.min(size * 5, (columns[0] - pad - left) / count);
      const end = grid(sheet, cells, (each) => each[model], { x: left, y: y + size * 2, cell, tall: size * (view.height ? 1.85 : 2.5), floor, hatched });
      sheet.text(0, y + size * 1.55, "c₀, M");
      sheet.text(left + (count * cell) / 2, end + size * 1.4, "radius, nm", { anchor: "middle" });
      const unscored = cells.some((each) => !each.scored);
      bottom = key(sheet, { x: 0, y: end + size * (view.height ? 3 : 3.4), width: columns[0] - pad, hatched: unscored && hatched, floor });
    }

    const second = wide ? y : bottom + size * 2;
    const tall = Math.min(columns[1] * 0.85, view.height ? size * 16.5 : size * 19);
    let end = scatter(sheet, points, {
      x: lefts[1],
      y: second + size * 0.8,
      wide: columns[1] - pad,
      tall,
      observable,
      model,
      index,
      reference: `${reference} reference`,
    });
    const entries = salts(every, { index, open: observable === "Q" });
    end = legend(sheet, entries, lefts[1], end + size * 1.2, columns[1] - pad);

    const third = wide ? y : end + size * 1.6;
    let last;
    if (block) last = sheet.lines(lefts[2], third, wrapped(APART, size, columns[2]));
    else {
      last = marksList(sheet, data.marks[reference][range][model], { x: lefts[2], y: third, wide: columns[2] - 2, dense: Boolean(view.height), judged: !index });
      const words = tolerantWords(data.tolerant[reference][range][model]);
      // A slide has its room under the grid's key; elsewhere the measure follows the marks.
      if (view.height) bottom = sheet.lines(0, bottom + size * 1.2, words);
      else last = sheet.lines(lefts[2], last + size * 1.6, words);
    }
    return sheet.finish(Math.max(bottom, end, last) + size * 0.4);
  },

  rows(data, state) {
    if (state.part === "scatter") return [];
    const against = `against the ${state.reference} reference`;
    if (state.range === "block") {
      const rows = data.block[state.reference].map((each) => [each.model, number(each.concentration_M), observableName(each.observable), each.text]);
      return [{ title: `The block outside, ${against}: ρ`, columns: ["Model", "c₀, M", "Observable", "ρ"], rows }];
    }
    const cells = data.cells[state.reference].filter((each) => state.range === "whole" || each.radius_nm >= 1);
    const models = ["W1", "W2", "V3", "index"];
    return [
      marksRows(data.marks[state.reference][state.range], `Marks on ${RANGES[state.range]}, ${against}`),
      {
        title: `The fourth objective at 0.8 of the median, outside the verdict, ${against}`,
        columns: ["Model", "Recall", "Regret"],
        rows: Object.entries(data.tolerant[state.reference][state.range]).map(([model, found]) => [model, found.recall, found.regret]),
      },
      {
        title: `ρ in each cell, ${against}`,
        columns: ["Observable", "c₀, M", "Radius, nm", ...models, "Scored"],
        rows: cells.map((each) => [
          observableName(each.observable),
          number(each.concentration_M),
          number(each.radius_nm),
          ...models.map((model) => number(each[model], 3)),
          each.scored ? "yes" : "no",
        ]),
      },
    ];
  },
};

/** Draw the scatter of the conductance alone, as a slide has it, in the look of S2-2. */
function alone(data, { model, range, reference }, view) {
  const sheet = new Sheet(view);
  const { width, size } = sheet;
  const { labels } = view;
  const levels = [...new Set(data.designs.filter(inRange.whole).map((d) => d.concentration_M))].sort((a, b) => a - b);
  const o = data.observables.indexOf("G/V0");
  const points = data.designs.filter(inRange[range]).map((d) => ({
    x: d[reference][o],
    y: d[model][o],
    salt: levels.indexOf(d.concentration_M),
    strongest: d.wall_charge_C_m2 === data.strongest_C_m2,
    tip: `${d.concentration_M} M, ${d.radius_nm} nm, ${d.thickness_nm} nm thick, ${number(d.wall_charge_C_m2)} C/m²`,
  }));
  const wide = width - size * 17;
  const top = size * 2;
  const end = scatter(sheet, points, { x: 0, y: top, wide, tall: view.height - top - size * 3.2, observable: "G/V0", model, ringed: (each) => each.strongest, axes: labels, hollow: true, fine: crowded });
  const x = wide + size * 2;
  beside(sheet, ringedSalts(levels, labels.ringed.replace("{charge}", number(data.strongest_C_m2))), x, top + size);
  const named = (key) => labels.controls[key].options.find(([value]) => value === { model, range }[key])[1];
  stated(sheet, `registered; ${named("model")}, ${named("range")}, ${labels.against}`, x, end);
  return sheet.finish(end);
}
