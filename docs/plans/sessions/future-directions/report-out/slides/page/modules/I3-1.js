// I3-1 with the errors of S3-1: the energy of the sphere along the pore, solved and estimated.

import { FAIL, INK, MUTED, PASS, SERIES, number } from "./shared/draw.js";
import { done, key, plot, sheet } from "./shared/kit.js";

const ESTIMATE = "O1"; // the simple estimate, which the plan may use
const SIZES = [[0.1, "0.1 holds"], [0.2, "0.2 holds"], [0.3, "0.3 undecided"], [0.5, "0.5 fails in some cases"], [0.7, "0.7 fails in some cases"]];
const CASES = [["50 0", "+50 mV, 0 e"], ["25 -4", "+25 mV, −4 e"], ["50 -4", "+50 mV, −4 e"], ["100 -4", "+100 mV, −4 e"], ["50 -8", "+50 mV, −8 e"]];
const COLOURS = { holds: PASS, undecided: MUTED, fails: FAIL };

export default {
  table: "I3-1",
  controls: (data) => {
    // One case was not solved, so each of its two choices rules the other out.
    const missing = (size, given) => !data.sets.some((each) => each.ratio === size && `${each.bias_mV} ${each.charge_e}` === given);
    return [
      { key: "size", label: "Size of the sphere", opening: 0.2, options: SIZES, barred: (size, state) => missing(size, state.given) },
      { key: "given", label: "Voltage and charge", opening: "50 -4", options: CASES, barred: (given, state) => missing(state.size, given) },
    ];
  },

  draw(data, { size, given }, view) {
    const s = sheet(view);
    const mine = (each) => each.ratio === size && `${each.bias_mV} ${each.charge_e}` === given;
    const { z_nm: z, parts } = data.sets.find(mine);
    const mark = data.marks.find((each) => each.route === ESTIMATE && mine(each));
    const [solved, estimated] = ["reference", ESTIMATE].map((key) => parts.whole[key].landscape_kT);

    s.text(0, 22, `largest difference ${number(mark.difference_kT, 2)} kT`, { size: 23, weight: 700, fill: COLOURS[mark.state] });
    s.text(330, 22, `allowed ${number(mark.mark_kT, 2)} kT`, { size: 23, weight: 650 });
    s.text(view.width, 22, mark.state, { size: 23, weight: 700, anchor: "end", fill: COLOURS[mark.state] });

    const values = [...solved, ...estimated];
    const [low, high] = [Math.min(...values), Math.max(...values)];
    const room = Math.max((high - low) * 0.1, 0.3);
    const step = [0.2, 0.5, 1, 2, 5, 10, 20].find((each) => (high - low + 2 * room) / each < 7) ?? 50;
    const rungs = [];
    for (let k = Math.ceil((low - room) / step); k * step <= high + room; k += 1) rungs.push(Number((k * step).toFixed(1)));
    const box = [46, 76, view.width - 62, view.height - 142];
    const { u, v } = plot(s, box, { across: [-14.6, 14.6], along: [low - room, high + room], ticks: [-10, -5, 0, 5, 10], rungs, label: (t) => number(t), rung: (t) => number(t), title: "position of the sphere, nm", grid: false });
    const [a, b] = data.lumen_nm.map(u);
    s.root.insertBefore(s.rect(a, box[1], b - a, box[3], { fill: "#eef7fa" }), s.root.children[2]);
    s.text(0, 58, "energy, kT");
    s.text((a + b) / 2, box[1] + 24, "inside the pore", { anchor: "middle", fill: MUTED });
    const line = (values, attributes) => s.curve(values.map((e, k) => [u(z[k]), v(e)]), attributes);
    line(solved, { stroke: INK, "stroke-width": 3.4 });
    line(estimated, { stroke: SERIES[0], "stroke-width": 3.4, "stroke-dasharray": "10 7" });
    z.forEach((at, k) => s.add("circle", { cx: u(at), cy: v(solved[k]), r: 5.5, fill: INK }));
    key(s, view.width - 10, 58, [["solved with the sphere", { stroke: INK }], ["from the empty pore", { stroke: SERIES[0], "stroke-dasharray": "10 7" }]]);
    return done(s);
  },
};
