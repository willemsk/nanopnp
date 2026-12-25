// D1-02, the idea of Spike 1: one solve from the parameters to the current, and one back to them all.

import { INK, PANEL, SERIES } from "./shared/draw.js";
import { arrow, card, centred, done, sheet } from "./shared/kit.js";

const COUNT = 11;
const BACK = SERIES[0];
const STEPS = [["mesh: the triangles", "on which we solve"], ["distance", "to the wall"], ["equations", "of the model"]];
const WIDE = [214, 150, 164];

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const { width, height } = view;
    const [top, foot] = [52, height - 56];
    const middle = (top + foot) / 2;
    const row = (i) => top + ((i + 0.5) * (foot - top)) / COUNT;
    const [first, last] = [56, width - 62];
    s.text(first - 10, height - 14, "11 parameters", { anchor: "start", weight: 600, size: 20 });
    s.text(last, height - 14, "current", { anchor: "middle", weight: 600, size: 20 });

    // Forwards, box by box.
    const [from, to] = [first + 128, last - 44];
    const gap = (to - from - WIDE.reduce((a, b) => a + b)) / 3;
    const [high, line] = [84, middle - 22];
    s.curve([[first + 14, line], [from - 14, line]], { stroke: INK, "stroke-width": 3 });
    let x = from;
    STEPS.forEach((words, i) => {
      arrow(s, i ? x - gap + 4 : from - 30, line, x - 4, line);
      card(s, x, line - high / 2, WIDE[i], high, { stroke: INK, "stroke-width": 2 });
      centred(s, x + WIDE[i] / 2, line, words, { size: 19 });
      x += WIDE[i] + gap;
    });
    arrow(s, x - gap + 4, line, last - 36, line);
    s.text((from + to) / 2, line - high / 2 - 16, "one solve of the pore", { anchor: "middle", size: 21, weight: 650 });

    // Backwards in one step, to every parameter.
    const back = foot - 12;
    const hub = from - 8;
    s.curve([[last, middle + 34], [last, back], [hub, back]], { stroke: BACK, "stroke-width": 4, "stroke-dasharray": "11 7" });
    for (let i = 0; i < COUNT; i += 1) {
      arrow(s, hub, back, first + 13, row(i), { width: 1.8, head: 9, colour: BACK });
      s.add("circle", { cx: first, cy: row(i), r: 7.5, fill: INK });
    }
    s.text((from + to) / 2, back + 32, "one adjoint solve, back to every parameter", { anchor: "middle", size: 21, weight: 650, fill: BACK });
    s.add("circle", { cx: last, cy: line, r: 34, fill: PANEL, stroke: INK, "stroke-width": 3 });
    s.text(last, line + 10, "I", { anchor: "middle", size: 28, weight: 650 });
    return done(s);
  },
};
