// I5b-1, the seconds of every Newton step in both timed runs, and the ratios of their medians.

import { FRAME, INK, MUTED, Sheet, heading, linear, number, widthOf, wrapped } from "./shared/draw.js";
import { STYLE, frame, point, round } from "./shared/plot.js";

const LABELS = {
  case: "Case",
  mode: "Mode",
  run: "Run",
  over: "Ratio over",
  K1: "K1",
  P: "P",
  none: "none",
  slcw: "slcw",
  1: "first run",
  2: "second run",
  both: "both",
  "over_C+": "C⁺",
  over_A: "v1",
  A: "v1",
  "C+": "C⁺",
  S: "S",
  axis: "seconds of each step",
  first: "registered, mark T4",
};
const MODELS = ["A", "C+", "S"];
const LOOKS = { A: STYLE.v1, "C+": { ...STYLE.third, shape: "diamond" }, S: STYLE.judged };
const RUNS = [1, 2];
const STATUS = { 2: "exploratory, after the independent check" };
const COLUMN = { "C+": "over_Cplus", A: "over_v1" };

// The report withdraws S over C⁺ on K1 in the first run, under both modes.
const withdrawn = (row, over) => row.run === 1 && row.case === "K1" && row.model === "S" && over === "C+";
const worded = (labels) => ({ ...LABELS, ...labels });
const chosen = (data, state) => data.rows.filter((row) => row.case === state.case && row.mode === state.mode);

export default {
  controls(_data, labels) {
    const words = worded(labels);
    return [
      { key: "case", label: words.case, opening: "K1", options: ["K1", "P"].map((each) => [each, words[each]]) },
      { key: "mode", label: words.mode, opening: "none", options: ["none", "slcw"].map((each) => [each, words[each]]) },
      { key: "run", label: words.run, opening: "both", options: [1, 2, "both"].map((each) => [each, words[each]]) },
      { key: "over", label: words.over, opening: "C+", options: ["C+", "A"].map((each) => [each, words[`over_${each}`]]) },
    ];
  },

  draw(data, state, view) {
    const words = worded(view.labels);
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const rows = chosen(data, state);
    const runs = RUNS.filter((run) => state.run === "both" || state.run === run);
    const status = runs.map((run) => `${words[run]}: ${STATUS[run] ?? words.first}`).join("; ");
    const high = view.height;
    if (high) sheet.text(width, high - 4, status, { anchor: "end", fill: MUTED });
    const start = high ? 0 : heading(sheet, "I5b-1", status) + size * 0.9;
    const beside = width >= 740;
    const aside = beside ? size * (high ? 16.4 : 19) : 0;
    const right = width - (beside ? aside + size * 1.6 : 0);

    // One scale for both runs, whichever is shown.
    const most = Math.max(...rows.flatMap((row) => row.seconds));
    const x0 = size * (high ? 2.2 : 3.2);
    const across = beside || width >= 560 ? runs.length : 1;
    const gap = size * 1.4;
    const wide = (right - x0 - (across - 1) * gap) / across;
    const tall = high ? high - size * 12 : size * 19;
    let y = start;
    runs.forEach((run, i) => {
      const left = x0 + (across === 1 ? 0 : i * (wide + gap));
      const y0 = (across === 1 ? y : start) + size * 3.4;
      const y1 = y0 + (across === 1 && runs.length > 1 ? size * 12 : tall);
      const up = linear([0, most * 1.05], [y1, y0]);
      const at = linear([-0.5, 2.5], [left, left + wide]);
      sheet.text(left, y0 - size * 0.5, words[run], { weight: 650 });
      const first = across === 1 || i === 0;
      const end = frame(sheet, { x0: left, x1: left + wide, y0, y1, across: at, up, xticks: [0, 1, 2], xlabel: () => "", yticks: round([0, most * 1.05], 5), ylabel: first ? (t) => number(t) : () => "", grid: false });
      if (first) sheet.text(0, y0 - size * 2, words.axis);
      MODELS.forEach((model, k) => {
        const { median_s: median, seconds } = rows.find((row) => row.run === run && row.model === model);
        // The points stand in the order of their steps from left to right.
        const place = linear([0, seconds.length - 1], [at(k) - wide / 9, at(k) + wide / 9]);
        seconds.forEach((each, n) => point(sheet, LOOKS[model], place(n), up(each), { r: size * 0.24, "fill-opacity": 0.75 }));
        sheet.line(at(k) - wide / 7, up(median), at(k) + wide / 7, up(median), { stroke: INK, "stroke-width": 2.4 });
        const lines = wrapped(words[model], size, wide / (high ? 2.95 : 3.1));
        sheet.lines(at(k), y1 + size * 1.4, lines, { anchor: "middle" });
        sheet.text(at(k), y1 + size * (1.4 + 1.35 * Math.max(1, ...MODELS.map((one) => wrapped(words[one], size, wide / (high ? 2.95 : 3.1)).length))), `${number(median, 2)} s`, { anchor: "middle", weight: 650 });
      });
      y = Math.max(y, end + size * 2.4);
    });
    sheet.line(x0, y + size * 0.65, x0 + size * 2, y + size * 0.65, { stroke: INK, "stroke-width": 2.4 });
    const told = wrapped("the median, with its value; the points stand in the order of the steps", size, right - x0 - size * 2.5);
    y = sheet.lines(x0 + size * 2.5, y + size, told, { fill: MUTED }) - size * 0.75;

    const x = beside ? width - aside : 0;
    const foot = ratios(sheet, data, state, words, { x, y: beside ? start + size * 1.4 : y + size * 1.6, wide: beside ? aside : Math.min(width, size * 26) });
    return sheet.finish(high ?? Math.max(y, foot) + size * 0.2);
  },

  rows(data, state, labels) {
    const words = worded(labels);
    return [
      {
        title: "The medians and their ratios, every case and mode",
        columns: ["Case", "Mode", "Run", "Status", "Model", "Median, s", `Over ${words["C+"]}`, `Over ${words.A}`],
        rows: data.rows.map((row) => [
          words[row.case],
          words[row.mode],
          words[row.run],
          STATUS[row.run] ?? words.first,
          words[row.model],
          number(row.median_s, 3),
          `${number(row.over_Cplus, 2)}${withdrawn(row, "C+") ? ", withdrawn" : ""}`,
          number(row.over_v1, 2),
        ]),
      },
      {
        title: `${words.S} over ${words.A} by the independent check`,
        columns: ["Mode", "Ratio"],
        rows: Object.entries(data.check).map(([mode, found]) => [words[mode], found.map((each) => number(each, 1)).join(" to ")]),
      },
    ];
  },
};

