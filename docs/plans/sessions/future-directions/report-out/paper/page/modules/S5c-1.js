// S5c-1, the time of one Newton step over its reference's, with each registered bound.

import { INK, MUTED, PANEL, SERIES, Sheet, axisBelow, hatch, heading, legend, linear, number } from "./shared/draw.js";
import { columns, notes, whisker } from "./shared/plot.js";

/** The labels of the report's figure; a slide shows one panel, and gives its own in their place. */
const LABELS = {
  species: "Further species, on the base pore",
  consistent: "The consistent model",
  working: "working mesh",
  level4: "finest mesh",
  umfpack: "direct",
  split: "iterative",
  A: "over ePNP-NS",
  B: "over ePNP-NS with its dielectric forces",
  cylinder: { working: "base pore, working mesh", level4: "base pore, finest mesh", clya: "ClyA" },
  bound: "limit",
  key: { umfpack: "median, direct solver", split: "median, iterative (split) solver", bound: "limit set beforehand" },
  status: "registered, marks X1, Y1 and Y2; the split solver's ratios have no bound",
  notes: [],
  thin: "On the working mesh the ratio over ePNP-NS is {here}, and {check} in an independent check, against a limit of {bound}.",
};
const ENTRIES = [["A3", "one tracer"], ["A4", "two tracers"], ["A3m", "one further ion"], ["A4m", "two further ions"]];
const SOLVERS = ["umfpack", "split"];

export default {
  draw(data, { part }, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? size * 0.1 : heading(sheet, "S5c-1", words.status);
    const hatched = hatch(sheet, `${view.title}-${part ?? "both"}`, SERIES[2]);
    const direct = { fill: SERIES[0] };
    const split = { fill: hatched, stroke: SERIES[2], "stroke-width": 1.4 };
    const box = (attributes) => (s, x, at, wide) => s.rect(x, at - size * 0.5, wide, size, attributes);
    const limit = (s, x, y0, y1) => s.line(x, y0, x, y1, { stroke: INK, "stroke-width": 2.4 });
    const own = (s, x, at) => s.marker("diamond", x, at, size * 0.4, { fill: "none", stroke: SERIES[1], "stroke-width": 2.4 });
    y = legend(sheet, [
      { name: words.key.umfpack, draw: box(direct) },
      part !== "consistent" && { name: words.key.split, draw: box(split) },
      { name: "middle half of the step times", draw: (s, x, at, wide) => whisker(s, [x, x + wide], at) },
      { name: words.key.bound, swatch: size * 0.6, draw: (s, x, at) => limit(s, x + 3, at - size * 0.7, at + size * 0.7) },
      part !== "species" && { name: "median of an independent check", swatch: size * 1.2, draw: (s, x, at) => own(s, x + size * 0.65, at) },
    ].filter(Boolean), 0, y + size * 0.9, width);

    const { across, wide, left } = columns(width, part === "consistent" ? 1 : 2, size * 2, 800);
    const label = size * (words.label ?? 12.6);
    const step = size * (high ? 1.26 : 1.42);

    const panel = (i, top, title, domain, ticks, groups, axis) => {
      const x = left(i);
      // The longest name of the second panel stands beside its limit.
      const [x0, x1] = [x + label + (i ? size * 4.6 : 0), x + wide - size * 3];
      const scale = linear(domain, [x0, x1]);
      sheet.text(x, top, title, { weight: 650 });
      let at = top + size * 1.1;
      const first = at;
      const marks = [];
      for (const { name, bound, rows } of groups) {
        at += size * 1.5;
        const heads = [x, at, name];
        marks.push(() => sheet.text(...heads, { weight: 650, halo: high ? PANEL : undefined }));
        const from = at + size * 0.35;
        at += size * 0.55;
        let to = from;
        for (const { words, row, check } of rows) {
          const middle = at + step / 2;
          sheet.text(x + size * 0.6, middle + size * 0.35, words);
          const [a, b] = [scale(1), scale(row.ratio)].sort((p, q) => p - q);
          sheet.rect(a, middle - size * 0.5, b - a, size, row.solver === "split" ? split : direct);
          whisker(sheet, [scale(row.first_quartile), scale(row.third_quartile)], middle);
          sheet.text(x + wide, middle + size * 0.35, number(row.ratio, 2), { anchor: "end", weight: row.bound === null ? undefined : 650 });
          at += step;
          // The check's median has a line of its own, where it hides neither the bar nor its whiskers.
          if (check) {
            const line = at + step / 2;
            sheet.text(x + size * 0.6, line + size * 0.35, "independent check");
            sheet.text(x + wide, line + size * 0.35, number(check), { anchor: "end" });
            marks.push(() => own(sheet, scale(check), line));
            at += step;
          }
          if (row.bound !== null) to = at;
        }
        marks.push(() => {
          limit(sheet, scale(bound), from, to);
          if (part === "consistent") sheet.text(scale(bound) + size * 0.4, from + size * 1.15, `${words.bound} ${number(bound)}`);
          else sheet.text(scale(bound), from - size * 0.35, `${words.bound} ${number(bound)}`, { anchor: scale(bound) - scale(1) < size * 3 ? undefined : "middle" });
        });
      }
      at += size * 0.4;
      sheet.line(scale(1), first, scale(1), at, { stroke: INK });
      for (const draw of marks) draw();
      return axisBelow(sheet, scale, ticks, { x0, x1, y: at, title: axis, label: (t) => number(t) });
    };

    const species = ENTRIES.map(([entry, name]) => {
      const rows = data.species.filter((row) => row.entry === entry);
      return {
        name,
        bound: rows.find((row) => row.bound !== null).bound,
        rows: SOLVERS.flatMap((solver) =>
          ["working", "level4"].map((mesh) => ({ words: `${words[mesh]}, ${words[solver]}`, row: rows.find((row) => row.mesh === mesh && row.solver === solver) }))),
      };
    });
    const consistent = ["A", "B"].map((over) => {
      const rows = data.consistent.filter((row) => row.over === over);
      return { name: words[over], bound: rows[0].bound, rows: rows.map((row) => ({ words: words.cylinder[row.mesh], row, check: row.mesh === data.check.mesh ? data.check[over] : null })) };
    });
    const top = y + size * (part === "species" ? 0.8 : 1.2);
    const added = (i, at, title, groups) => panel(i, at, title, [1, 2.8], [1, 1.5, 2, 2.5], groups, "step's time over the two-ion step's");
    const model = (i, at) => panel(i, at, words.consistent, [0.75, 3.7], [1, 1.5, 2, 2.5, 3, 3.5], consistent, "step's time over the reference's");
    if (part === "species") {
      // One panel, its four groups in two columns on the same scale.
      added(1, top, "", species.slice(2));
      y = added(0, top, words.species, species.slice(0, 2));
    } else if (part === "consistent") y = model(0, top);
    else {
      const one = added(0, top, words.species, species);
      const two = model(1, across === 1 ? one + size * 2.4 : top);
      y = across === 1 ? two : Math.max(one, two);
    }
    const thin = words.thin?.replace("{here}", number(data.consistent[0].ratio, 2)).replace("{check}", number(data.check.A, 2)).replace("{bound}", number(data.consistent[0].bound));
    const foot = notes(sheet, y, [...words.notes, thin].filter(Boolean));
    if (!high) return sheet.finish(foot);
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
