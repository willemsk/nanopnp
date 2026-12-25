// A5c-1, the pH along the pore for three models of the buffer. Each frame is one solve of each.

import { DASHES, INK, MUTED, SERIES, number } from "./shared/draw.js";
import { LIQUID, done, plot, sheet } from "./shared/kit.js";

const MODELS = [["Bf", "two equations: fast reactions", SERIES[0], ""], ["s=1", "reactions at their real rate", SERIES[2], DASHES[1]], ["s=0", "no reaction", SERIES[1], DASHES[2]]];

export default {
  table: "A5c-1",
  swept: "bias",
  frames: (data) => data.frames.length,
  openingFrame: (data) => data.frames.length - 1,
  frameName: (data, i) => `${data.frames[i].bias_mV > 0 ? "+" : ""}${number(data.frames[i].bias_mV)} mV`,

  draw(data, { frame }, view) {
    const s = sheet(view);
    const box = [50, 112, view.width - 64, view.height - 178];
    MODELS.forEach(([, words, colour, dash], i) => {
      const y = 16 + i * 27;
      s.line(view.width - 340, y - 6, view.width - 294, y - 6, { stroke: colour, "stroke-width": 4.4, "stroke-dasharray": dash });
      s.text(view.width - 284, y, words, { weight: 600 });
    });
    s.text(0, 98, "pH on the axis", { weight: 650 });
    const { u, v } = plot(s, box, { across: [-6, 6], along: [3.55, 4.12], ticks: [-6, -3, 0, 3, 6], rungs: [3.6, 3.7, 3.8, 3.9, 4, 4.1], label: (t) => number(t), rung: (t) => number(t, 1), title: "position along the axis, nm", grid: false });
    const [a, b] = data.membrane_nm.map(u);
    s.root.insertBefore(s.rect(a, box[1], b - a, box[3], { fill: LIQUID }), s.root.children[2]);
    for (const x of [a, b]) s.line(x, box[1], x, box[1] + box[3], { stroke: INK, "stroke-dasharray": "4 5" });
    s.text((a + b) / 2, box[1] + 26, "inside the membrane", { anchor: "middle", fill: MUTED });
    for (const [key, , colour, dash] of MODELS) {
      s.curve(data.frames[frame].models[key].pH.map((value, k) => [u(data.z_nm[k]), v(value)]), { stroke: colour, "stroke-width": 4.4, "stroke-dasharray": dash });
    }
    return done(s);
  },
};
