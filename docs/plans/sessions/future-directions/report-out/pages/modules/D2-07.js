// D2-07, where the check put the failure: the mouths of a pore that carries the cation alone.

import { INK, PANEL, Sheet, element, wrapped } from "./shared/draw.js";
import { ANION, CATION, chain, current, cut, ion, leader, status } from "./shared/pore.js";

/** The ions of a cloud about a mouth's rim, outwards and away from the axis; both are only drawn. */
const CLOUD = [[6, 24], [10, 8], [24, 30], [30, 14], [46, 24], [48, 6], [66, 16]];

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    // The pore and the chains stand as on D2-02, without its inset.
    const [x0, x1] = [70, width - 40];
    const middle = (x0 + x1) / 2;
    const slab = [middle - 165, middle + 165];
    const [y0, y1, half] = [84, 244, 46];
    const axis = (y0 + y1) / 2;
    cut(sheet, { x: [x0, x1], y: [y0, y1], slab, axis, half, charges: 10 });

    // A faint cloud of cations around each mouth.
    const defs = element("defs");
    const fade = element("radialGradient", { id: `${view.title}-cloud` });
    for (const [offset, opacity] of [[0, 0.42], [0.55, 0.2], [1, 0]]) fade.append(element("stop", { offset, "stop-color": CATION, "stop-opacity": opacity }));
    defs.append(fade);
    sheet.root.append(defs);
    slab.forEach((face, i) => {
      const side = i ? 1 : -1;
      sheet.add("ellipse", { cx: face + side * 14, cy: axis, rx: 96, ry: half + 26, fill: `url(#${view.title}-cloud)` });
      sheet.group({ opacity: 0.62 }, () => {
        for (const [out, up] of CLOUD) for (const way of [-1, 1]) {
          // The struck-through arrow has its own place above the axis at the right mouth.
          if (i && way < 0 && (up > 10 || out <= 10)) continue;
          ion(sheet, 1, face + side * out, axis + way * up, 7);
        }
      });
    });

    // The conduction that the model leaves out: a current arrow along the cloud, struck through.
    const [from, to, y] = [slab[1] - 34, slab[1] + 84, axis - 26];
    current(sheet, [from, to], y, 5);
    const cross = (colour, wide) => sheet.line((from + to) / 2 - 24, y + 18, (from + to) / 2 + 14, y - 18, { stroke: colour, "stroke-width": wide, "stroke-linecap": "round" });
    cross(PANEL, 9);
    cross(INK, 3.6);
    const said = wrapped("the spike's reading, supported and not proved: conduction along the double layer is missing", size, 440, { weight: 600 });
    const place = width - 40 - 440;
    sheet.lines(place, size * 1.1, said, { weight: 600 });
    leader(sheet, to - 14, y - 15, to + 10, size * (0.3 + 1.35 * said.length) + 4);

    // Both chains: the anion's faint, the cation's with its mouths' resistors enlarged and marked.
    const [one, two] = [306, 366];
    const at = [slab[0] - 34, middle, slab[1] + 34];
    const ends = [x0 + 6, x1 - 6];
    for (const x of [at[0], at[2]]) sheet.rect(x - 68, one - 30, 136, 60, { fill: "#ece7ff", stroke: CATION, "stroke-width": 1, rx: 6 });
    sheet.group({ opacity: 0.32 }, () => {
      chain(sheet, ends, two, [[at[0], 72], [at[1], 170], [at[2], 72]], ANION);
      for (const x of ends) sheet.line(x, one, x, two + 1.3, { stroke: INK, "stroke-width": 2.6 });
      sheet.text(ends[0] - 16, two + size * 0.36, "Cl⁻", { anchor: "end", weight: 600 });
    });
    chain(sheet, ends, one, [[at[0], 112, 20], [at[1], 150], [at[2], 112, 20]], CATION);
    sheet.text(ends[0] - 16, one + size * 0.36, "Na⁺", { anchor: "end", weight: 600 });

    const told = wrapped("by arithmetic: Na⁺ alone at bulk mouths meets 2.55 times the uncharged mouth resistance", size, 400, { weight: 600 });
    const line = two + size * 3;
    sheet.lines(middle, line, told, { weight: 600, anchor: "middle" });
    // Each leader passes beside the anion's resistor and not over it.
    for (const side of [-1, 1]) leader(sheet, middle + side * (at[2] - middle - 56), one + 30, middle + side * 128, line - size * 1.1);
    status(sheet, high);
    return sheet.finish(high);
  },
};
