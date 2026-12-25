// I5a-1, the spread and the flow at rest of every model of Spike 5a, by salt and case.

import { INK, MUTED, PANEL, Sheet, decades, heading, legend, linear, logarithmic, number, power, widthOf, wrapped } from "./shared/draw.js";
import { STYLE, frame, round, series, swatch } from "./shared/plot.js";

const LABELS = {
  salt: "Salt",
  case: "Case",
  measure: "Measure",
  models: "Models",
  K1: "K1",
  K2: "K2",
  spread_Na: "the spread of Na⁺",
  spread_Cl: "the spread of Cl⁻",
  rest_norm: "the rest norm",
  over_v1: "the rest norm over v1's",
  A: "v1",
  B: "B, v1 with its own dielectric pair",
  C: "C, the prototype",
  E: "E, the Einstein relation exact alone",
  C_S: "C_S, C without the cancelling force",
  axis: "wall's element size, nm",
  limit: "the bound",
  fifth: "exploratory, run after the verdict",
};
const MODELS = ["A", "B", "E", "C", "C_S"];
const LOOKS = {
  A: STYLE.v1,
  B: { colour: "#8a6100", dash: "10 3 2 3", shape: "down" },
  E: STYLE.third,
  C: STYLE.judged,
  C_S: { colour: "#a3246e", dash: "4 3", shape: "diamond" },
};
const BAND = "#e9ebef";
const LEVELS = [["level1", 0.2], ["level2", 0.1], ["level3", 0.05], ["level4", 0.025], ["level5", 0.0125]];

// The scale is one for both salts and for every choice of models, so that a change is the data's.
const SCALES = {
  spread_Na: { domain: [3e-4, 0.6], unit: "RT" },
  spread_Cl: { domain: [3e-4, 0.6], unit: "RT" },
  rest_norm: { domain: [2e-5, 1e-2] },
  over_v1: { linear: true, domain: { K1: [0, 5.4], K2: [0, 32] } },
};

const worded = (labels) => ({ ...LABELS, ...labels });
const chosen = (data, { salt, case: which }) => data.rows.filter((row) => row.concentration_M === salt && row.case === which);

/** Write a value of a measure: a ratio with two decimals, anything else to two figures. */
function written(measure, value) {
  if (measure === "over_v1") return number(value, 2);
  if (measure !== "rest_norm") return number(value.toPrecision(2));
  const [digits, exponent] = value.toExponential(1).split("e");
  return `${digits} × ${power(Number(exponent))}`;
}

/** Name the mark that reads a measure on a case, and say which of its levels it leaves out. */
function mark(measure, which) {
  if (!measure.startsWith("spread")) return { name: "S3", reads: (mesh) => mesh !== "level5" };
  if (which === "K2") return { name: "S2", reads: () => true };
  return { name: "S1", reads: (mesh) => ["level3", "level4", "working"].includes(mesh) };
}

