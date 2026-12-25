// S2-1 with the pores of I2-1: the ranks of the original model, and the 15 pores of a chosen group.

import { INK, MUTED, SERIES, number } from "./shared/draw.js";
import { done, plot, rankKey, ranks, sheet } from "./shared/kit.js";

const STRONGEST = -0.1;

export default {
  table: ["S2-1", "S2-2"],
  draw([map, { designs }], state, view) {
    const s = sheet(view);
    state.group ??= map.cells.find((each) => each.radius_nm === 5 && each.concentration_M === 0.1);
    const { group } = state;
    const high = view.height - 146;
    const wide = view.width * 0.53;
    s.text(0, 18, "rank correlation of the conductance", { weight: 650, size: 20 });
    s.text(wide + 54, 18, "Choose a group", { anchor: "end", fill: SERIES[0], weight: 650 });
    ranks(s, [78, 62, wide - 24, high], map.cells, {
      value: "V3",
      floor: map.floor,
      chosen: group,
      pick: (cell, words) => {
        state.group = cell;
        state.redraw();
        document.querySelector(`#slide-2-03 [aria-label="${words}"]`)?.focus({ preventScroll: true });
      },
    });
    rankKey(s, 0, view.height - 8, "too close to rank");

    // The 15 pores of the group, on the two models' own axes.
    const mine = designs.filter((each) => each.radius_nm === group.radius_nm && each.concentration_M === group.concentration_M);
    const values = mine.flatMap(({ reference, V3 }) => [reference, V3]);
    const [low, top] = [Math.min(...values), Math.max(...values)];
    const room = (top - low) * 0.09;
    const step = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50].find((each) => (top - low) / each < 5.2) ?? 100;
    const ticks = [];
    for (let k = Math.ceil((low - room) / step); k * step <= top + room; k += 1) ticks.push(Number((k * step).toFixed(2)));
    const x = wide + 150;
    const box = [x, 62, view.width - x - 20, high];
    const label = (t) => number(t);
    const { u, v } = plot(s, box, { across: [low - room, top + room], along: [low - room, top + room], ticks, rungs: ticks, label, rung: label, title: "conductance over its bulk value, full model" });
    s.text(x - 46, 48, "conductance over its bulk value, simple model");
    s.text(view.width - 12, 18, `${number(group.radius_nm)} nm, ${number(group.concentration_M)} M: ${number(group.V3, 2)}`, { anchor: "end", weight: 650, size: 20 });
    s.line(u(low - room), v(low - room), u(top + room), v(top + room), { stroke: MUTED, "stroke-width": 1.8, "stroke-dasharray": "7 5" });
    for (const { reference, V3, wall_charge_C_m2: charge } of mine) {
      s.add("circle", { cx: u(reference), cy: v(V3), r: 7, fill: SERIES[1], stroke: "#ffffff", "stroke-width": 1.2 });
      if (charge === STRONGEST) s.add("circle", { cx: u(reference), cy: v(V3), r: 12, fill: "none", stroke: INK, "stroke-width": 2.6 });
    }
    s.text(view.width, view.height - 8, "ringed: strongest wall charge, −0.1 C/m²", { anchor: "end" });
    return done(s);
  },
};
