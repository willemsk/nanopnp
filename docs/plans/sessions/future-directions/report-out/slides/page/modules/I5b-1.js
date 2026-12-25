// I5b-1, the second run: the seconds that a step of the solver takes, for three models.

import { INK, MUTED, number } from "./shared/draw.js";
import { LOOKS, done, plot, sheet } from "./shared/kit.js";

const MODELS = [["A", "ePNP", ["ePNP-NS"]], ["C+", "consistent", ["consistent", "model"]], ["S", "coupled", ["coupled-flux", "model"]]];

export default {
  table: "I5b-1",
  controls: () => [
    { key: "pore", label: "Pore", opening: "K1", options: [["K1", "base pore, 0.1 M"], ["P", "long pore, 0.5 M"]] },
    { key: "mode", label: "Stabilisation", opening: "none", options: [["none", "none"], ["slcw", "both terms"]] },
  ],

  draw(data, { pore, mode }, view) {
    const s = sheet(view);
    // One scale for each pore, so that the second control shows the cost of the stabilisation.
    const top = pore === "K1" ? 7 : 3.2;
    const rungs = pore === "K1" ? [0, 1, 2, 3, 4, 5, 6] : [0, 0.5, 1, 1.5, 2, 2.5, 3];
    s.text(0, 20, "seconds for one step", { weight: 650 });
    s.text(view.width, 20, "timed after the independent check, exploratory", { anchor: "end", fill: MUTED });
    const box = [44, 40, view.width - 50, view.height - 124];
    const { u, v } = plot(s, box, { across: [0, 3], along: [0, top], ticks: [], rungs, rung: (t) => number(t) });
    MODELS.forEach(([model, look, words], i) => {
      const row = data.rows.find((each) => each.run === 2 && each.case === pore && each.mode === mode && each.model === model);
      const { colour } = LOOKS[look];
      const x = u(i + 0.36);
      row.seconds.forEach((value, k) => s.add("circle", { cx: x + ((k * 0.618) % 1) * 84 - 42, cy: v(value), r: 5.5, fill: colour, "fill-opacity": 0.55 }));
      s.line(x - 58, v(row.median_s), x + 58, v(row.median_s), { stroke: INK, "stroke-width": 4 });
      s.text(x + 70, v(row.median_s) + 9, number(row.over_v1, 1), { weight: 700, size: 27, fill: colour });
      if (i === 1) s.lines(x + 70, v(row.median_s) - 47, ["times as long", "as ePNP-NS"], { fill: colour });
      s.lines(x, view.height - 58, words, { anchor: "middle", weight: 650, size: 20, fill: colour });
    });
    return done(s);
  },
};
