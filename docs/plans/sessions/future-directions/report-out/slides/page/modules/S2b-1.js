// S2b-1, the ranks of the three models on the pores of the second study.

import { done, rankKey, ranks, sheet } from "./shared/kit.js";

const MODELS = [["W1", "Single series"], ["W2", "Corrected ion-specific model"], ["V3", "Original model"]];

export default {
  table: "S2b-1",
  draw(data, state, view) {
    const s = sheet(view);
    const [first, gap] = [78, 20];
    const wide = (view.width - first - 2 * gap) / 3;
    MODELS.forEach(([value, title], i) => {
      const x = first + i * (wide + gap);
      ranks(s, [x, 38, wide, view.height - 134], data.cells, { value, floor: data.floor, title, rows: !i, size: 20 });
    });
    rankKey(s, first, view.height - 8, "too close to rank, not scored");
    return done(s);
  },
};
