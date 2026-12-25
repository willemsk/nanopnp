// 4-e, the idea of Spike 4: a diffusivity from the spreading of the ions, and its correction.

import { INK, MUTED, PANEL, number, stroke } from "./shared/draw.js";
import { NA, done, plot, sheet, tag, tile } from "./shared/kit.js";

const [SIXTH, CORRECTION] = [1.12, 0.2]; // 1e-9 m²/s; tiles.py prints the first

export default {
  draw(_, state, view) {
    const s = sheet(view);
    const bar = 92;
    const box = [44, 34, view.width - 66, view.height - bar - 96];
    tile(s, "displacement", ...box);
    s.text(0, 18, "mean-square displacement of Na⁺, nm²", { weight: 650 });
    s.text(view.width, 18, "scaled model, 1 mol/kg", { anchor: "end", fill: MUTED });
    const { u, v } = plot(s, box, { across: [0, 300], along: [0, 2.4], ticks: [0, 100, 200, 300], rungs: [0, 1, 2], label: (t) => number(t), rung: (t) => number(t), title: "lag time, ps", grid: false });
    s.text((u(20) + u(200)) / 2, v(0) - 14, "fitted here", { anchor: "middle", weight: 600 });
    const entries = [["average of all 100", { colour: NA, width: 5 }], ["ten single pieces of the simulation", { colour: "#b9b2d8", width: 2 }]];
    entries.forEach(([words, { colour, width }], i) => {
      const y = v(2.12) + i * 28;
      stroke(colour, "", { "stroke-width": width })(s, u(8), y - 6, 30);
      tag(s, u(8) + 42, y, words, { opacity: 0.75 });
    });

    // The result: a sixth of the slope and the correction, on one bar.
    const y = view.height - bar + 34;
    const unit = (view.width - 10) / 1.4;
    s.text(0, y - 12, "diffusivity, 10⁻⁹ m²/s", { weight: 650 });
    s.rect(0, y, SIXTH * unit, 42, { fill: NA });
    s.rect(SIXTH * unit, y, CORRECTION * unit, 42, { fill: "#d8cefb", stroke: NA, "stroke-width": 2 });
    s.text((SIXTH * unit) / 2, y + 28, `a sixth of the slope: ${number(SIXTH, 2)}`, { anchor: "middle", weight: 650, size: 20, fill: PANEL });
    s.text((SIXTH + CORRECTION / 2) * unit, y - 12, `correction: +${number(CORRECTION, 2)}`, { anchor: "middle", weight: 650, fill: INK });
    return done(s);
  },
};
