// I3-1, the force on the sphere and its energy landscape, by the reference and by both routes.

import { EDGE, FRAME, INK, MUTED, SERIES, Sheet, heading, legend, linear, number } from "./shared/draw.js";
import { frame, round, series, swatch } from "./shared/plot.js";

const LABELS = {
  ratio: "Ratio",
  condition: "Condition",
  part: "Part",
  whole: "the whole force",
  flow: "the flow's part",
  charge: "the charge's part",
  reference: "the blocked-pore reference",
  O1: "route O1",
  O2: "route O2",
  force: "force, pN",
  landscape: "landscape, kT",
  axis: "z, nm",
  status: "registered, mark L1, which judges the landscape of the whole force",
};
const RATIOS = [0.1, 0.2, 0.3, 0.5, 0.7];
const CONDITIONS = [[50, 0], [25, -4], [50, -4], [100, -4], [50, -8]];
const PARTS = ["whole", "flow", "charge"];

// The curves lie together, so the reference is broad and pale under both routes, and its markers
// are large and open around theirs.
const LOOKS = {
  reference: { colour: EDGE, dash: "", shape: "circle", open: true, line: { "stroke-width": 5, "stroke-opacity": 0.45 }, r: 0.52 },
  O1: { colour: SERIES[0], dash: "", shape: "circle", line: { "stroke-width": 2 }, r: 0.27 },
  O2: { colour: SERIES[1], dash: "7 4", shape: "up", line: { "stroke-width": 2 }, r: 0.27 },
};

/** The charge's part is one curve by both routes, which a slide's right copy names so. */
const BOTH = { colour: SERIES[2], dash: "7 4", shape: "down", line: { "stroke-width": 2 }, r: 0.3 };

const keyOf = ([bias, charge]) => `${bias} ${charge}`;
const nameOf = ([bias, charge]) => `+${bias} mV, ${number(charge)} e`;
const matches = (each, ratio, condition) => each.ratio === ratio && keyOf([each.bias_mV, each.charge_e]) === condition;
const worded = (labels) => ({ ...LABELS, ...labels });

/** Return the ends of a quantity over the curves shown, with zero always among them. */
function ends(found, column, spare = 0.06) {
  const all = Object.values(found).flatMap((curve) => curve[column]);
  const [low, high] = [Math.min(0, ...all), Math.max(0, ...all)];
  const room = (high - low) * spare;
  return [low - room, high + room];
}