export default {
  controls(_data, labels) {
    const words = worded(labels);
    return [
      { key: "salt", label: words.salt, opening: 0.1, options: [[0.1, "0.1 M"], [1, "1 M"]] },
      { key: "case", label: words.case, opening: "K1", options: ["K1", "K2"].map((each) => [each, words[each]]) },
      { key: "measure", label: words.measure, opening: "over_v1", options: Object.keys(SCALES).map((each) => [each, words[each]]) },
      { key: "models", label: words.models, opening: ["A", "C"], multiple: true, options: MODELS.map((each) => [each, words[each]]) },
    ];
  },

  barred: (data, state, control, value) => control === "models" && !chosen(data, state).some((row) => row.model === value),

  /** With ``state.pair`` a slide has two copies side by side, one for each case. */
  draw(data, state, view) {
    if (state.pair) return pair(data, state, view);
    const words = worded(view.labels);
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const { salt, case: which, measure } = state;
    const models = MODELS.filter((model) => state.models.includes(model));
    const judged = mark(measure, which);
    const sharp = which === "K1";
    const scale = SCALES[measure];
    let y = heading(sheet, "I5a-1", `registered, mark ${judged.name}${sharp ? "; the fifth level is exploratory" : ""}`);

    const narrow = width < 700;
    const beside = width >= 1000;
    const start = y + size * 0.9;
    const names = narrow ? size * 3.6 : Math.min(width * 0.32, size * 19);
    const x0 = narrow || beside ? size * 3.6 : names + size * 2.6;
    const x1 = beside ? width - size * 34 : width - size * 0.6;
    const at = logarithmic([0.27, 0.0093], [x0, x1]);
    const half = (at(0.0125) - at(0.025)) / 2;

    const title = `${words[measure]}${scale.unit ? `, ${scale.unit}` : ""}, at ${number(salt)} M, ${words[which]}`;
    const level = measure.startsWith("spread") ? data.bounds.spread : data.bounds.over_v1;
    const limit = `${words.limit}, ${number(level)}${measure === "rest_norm" ? ` times ${words.A}'s` : ""}`;
    const tag = widthOf(limit, size);
    const roomy = widthOf(title, size) + tag + size * 5 < x1 - x0 + size * 2.2;
    y += size * (roomy ? 2.6 : 4);
    const named = y - size * (roomy ? 1.05 : 2.45);
    const tall = view.height ? Math.max(size * 9, view.height - y - size * (beside ? 3.6 : 7.5 + 1.7 * models.length)) : size * 19;
    const [top, foot] = [y, y + tall];
    const domain = scale.linear ? scale.domain[which] : scale.domain;
    const up = (scale.linear ? linear : logarithmic)(domain, [foot, top]);
    const yticks = scale.linear ? round(domain, 5) : decades(domain).map((e) => 10 ** e);
    if (sharp) sheet.rect(at(0.0125) - half, top, x1 - at(0.0125) + half, tall, { fill: BAND });
    y = frame(sheet, {
      x0, x1, y0: top, y1: foot, across: at, up, yticks, title,
      xticks: LEVELS.map(([, wall]) => wall),
      ylabel: scale.linear ? (t) => number(t) : (t) => power(Math.round(Math.log10(t))),
      xtitle: `${words.axis}; finer to the right`,
    });

    const rows = chosen(data, state);
    const of = (model, mesh) => rows.find((row) => row.model === model && row.mesh === mesh);
    const place = (row) => ({ ...row, x: at(row.wall_nm), y: up(row[measure]) });

    // The bound of the measure: a level of its own, or three times v1's own rest norm. Its words
    // stand over the plot, clear of every curve that a choice of models brings.
    const dashed = { stroke: INK, "stroke-width": 1.6, "stroke-dasharray": "10 4" };
    sheet.line(x1 - tag - size * 2.9, named - size * 0.36, x1 - tag - size * 0.5, named - size * 0.36, dashed);
    sheet.text(x1, named, limit, { anchor: "end" });
    if (measure === "rest_norm") {
      const limits = data.rest_bound.filter((each) => each.case === which && each.concentration_M === salt).map((each) => [at(each.wall_nm), up(each.rest_norm)]);
      sheet.curve(limits, dashed);
    } else sheet.line(x0, up(level), x1, up(level), dashed);

    if (!sharp) {
      for (const [, wall] of LEVELS.filter(([mesh]) => !of("A", mesh))) {
        sheet.text(at(wall) + size * 0.35, top + tall / 2, "not run", { anchor: "middle", fill: MUTED, rotate: -90, halo: PANEL });
      }
    }
    for (const model of models) {
      const points = LEVELS.map(([mesh]) => of(model, mesh)).filter(Boolean).map(place);
      const alone = points.length ? points : [place(of(model, "working"))];
      series(sheet, alone, LOOKS[model], { line: points.length > 0, open: (row) => !judged.reads(row.mesh) });
    }

    // Each model with its swatch and its values: beside the plot, or under their wall sizes.
    let low = beside ? start : y + size * 1.7;
    const x = beside ? x1 + size * 2.4 : 0;
    const column = beside ? linear([0, LEVELS.length - 1], [x + size * 2.6, width - size * 2.6]) : (i) => at(LEVELS[i][1]);
    if (beside) {
      sheet.text(x, low, `${words.axis}:`, { fill: MUTED });
      low += size * 1.4;
      LEVELS.forEach(([, wall], i) => sheet.text(column(i), low, number(wall), { anchor: "middle", fill: MUTED }));
      low += size * 1.7;
    }
    for (const model of models) {
      const above = narrow || beside;
      const lines = wrapped(words[model], size, above ? width - x - size * 2.6 : names - size * 0.6, { weight: 650 });
      swatch(LOOKS[model])(sheet, x, low - size * 0.36, size * 2);
      sheet.lines(x + size * 2.5, low, lines, { weight: 650 });
      if (above) low += size * 1.4 * lines.length;
      LEVELS.forEach(([mesh], i) => {
        const row = of(model, mesh) ?? (mesh === "level3" && !of(model, "level4") ? of(model, "working") : undefined);
        const value = row ? `${written(measure, row[measure])}${row.mesh === "working" ? "*" : ""}` : narrow ? "—" : "not run";
        sheet.text(column(i), low, value, { anchor: "middle", fill: row ? undefined : MUTED, size: narrow ? size * 0.9 : size });
      });
      low += size * (above ? 1.65 : 1.35 * lines.length + 0.3);
    }
    const said = [];
    if (sharp) said.push(`The grey band, the fifth level: ${words.fifth}.`);
    if (LEVELS.some(([mesh]) => of("A", mesh) && !judged.reads(mesh))) said.push("Open: a level that the mark leaves out.");
    const lone = models.filter((model) => !of(model, "level4"));
    if (lone.length) said.push(`* The working mesh, which has 0.05 nm at the wall too; ${words[lone[0]]}, ran on no other here.`);
    for (const line of said) {
      low = sheet.lines(x, low + size * 0.2, wrapped(line, size, width - x), { fill: MUTED });
    }
    y = Math.max(y, low - size * 0.6);
    return sheet.finish(y);
  },

  rows(data, state, labels) {
    const words = worded(labels);
    return (state.pair ? ["K1", "K2"] : [state.case]).map((which) => {
      const rows = chosen(data, { ...state, case: which }).filter((row) => state.models.includes(row.model));
      return {
        title: `The models at rest at ${number(state.salt)} M, ${words[which]}`,
        columns: ["Model", "Mesh", "Wall's element size, nm", "Status", words.spread_Na, words.spread_Cl, words.rest_norm, words.over_v1],
        rows: rows.map((row) => [
          words[row.model],
          row.mesh.replace("level", "level "),
          number(row.wall_nm),
          row.status,
          ...["spread_Na", "spread_Cl", "rest_norm", "over_v1"].map((measure) => written(measure, row[measure])),
        ]),
      };
    });
  },
};

