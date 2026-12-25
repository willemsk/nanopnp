// D5a-05, how far the prototype moves v1's results, with every bar drawn to scale.

import { EDGE, INK, PANEL, SERIES, Sheet, axisBelow, hatch, linear, number } from "./shared/draw.js";
import { status } from "./shared/pore.js";

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const large = size * 1.1;
    const { current_within: near, flow_low_salt: low, flow_high_salt: strong, salt_uncharged: salt } = data;
    const [x0, x1] = [size * 1.5, width * 0.62];
    const at = linear([-25, 5], [x0, x1]);
    const foot = high - size * 4.9;
    const step = foot / 4;
    const tall = step * 0.44;
    const row = (i) => i * step + step * 0.5;
    const hatched = hatch(sheet, view.title, SERIES[0]);
    const range = { fill: hatched, stroke: SERIES[0], "stroke-width": 1.4 };
    const bar = (i, a, b, look) => sheet.rect(Math.min(at(a), at(b)), row(i) - tall / 2, Math.abs(at(b) - at(a)), tall, { ...look, "data-from": a, "data-to": b });
    for (let tick = -25; tick <= 5; tick += 5) sheet.line(at(tick), 0, at(tick), foot);

    bar(0, -near, near, range);
    bar(1, 0, low[0], { fill: SERIES[0] });
    bar(1, low[0], low[1], range);
    bar(2, 0, strong, { fill: SERIES[0] });
    bar(3, 0, salt, { fill: SERIES[2] });
    sheet.line(0, 3 * step, width, 3 * step, { stroke: EDGE, "stroke-width": 1.2 });
    sheet.line(at(0), 0, at(0), foot, { stroke: INK, "stroke-width": 2 });

    const say = (i, lines, x = at(1) + size * 0.6) => sheet.lines(x, row(i) + large * 0.36 - (lines.length - 1) * large * 0.675, lines, { size: large, weight: 600, halo: PANEL });
    say(0, [`current, charged cylinder: within ${near} %`, `cation's share: moves by about ${data.share_by}`]);
    say(1, [`water flow: ${number(low[0])} to ${number(low[1])} % at 0.1 M`]);
    say(2, [`${number(strong)} % at 1 M`]);
    say(3, ["salt through an uncharged pore,", `unequal reservoirs: ${number(salt)} %`]);
    axisBelow(sheet, at, [-25, -20, -15, -10, -5, 0, 5], { x0, x1, y: foot, title: "change against v1, %", label: (t) => (t > 0 ? `+${t}` : number(t)) });
    status(sheet, high, "reported, outside the verdict");
    return sheet.finish(high);
  },
};
