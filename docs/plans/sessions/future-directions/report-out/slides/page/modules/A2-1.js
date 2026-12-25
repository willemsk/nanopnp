// A2-1, the cloud of Na+ at the mouth as the wall's charge grows. Each frame is one solve.

import { EDGE, INK, MUTED, linear, number } from "./shared/draw.js";
import { SOLID, done, inside, scaleBar, sheet } from "./shared/kit.js";

const BANDS = ["#fbfaff", "#ece7ff", "#d8cefb", "#beaff4", "#a28fea", "#8670dd", "#6a51cb", "#4d37ab", "#2f1f7a"];
const REACH = 5.2; // nm on either side of the axis
const FLOOR = 1.0; // nm above the middle of the membrane
const PICTURES = [["solved", "full model"], ["V3", "what the original model assumes"]];

export default {
  table: "A2-1",
  swept: "wall charge",
  frames: (data) => data.frames.length,
  openingFrame: (data) => data.frames.length - 1,
  frameName: (data, i) => `${number(data.frames[i].wall_charge_C_m2)} C/m²`,

  draw(data, state, view) {
    const s = sheet(view);
    const frame = data.frames[state.frame];
    const [top, foot] = [34, view.height - 4];
    const scale = Math.min((foot - top) / (data.window_nm[1] - 1.2 - FLOOR), (view.width - 260) / 2 / (2 * REACH));
    const tall = FLOOR + (foot - top) / scale;
    const wide = 2 * REACH * scale;
    const face = data.membrane_nm[1];
    const v = linear([tall, FLOOR], [top, foot]);
    const zero = v(0);
    PICTURES.forEach(([key, title], i) => {
      const x = i * (wide + 30);
      const middle = x + wide / 2;
      s.text(x, 20, title, { weight: 650, size: 20 });
      inside(s, [x, top, wide, foot - top], () => {
        s.rect(x, top, wide, foot - top, { fill: SOLID });
        for (const side of [1, -1]) {
          s.group({ transform: `matrix(${side * scale} 0 0 ${-scale} ${middle} ${zero})`, "fill-rule": "evenodd" }, () => {
            frame.bands[key].forEach((paths, band) => {
              if (paths.length) s.add("path", { d: paths.join(""), fill: BANDS[band], stroke: BANDS[band], "stroke-width": 0.04 });
            });
          });
          s.curve([[middle + side * wide, v(face)], [middle + side * scale, v(face)], [middle + side * scale, foot]], { stroke: INK, "stroke-width": 1.8 });
        }
      });
      s.rect(x, top, wide, foot - top, { fill: "none", stroke: EDGE });
      s.text(middle + (scale * (1 + REACH)) / 2, (v(face) + foot) / 2 + 6, "membrane", { anchor: "middle" });
      if (!i) scaleBar(s, x + 16, top + 40, 2 * scale, "2 nm");
    });

    // The bands of the maps, the largest at the top.
    const x = 2 * wide + 76;
    s.lines(x, 20, ["Na⁺ over", "its bulk value"], { weight: 650 });
    const [from, step] = [66, (view.height - 66 - 74) / BANDS.length];
    BANDS.forEach((fill, i) => {
      const y = from + (BANDS.length - 1 - i) * step;
      s.rect(x, y, 34, step, { fill, stroke: EDGE, "stroke-width": 0.8 });
      if (i) s.text(x + 44, y + step + 6, number(data.levels[i]), { fill: MUTED });
    });
    s.lines(x, view.height - 32, ["NaCl 0.01 M,", "radius 1 nm"]);
    return done(s);
  },
};