/** Draw the sharp wall and the blended one side by side, on one scale and one set of levels. */
function pair(data, state, view) {
  const words = worded(view.labels);
  const sheet = new Sheet(view);
  const { width, size } = sheet;
  const high = view.height;
  const { salt, measure } = state;
  const models = MODELS.filter((model) => state.models.includes(model));
  const scale = SCALES[measure];
  const domain = scale.linear ? words.ratio : scale.domain;
  const level = measure.startsWith("spread") ? data.bounds.spread : data.bounds.over_v1;
  const limit = `${words.limit}, ${number(level)}${measure === "rest_norm" ? ` times ${words.A}'s` : ""}`;
  const key = models.map((model) => ({ name: words[model], draw: swatch(LOOKS[model]) }));
  const head = legend(sheet, key, 0, size, width) + size * 1.3;

  const gap = size * 1.8;
  const wide = (width - gap) / 2;
  const top = head + size * 2.1;
  const foot = high - size * 11.2;
  const dashed = { stroke: INK, "stroke-width": 1.6, "stroke-dasharray": "10 4" };
  ["K1", "K2"].forEach((which, c) => {
    const left = c * (wide + gap);
    const [x0, x1] = [left + size * 3.3, left + wide - 2];
    const at = logarithmic([0.27, 0.0093], [x0, x1]);
    const half = (at(0.0125) - at(0.025)) / 2;
    const up = (scale.linear ? linear : logarithmic)(domain, [foot, top]);
    const sharp = which === "K1";
    const judged = mark(measure, which);
    const rows = chosen(data, { ...state, case: which });
    const of = (model, mesh) => rows.find((row) => row.model === model && row.mesh === mesh);
    const place = (row) => ({ ...row, x: at(row.wall_nm), y: up(row[measure]) });
    sheet.text(left, head, words[which], { weight: 650 });
    sheet.text(x0, top - size * 0.5, `${words[measure]}${scale.unit ? `, ${scale.unit}` : ""}`);
    if (sharp) sheet.rect(at(0.0125) - half, top, x1 - at(0.0125) + half, foot - top, { fill: BAND });
    frame(sheet, {
      x0, x1, y0: top, y1: foot, across: at, up,
      yticks: scale.linear ? round(domain, 4) : decades(domain).map((e) => 10 ** e),
      xticks: LEVELS.map(([, wall]) => wall),
      ylabel: scale.linear ? (t) => number(t) : (t) => power(Math.round(Math.log10(t))),
    });
    sheet.text(left + wide, foot + size * 2.8, words.axis, { anchor: "end" });
    // The limit's words stand over the plot at its right, with its dash before them.
    const [dash, line] = [left + wide - sheet.measure(limit), top - size * 0.86];
    sheet.line(dash - size * 2.6, line, dash - size * 0.5, line, dashed);
    sheet.text(left + wide, top - size * 0.5, limit, { anchor: "end" });
    // What a value must keep clear of: the drawn curves and their markers.
    const drawn = [];
    if (measure === "rest_norm") {
      const limits = data.rest_bound.filter((each) => each.case === which && each.concentration_M === salt);
      drawn.push(limits.map((each) => [at(each.wall_nm), up(each.rest_norm)]));
      sheet.curve(drawn[0], dashed);
    } else {
      drawn.push([[x0, up(level)], [x1, up(level)]]);
      sheet.line(x0, up(level), x1, up(level), dashed);
    }
    if (!sharp) {
      for (const [, wall] of LEVELS.filter(([mesh]) => !of("A", mesh))) {
        sheet.text(at(wall) + size * 0.35, foot - size * 0.8, "not run", { fill: MUTED, rotate: -90, halo: PANEL });
      }
    }
    for (const model of models) {
      const points = LEVELS.map(([mesh]) => of(model, mesh)).filter(Boolean).map(place);
      const alone = points.length ? points : [of(model, "working")].filter(Boolean).map(place);
      drawn.push(alone.map(({ x, y }) => [x, y]));
      series(sheet, alone, LOOKS[model], { line: points.length > 0, open: (row) => !judged.reads(row.mesh) });
    }
    // The prototype's values stand on the drawing where it is alone, so that none is read as
    // another model's; every model's stand in the table of its text.
    // Each stands under its point or over it, where it meets neither the axis, a curve nor another.
    const placed = [];
    LEVELS.map(([mesh]) => of("C", mesh)).forEach((row) => {
      if (!row || models.join() !== "C") return;
      const { x, y } = place(row);
      const value = written(measure, row[measure]);
      const half = sheet.measure(value, { weight: 600 }) / 2 + 3;
      const middle = Math.min(Math.max(x, x0 + half), x1 - half);
      const clear = (line) => line < foot - size * 0.3 && line > top + size * 0.7
        && placed.every(([a, wide, b]) => Math.abs(middle - a) > half + wide || Math.abs(line - b) > size * 1.1)
        && !drawn.some((curve) => meets(curve, [middle - half, middle + half], [line - size * 0.9, line + size * 0.25]));
      const lines = [1.4, -0.75, 1.9, -1.3, 2.5, -1.9, 3.1, -2.5, -3.2];
      const line = lines.map((each) => y + each * size).find(clear) ?? y - size * 0.75;
      placed.push([middle, half, line]);
      sheet.text(middle, line, value, { anchor: "middle", weight: 600, halo: PANEL });
    });
    sheet.text(left + wide, high - 4, sharp ? words.sharp : words.blended, { anchor: "end", fill: MUTED });
  });
  // The first words are the sharp wall's own, and stand under its copy alone.
  const own = sheet.lines(0, foot + size * 4.4, wrapped(words.under, size, wide));
  sheet.lines(0, own, [`The grey band, the fifth level: ${words.fifth}.`, "Open: a level that the mark leaves out."], { fill: MUTED });
  return sheet.finish(high);
}

/** Say whether a curve through points passes a box. */
function meets(curve, [left, right], [top, foot]) {
  return curve.slice(1).some(([x, y], i) => {
    const [a, b] = curve[i];
    return Array.from({ length: 41 }, (_, k) => k / 40).some((k) => {
      const [u, v] = [a + k * (x - a), b + k * (y - b)];
      return u > left && u < right && v > top && v < foot;
    });
  });
}