/** Draw the ratios of both runs' medians, whichever run is shown, and the check's own. */
function ratios(sheet, data, state, words, { x, y: top, wide }) {
  const { size } = sheet;
  const { over } = state;
  const rows = chosen(data, state);
  const ends = [x + wide * (sheet.bare ? 0.6 : 0.66), x + wide];
  let y = top;
  const title = wrapped(`ratio of medians, over ${words[over]}`, size, wide, { weight: 650 });
  y = sheet.lines(x, y, title, { weight: 650 }) + size * 0.35;
  RUNS.forEach((run, i) => sheet.text(ends[i], y, words[run], { anchor: "end", fill: MUTED }));
  const block = (base, models) => {
    y += size * 0.6;
    sheet.line(x, y, x + wide, y);
    for (const model of models) {
      // A slide's names are long: they need clear of the number alone, on their first line.
      const taken = widthOf(sheet.bare ? "0.00" : words[1], size);
      const lines = wrapped(words[model], size, ends[0] - x - taken - size * 0.5, { weight: 650 });
      y += size * 1.5;
      const found = RUNS.map((run) => rows.find((row) => row.run === run && row.model === model));
      const struck = found.map((row) => withdrawn(row, base));
      found.forEach((row, i) => sheet.text(ends[i], y, number(row[COLUMN[base]], 2), { anchor: "end", weight: struck[i] ? undefined : 650, fill: struck[i] ? MUTED : undefined }));
      struck.forEach((each, i) => each && sheet.text(ends[i], y + size * 1.35, "withdrawn", { anchor: "end", fill: MUTED }));
      sheet.lines(x, y, lines, { weight: 650 });
      y += size * 1.35 * (Math.max(lines.length, struck.some(Boolean) ? 2 : 1) - 1);
    }
  };
  block(over, ["S", over === "C+" ? "A" : "C+"]);
  // Over v1 the withdrawn ratio would go unseen beside the medians that give it, so it follows.
  // The longer pore has none.
  if (over === "A" && rows.some((row) => withdrawn(row, "C+"))) {
    y += size * 1.8;
    sheet.text(x, y, `over ${words["C+"]}`, { weight: 650 });
    block("C+", ["S"]);
  }
  // A slide names the reference that the check's own ratios belong to, and prints them with it alone.
  if (words.checked && words.checked !== over) return y;
  y += size * 1.9;
  // The check gives its range for a mode and names no case.
  const said = data.check[state.mode].map((each) => number(each, 1)).join(" to ");
  const told = wrapped(`the independent check's own, ${words.S} over ${words.A} in this mode: ${said}`, size, wide - size * 1.4);
  const height = size * (1.35 * told.length + 0.8);
  sheet.rect(x, y - size * 1.1, wide, height, { fill: FRAME });
  sheet.lines(x + size * 0.7, y + size * 0.2, told);
  return y + height;
}
