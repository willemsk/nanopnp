// D3-03, what the reference solved: the pore, five spheres and fifteen positions, drawn to scale.

import { EDGE, INK, SERIES, Sheet, linear, number } from "./shared/draw.js";
import { cut, leader, status } from "./shared/pore.js";
import { both } from "./shared/signs.js";

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const { radius_nm: radius, membrane_nm: thick, ratios, positions_nm: places, conditions } = data;
    // One scale along the axis and across it, in px to the nm.
    const scale = 23;
    const x1 = 33 * scale;
    const at = linear([0, 1], [x1 / 2, x1 / 2 + scale]);
    const [y0, y1] = [0, high - size * 2.6];
    const axis = (y0 + y1) / 2;
    const slab = [at(-thick / 2), at(thick / 2)];
    cut(sheet, { x: [0, x1], y: [y0, y1], slab, axis, half: radius * scale, charges: 12 });

    sheet.line(4, axis, x1 - 4, axis, { stroke: EDGE, "stroke-width": 1.4 });
    for (const ratio of [...ratios].reverse()) {
      sheet.add("circle", { cx: at(0), cy: axis, r: ratio * radius * scale, fill: "#5b3fd6", "fill-opacity": 0.09, stroke: SERIES[0], "stroke-width": 1.8, "data-ratio": ratio });
    }
    for (const z of places) sheet.line(at(z), axis - 7, at(z), axis + 7, { stroke: INK, "stroke-width": 2, "data-z": z });
    sheet.lines(at(places.at(-1)) + size, axis + size * 2.6, [`${places.length} positions,`, `${number(places[0])} to +${places.at(-1)} nm`], { anchor: "end", weight: 600 });

    // Each circle's number stands at the end of a line from its rim, in the reservoir at the right.
    const column = slab[1] + size * 1.6;
    const row = (i) => axis - radius * scale + size * (0.75 + 1.12 * i);
    sheet.text(column, row(-1) - size * 0.3, "ratio:", { weight: 600 });
    [...ratios].reverse().forEach((ratio, i) => {
      const y = row(i) - size * 0.36;
      const r = ratio * radius * scale;
      const turn = Math.PI / 4;
      const [a, b] = [at(0) + r * Math.cos(turn), axis - r * Math.sin(turn)];
      leader(sheet, column - 4, y, a, b);
      sheet.text(column, row(i), number(ratio), { weight: 600 });
    });

    both(sheet, slab[0] + 34, axis - radius * scale + 3, slab[0] + 34, axis - 3);
    sheet.lines(slab[0] - size * 0.7, axis - radius * scale * 0.62, ["pore radius", `${radius} nm`], { weight: 600, anchor: "end" });
    leader(sheet, slab[0] - size * 0.4, axis - radius * scale * 0.62, slab[0] + 28, axis - radius * scale * 0.55);
    both(sheet, slab[0], y1 - size * 0.5, slab[1], y1 - size * 0.5);
    sheet.text(at(0), y1 - size * 1.05, `membrane ${thick} nm`, { anchor: "middle", weight: 600 });

    const x = x1 + size * 2.2;
    const large = size * 1.3;
    const lines = [...conditions, "kT: the thermal energy"];
    lines.forEach((line, i) => {
      const y = axis + (i - 1) * large * 3 + large * 0.36;
      if (i) sheet.line(x, y - large * 1.9, width, y - large * 1.9, { stroke: EDGE });
      sheet.text(x, y, line, { size: large });
    });
    status(sheet, high);
    return sheet.finish(high);
  },
};