export default {
  controls(_data, labels) {
    const words = worded(labels);
    return [
      { key: "ratio", label: words.ratio, opening: 0.2, options: RATIOS.map((ratio) => [ratio, number(ratio)]) },
      { key: "condition", label: words.condition, opening: keyOf([50, -4]), options: CONDITIONS.map((each) => [keyOf(each), nameOf(each)]) },
      { key: "part", label: words.part, opening: "whole", options: PARTS.map((part) => [part, words[part]]) },
    ];
  },

  // The force was parted at +50 mV alone, and an uncharged sphere has no charge's part.
  barred(data, state, control, value) {
    const { ratio, condition, part } = { ...state, [control]: value };
    const set = data.sets.find((each) => matches(each, ratio, condition));
    if (!set) return true;
    if (set.parts[part]) return false;
    // A ratio is never barred for its part, which the condition alone decides.
    return control === "ratio" ? false : set.charge_e === 0 ? "no charge" : true;
  },

  /** With ``state.pair`` a slide has two copies side by side, one for each part of the force. */
  draw(data, state, view) {
    if (state.pair) return pair(data, state, view);
    const words = worded(view.labels);
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const { ratio, condition, part } = state;
    const set = data.sets.find((each) => matches(each, ratio, condition));
    const beside = width >= 740;
    const start = heading(sheet, "I3-1", words.status) + size * 0.9;
    const aside = beside ? size * 18.5 : 0;
    const x0 = size * 3.4;
    const x1 = width - aside - size * 0.8;
    const at = linear([-14.6, 14.6], [x0, x1]);
    const found = set.parts[part];

    // What each curve is, with its step and, for the whole force, the mark's own numbers.
    const list = (x, top) => {
      let y = top;
      const say = (line, options) => {
        sheet.text(x, y, line, options);
        y += size * 1.4;
      };
      say(words[part], { weight: 650 });
      say(`ratio ${number(ratio)}, ${nameOf([set.bias_mV, set.charge_e])}`);
      for (const [name, curve] of Object.entries(found)) {
        y += size * 0.5;
        swatch(LOOKS[name])(sheet, x, y - size * 0.36, size * 2);
        sheet.text(x + size * 2.5, y, words[name], { weight: 650 });
        y += size * 1.4;
        say(`step ${number(curve.landscape_kT.at(-1), 2)} kT`);
        const mark = part === "whole" && data.marks.find((each) => each.route === name && matches(each, ratio, condition));
        if (!mark) continue;
        say(`largest difference ${number(mark.difference_kT, 2)} kT`);
        say(`its mark, ${number(mark.mark_kT, 2)} kT: ${mark.state}`);
      }
      return y;
    };

    let y = start;
    if (!beside) y = list(0, start + size * 0.3) + size * 0.4;
    const tall = view.height ? Math.max(size * 4, (view.height - y - size * 8.8) / 2) : size * 14;
    const panels = [["force_pN", words.force], ["landscape_kT", words.landscape]];
    panels.forEach(([column, title], i) => {
      const y0 = y + size * (i ? 2.8 : 2);
      const y1 = y0 + tall;
      const up = linear(ends(found, column), [y1, y0]);
      const [near, far] = data.lumen_nm.map(at);
      sheet.rect(near, y0, far - near, y1 - y0, { fill: FRAME });
      const last = i === panels.length - 1;
      const ticks = [-14, -10, -5, 0, 5, 10, 14];
      // Both plots share the axis, whose numbers stand under the lower one.
      const under = frame(sheet, { x0, x1, y0, y1, across: at, up, xticks: ticks, xlabel: last ? number : () => "", yticks: round(up.domain, tall < size * 9 ? 3 : 5), title, xtitle: last ? words.axis : undefined });
      y = last ? under : y1;
      sheet.line(x0, up(0), x1, up(0), { stroke: EDGE });
      for (const x of [near, far]) sheet.line(x, y0, x, y1, { stroke: EDGE, "stroke-dasharray": "3 3" });
      if (!i) {
        sheet.text(near, y0 - size * 0.35, "trans", { anchor: "middle", fill: MUTED });
        sheet.text(far, y0 - size * 0.35, "cis", { anchor: "middle", fill: MUTED });
      }
      for (const [name, curve] of Object.entries(found)) {
        const style = LOOKS[name];
        const points = set.z_nm.map((z, k) => ({ x: at(z), y: up(curve[column][k]) }));
        series(sheet, points, style, { line: true, open: () => Boolean(style.open), r: style.r * size });
      }
    });
    const foot = beside ? list(width - aside + size * 0.8, start + size * 0.6) : y;
    return sheet.finish(Math.max(y, foot) + size * 0.3);
  },

  rows(data, state, labels) {
    const words = worded(labels);
    const { ratio, condition, part } = state;
    const set = data.sets.find((each) => matches(each, ratio, condition));
    const where = `ratio ${number(ratio)}, ${nameOf([set.bias_mV, set.charge_e])}`;
    if (state.pair) {
      // Both copies' curves, the charge's part once because the routes share it.
      const parts = ["flow", "charge"].filter((each) => set.parts[each]);
      const shown = parts.flatMap((each) => Object.keys(set.parts[each]).filter((name) => each === "flow" || name !== "O2").map((name) => [each, name]));
      const titled = ([each, name]) => `${words[each]}, ${each === "charge" && name === "O1" ? words.routes : words[name]}`;
      return ["force_pN", "landscape_kT"].map((column) => ({
        title: `${column === "force_pN" ? words.force : words.landscape}, ${where}`,
        columns: [words.axis, ...shown.map(titled)],
        rows: set.z_nm.map((z, k) => [number(z), ...shown.map(([each, name]) => number(set.parts[each][name][column][k], 3))]),
      }));
    }
    const names = Object.keys(set.parts[part]);
    const curves = names.map((name) => set.parts[part][name]);
    return [
      {
        title: `The landscape of the whole force against mark L1, ${where}`,
        columns: ["Curve", "Step of the reference, kT", "Step of the route, kT", "Largest difference, kT", "Mark, kT", "State"],
        rows: data.marks
          .filter((each) => matches(each, ratio, condition))
          .map((each) => [words[each.route], number(each.reference_step_kT, 3), number(each.route_step_kT, 3), number(each.difference_kT, 3), number(each.mark_kT, 3), each.state]),
      },
      {
        title: `The curves of ${words[part]}, ${where}`,
        columns: ["z, nm", ...names.map((name) => `Force, ${words[name]}, pN`), ...names.map((name) => `Landscape, ${words[name]}, kT`)],
        rows: set.z_nm.map((z, k) => [number(z), ...curves.map((curve) => number(curve.force_pN[k], 3)), ...curves.map((curve) => number(curve.landscape_kT[k], 3))]),
      },
    ];
  },
};

