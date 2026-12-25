// S2b-2, the classes by the error in the rule. A mark is judged here, so pass and fail have a colour.

import { EDGE, FAIL, FRAME, INK, LINE, MUTED, PASS, Sheet, heading, wrapped } from "./shared/draw.js";

/** The labels of the report's figure; a slide gives its own in their place, a row's by its place. */
const LABELS = {
  whole: "all radii",
  above: "radius of 1 nm and above",
  errors: "Assumed error of the reference",
  rows: [],
  M1: "rank correlation",
  M4: "recall",
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const said = { ...LABELS, ...view.labels };
    let y = heading(sheet, "S2b-2", "the first row is registered and gives the classes; the other three are exploratory");
    const wide = width >= 640;
    const first = wide ? size * (said.rows.length ? 22 : 19) : 0;
    const column = (width - first) / 4;
    y += size * 1.2;
    ["W1", "W2"].forEach((model, i) => {
      const name = { W1: "Single series", W2: "Corrected, ion-specific mouth term" }[model];
      const x = first + i * 2 * column;
      sheet.text(x + 8, y, name, { weight: 650 });
      sheet.line(x + 8, y + size * 0.5, x + 2 * column - 8, y + size * 0.5, { stroke: EDGE });
    });
    y += size * 1.8;
    data.columns.forEach(({ range }, i) => {
      const words = said[range === "the whole set" ? "whole" : "above"];
      if (column > size * 9) sheet.text(first + i * column + 8, y, words);
      else sheet.lines(first + i * column + 8, y, wrapped(words, size, column - 8));
    });
    if (wide) {
      const head = wrapped(said.errors, size, first - size * 2, { weight: 650 });
      sheet.lines(10, y - (head.length - 1) * size * 1.35, head, { weight: 650 });
    }
    y += column > size * 9 ? size * 0.9 : size * 2.2;

    data.rows.forEach((row, r) => {
      const errors = said.rows[r] ?? `${row.error_G} in conductance, ${row.error_t} in t₊`;
      const registered = row.status === "registered";
      const words = registered ? "fixed beforehand, gives the verdict" : "with errors measured afterwards";
      const height = size * (wide ? 3.7 : 6.2) * (view.height ? 1.1 : 1);
      sheet.rect(1, y + 1, width - 2, height - 2, {
        fill: registered ? FRAME : "none",
        stroke: registered ? INK : LINE,
        "stroke-width": registered ? 1.8 : 1,
        rx: 4,
        "data-row": r,
      });
      const base = wide ? y : y + size * 2.7;
      if (wide) sheet.lines(10, y + size * 1.55, [errors, words]);
      else {
        sheet.text(8, y + size * 1.4, errors);
        sheet.text(8, y + size * 2.7, words, { fill: MUTED });
      }
      row.classes.forEach((found, i) => {
        const x = first + i * column + 8;
        const passes = found.class === "pass";
        // Both words take one size and one weight: a failure is as prominent as a pass.
        sheet.text(x, base + size * 1.55, `${passes ? "✓" : "×"} ${found.class}`, {
          weight: 650,
          fill: passes ? PASS : FAIL,
        });
        if (!passes) {
          if (column > size * 6.6) sheet.text(x, base + size * 2.9, `${said[found.mark]} ${found.value}`);
          else sheet.text(x, base + size * 2.9, `${found.mark}: ${found.value}`);
        }
      });
      y += height + (registered ? size * 1.1 : size * 0.4);
    });
    return sheet.finish(y);
  },
};
