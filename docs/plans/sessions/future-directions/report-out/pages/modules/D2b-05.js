// D2b-05, the pores of Spike 2 and the new ones of Spike 2b, by concentration and radius, to scale.

import { EDGE, FRAME, INK, PANEL, SERIES, Sheet, linear, logarithmic, number, wrapped } from "./shared/draw.js";
import { frame } from "./shared/plot.js";
import { status } from "./shared/pore.js";

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const [seen, fresh] = data.sets;
    const looks = [{ fill: PANEL, stroke: INK, "stroke-width": 2 }, { fill: SERIES[0], stroke: SERIES[0] }];
    const put = (i, x, y) => sheet.marker(i ? "circle" : "square", x, y, size * 0.42, looks[i]);

    let x = 0;
    [`Spike 2: ${seen.pores} pores, seen`, `Spike 2b: ${fresh.pores} new pores`].forEach((words, i) => {
      put(i, x + size * 0.5, size * 0.65);
      sheet.text(x + size * 1.4, size, words, { weight: 600 });
      x += sheet.measure(words, { weight: 600 }) + size * 3.4;
    });

    const [x0, x1, y0, y1] = [size * 3.2, width * 0.655, size * 5.4, high - size * 3.4];
    const across = linear([0, 5.35], [x0, x1]);
    const up = logarithmic([0.0068, 1.45], [y1, y0]);
    const from = across(data.second_range_nm);
    sheet.rect(from, y0, x1 - from, y1 - y0, { fill: FRAME });
    frame(sheet, { x0, x1, y0, y1, across, up, xticks: [0, 1, 2, 3, 4, 5], yticks: [0.01, 0.1, 1], xtitle: "radius, nm", grid: false });
    sheet.text(0, y0 - size * 1.95, "NaCl concentration, M");
    sheet.line(from, y0 - size * 1.3, from, y1, { stroke: INK, "stroke-width": 1.8, "stroke-dasharray": "7 4" });
    sheet.text(from + size * 0.5, y0 - size * 0.55, `second range: radius of ${data.second_range_nm} nm and above`);
    data.sets.forEach((set, i) => {
      for (const c of set.concentration_M) for (const r of set.radius_nm) put(i, across(r), up(c));
    });

    const { pores, thickness_nm: thick, wall_charge_C_m2: charge } = data.block;
    const left = x1 + size * 2.6;
    const large = size * 1.15;
    const lines = wrapped(`block beyond Spike 2's ranges, scored apart: ${pores} pores, a ${thick} nm membrane or ${number(charge)} C/m²`, large, width - left - size * 2.6);
    const tall = lines.length * large * 1.35 + size * 2.2;
    const top = (y0 + y1 - tall) / 2;
    sheet.rect(left, top, width - left - 1, tall, { fill: PANEL, stroke: EDGE, "stroke-width": 1.6, rx: 6 });
    sheet.lines(left + size * 1.3, top + size * 1.1 + large, lines, { size: large });
    status(sheet, high, "registered");
    return sheet.finish(high);
  },
};
