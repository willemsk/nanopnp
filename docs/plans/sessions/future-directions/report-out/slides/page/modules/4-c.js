// 4-c with the shares of S4-3: ions at a charged wall, whose charge is whole or scaled.

import { EDGE, FRAME, INK, MUTED, PANEL } from "./shared/draw.js";
import { CL, NA, done, scaleBar, sheet, tag, tile } from "./shared/kit.js";

// The charged sites of a face lie on a grid, and the two faces carry the same total charge.
const FACES = [["W1", 3, 6, "18 whole charges", INK], ["W2′", 4, 6, "24 charges of 0.75", MUTED]];

export default {
  table: "S4-3",
  size: [1184, 396],
  draw(data, state, view) {
    const s = sheet(view);
    tile(s, "charged-wall", 0, 0, 480, 384);
    s.rect(0, 0, 480, 384, { fill: "none", stroke: EDGE });
    [["Na⁺", NA], ["Cl⁻", CL], ["water", "#8fc4d4"]].forEach(([words, fill], i) => {
      tag(s, 34, 28 + i * 27, words, { weight: 600 });
      s.add("circle", { cx: 18, cy: 22 + i * 27, r: 8, fill, stroke: INK });
    });
    tag(s, 14, 372, "charged wall", { weight: 650 });
    s.rect(346, 342, 128, 36, { fill: PANEL, opacity: 0.88, rx: 3 });
    scaleBar(s, 358, 372, (480 / 4.6) * 1, "1 nm");

    const side = 224;
    s.text(840, 300, "share of the wall's charge balanced within 0.575 nm", { anchor: "middle", weight: 650, size: 19 });
    FACES.forEach(([wall, across, along, words, fill], i) => {
      const x = 524 + i * 340;
      s.text(x, 18, words, { weight: 650, size: 21 });
      s.rect(x, 34, 1.32 * side, side, { fill: FRAME, stroke: EDGE });
      for (let a = 0; a < across; a += 1) {
        for (let b = 0; b < along; b += 1) {
          // The face is square; its longer row lies along the page.
          const [u, v] = [x + ((b + 0.5) * 1.32 * side) / along, 34 + ((a + 0.5) * side) / across];
          const r = fill === INK ? 14 : 14 * Math.sqrt(0.75);
          s.add("circle", { cx: u, cy: v, r, fill });
          s.line(u - r * 0.5, v, u + r * 0.5, v, { stroke: PANEL, "stroke-width": 2.6 });
        }
      }
      const share = data.walls.find((each) => each.wall === wall).share;
      const long = 1.32 * side;
      s.rect(x, 320, long, 40, { fill: PANEL, stroke: INK, "stroke-width": 1.8 });
      s.rect(x, 320, share * long, 40, { fill: NA });
      s.text(x + share * long - 12, 348, `${Math.round(100 * share)}%`, { anchor: "end", weight: 700, size: 24, fill: PANEL });
    });
    return done(s);
  },
};
