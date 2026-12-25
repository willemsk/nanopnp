// D5c-05, four reacting species, the two equations they become when the reactions are fast, and the
// six tests of the two equations.

import { EDGE, INK, PANEL, SERIES, Sheet } from "./shared/draw.js";
import { status } from "./shared/pore.js";

const TESTS = ["at rest", "under voltage", "down to no buffer", "wall charge set by pH", "cost", "against fast reactions"];

/** The sign of a reaction that runs both ways: two opposed half-headed strokes. */
function reversible(sheet, x, y, long = 40) {
  const look = { stroke: INK, "stroke-width": 2, "stroke-linejoin": "miter" };
  sheet.curve([[x, y - 4], [x + long, y - 4], [x + long - 10, y - 11]], look);
  sheet.curve([[x + long, y + 4], [x, y + 4], [x + 10, y + 11]], look);
}

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const type = size * 1.15;
    const strong = { size: type, weight: 600 };
    const base = type * 0.36;

    // The two reactions, their species in columns: H⁺ is one species of both.
    const rows = [66, 176];
    const [first, proton, third] = [132, 300, 440];
    const r = 13;
    const species = (x, y, name, fill = "#ffffff") => {
      sheet.add("circle", { cx: x, cy: y, r, fill, stroke: INK, "stroke-width": 1.8 });
      sheet.text(x, y + r + type * 1.05, name, { ...strong, anchor: "middle" });
    };
    const ring = { fill: "#ece7ff", stroke: SERIES[0], "stroke-width": 2.6 };
    const ringed = (x, y) => sheet.rect(x - 36, y - 27, 72, 72, { ...ring, rx: 36 });
    ringed(first, rows[0]);
    ringed(third, rows[0]);
    ringed(third, rows[1]);
    sheet.rect(proton - 36, rows[0] - 27, 72, rows[1] - rows[0] + 72, { ...ring, rx: 36 });
    [["HB", "B"], ["H₂O", "OH⁻"]].forEach(([left, right], i) => {
      const y = rows[i];
      species(first, y, left, i ? "#e3e5ea" : undefined);
      species(proton, y, "H⁺", SERIES[2]);
      species(third, y, right);
      reversible(sheet, (first + proton) / 2 - 20, y + 9);
      sheet.text((proton + third) / 2, y + 9 + base * 1.3, "+", { size: type * 1.3, weight: 600, anchor: "middle" });
    });
    sheet.text((first + third) / 2, rows[1] + 82, "four species that react", { ...strong, anchor: "middle" });

    // The limit: a broad pale chevron, which is no arrow of the conventions.
    const [a, b, top, foot] = [532, 762, 66, 206];
    const middle = (top + foot) / 2;
    sheet.add("path", { d: `M${a} ${top}L${b - 46} ${top}L${b} ${middle}L${b - 46} ${foot}L${a} ${foot}L${a + 46} ${middle}Z`, fill: "#e9ebf0" });
    sheet.text((a + b) / 2 + 12, middle + base, "if reactions are fast", { ...strong, anchor: "middle" });

    // The shortcut's two equations.
    const [x0, wide] = [812, 340];
    sheet.text(x0 + wide / 2, 34, "the shortcut: two equations", { ...strong, anchor: "middle" });
    ["total buffer", "pH"].forEach((name, i) => {
      const y = 58 + i * 86;
      sheet.rect(x0, y, wide, 70, { fill: "#ece7ff", stroke: SERIES[0], "stroke-width": 2.2, rx: 6 });
      sheet.text(x0 + wide / 2, y + 35 + base * 1.15, name, { size: type * 1.15, weight: 600, anchor: "middle" });
    });

    // The strip of the tests.
    const strip = high - size * 5.2;
    sheet.line(0, strip - size * 1.7, width, strip - size * 1.7, { stroke: EDGE, "stroke-width": 1.2 });
    const lead = sheet.measure("six tests", strong) + size;
    sheet.text(0, strip + size * 1.35 + base, "six tests", strong);
    const pad = size * 1.05;
    const gap = size * 0.7;
    const natural = TESTS.map((test) => sheet.measure(test, { weight: 600 }) + 2 * pad);
    const spare = (width - lead - 2 - gap * (TESTS.length - 1) - natural.reduce((sum, each) => sum + each, 0)) / TESTS.length;
    let x = lead;
    TESTS.forEach((test, i) => {
      const box = natural[i] + spare;
      sheet.rect(x, strip, box, size * 2.7, { fill: PANEL, stroke: INK, "stroke-width": 1.4, rx: 4 });
      sheet.text(x + box / 2, strip + size * 1.35 + size * 0.36, test, { weight: 600, anchor: "middle" });
      x += box + gap;
    });
    status(sheet, high);
    return sheet.finish(high);
  },
};