/** Draw the flow's part and the charge's part side by side, on one scale for each quantity. */
function pair(data, state, view) {
  const words = worded(view.labels);
  const sheet = new Sheet(view);
  const { width, size } = sheet;
  const high = view.height;
  const set = data.sets.find((each) => matches(each, state.ratio, state.condition));
  const parts = ["flow", "charge"];
  const looks = { flow: LOOKS, charge: { reference: LOOKS.reference, O1: BOTH } };
  const y = legend(sheet, [
    { name: words.reference, draw: swatch(LOOKS.reference) },
    { name: words.O1, draw: swatch(LOOKS.O1) },
    { name: words.O2, draw: swatch(LOOKS.O2) },
    { name: words.routes, draw: swatch(BOTH) },
  ], 0, size, width);

  const gap = size * 2.4;
  const wide = (width - gap) / 2;
  const head = y + size * 1.1;
  const tall = (high - head - size * 8.6) / 2;
  parts.forEach((part, c) => {
    const left = c * (wide + gap);
    const [x0, x1] = [left + size * 3.2, left + wide - size * 0.4];
    const at = linear([-14.6, 14.6], [x0, x1]);
    const [near, far] = data.lumen_nm.map(at);
    const found = set.parts[part];
    sheet.text(left, head, words[part], { weight: 650, size: size * 1.12 });
    [["force_pN", words.force], ["landscape_kT", words.landscape]].forEach(([column, title], i) => {
      const y0 = head + size * 2 + i * (tall + size * 2.2);
      const y1 = y0 + tall;
      const all = parts.flatMap((each) => (set.parts[each] ? [ends(set.parts[each], column, 0.2)] : []));
      const domain = [Math.min(...all.map(([low]) => low)), Math.max(...all.map(([, top]) => top))];
      const up = linear(domain, [y1, y0]);
      sheet.rect(near, y0, far - near, tall, { fill: FRAME });
      frame(sheet, { x0, x1, y0, y1, across: at, up, xticks: [-14, -10, -5, 0, 5, 10, 14], xlabel: i ? number : () => "", yticks: round(domain, 3), xtitle: i ? words.axis : undefined });
      sheet.text(x0, y0 - size * 0.45, title);
      sheet.line(x0, up(0), x1, up(0), { stroke: EDGE });
      for (const x of [near, far]) sheet.line(x, y0, x, y1, { stroke: EDGE, "stroke-dasharray": "3 3" });
      if (!found) {
        if (!i) sheet.text((x0 + x1) / 2, y0 + tall * 0.3, words.none, { anchor: "middle", weight: 600, halo: FRAME });
        return;
      }
      for (const [name, style] of Object.entries(looks[part])) {
        const points = set.z_nm.map((z, k) => ({ x: at(z), y: up(found[name][column][k]) }));
        series(sheet, points, style, { line: true, open: () => Boolean(style.open), r: style.r * size });
      }
    });
  });
  sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
  return sheet.finish(high);
}
