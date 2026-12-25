// S3-1, the landscape's error against the ratio, for each route and each condition.

import { EDGE, FRAME, INK, MUTED, PANEL, RAMP, SERIES, Sheet, heading, legend, linear, number } from "./shared/draw.js";
import { notes } from "./shared/plot.js";

const RATIOS = [0.1, 0.2, 0.3, 0.5, 0.7];
const CONDITIONS = [[50, 0], [25, -4], [50, -4], [100, -4], [50, -8]];
const ROUTES = [["O1", 2.9], ["O2", 4.7]];

/** A state is told by its shape and its fill. */
const STATE = {
  holds: { shape: "circle", fill: SERIES[0], stroke: PANEL },
  undecided: { shape: "diamond", fill: PANEL, stroke: INK },
  fails: { shape: "square", fill: INK, stroke: PANEL },
};
const put = (sheet, state, x, y) => {
  const { shape, fill, stroke } = STATE[state];
  sheet.marker(shape, x, y, sheet.size * 0.36, { fill, stroke, "stroke-width": state === "undecided" ? 2 : 1 });
};

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  O1: "Drift estimate: largest difference of the landscape, kT",
  O2: "Reciprocal estimate: largest difference of the landscape, kT",
  mark: "allowed error",
  axis: "ratio of the sphere's radius to the pore's",
  sphere: "sphere",
  status: "registered, mark L1",
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? 0 : heading(sheet, "S3-1", words.status);
    const mark = (s, x, at, wide, px) => {
      s.rect(x, at - px, wide, 2 * px, { fill: RAMP[3] });
      s.line(x, at, x + wide, at, { stroke: INK, "stroke-width": 1.8 });
    };
    y = legend(sheet, [
      ...Object.keys(STATE).map((state) => ({ name: state, swatch: size, draw: (s, x, at) => put(s, state, x + size / 2, at) })),
      { name: `${words.mark}, ± ${data.band_kT} kT`, draw: (s, x, at, wide) => mark(s, x, at, wide, size * 0.45) },
    ], 0, y + size * (high ? 1.05 : 0.9), width);

    // Conditions stand side by side where each ratio has room for its number.
    const beside = width >= 820;
    const [across, down] = beside ? [CONDITIONS, ROUTES] : [ROUTES, CONDITIONS];
    const gutter = size * 2.2;
    const gap = size * 0.8;
    const wide = (width - gutter - gap * (across.length - 1)) / across.length;
    y += size * 0.8;
    // A slide gives the rows what its height leaves, on one scale for both.
    const total = ROUTES.reduce((sum, [, most]) => sum + most, 0);
    const unit = high ? (high - y - size * 12) / total : size * 6.7;
    const title = ([bias, charge]) => `+${bias} mV, ${number(charge)} e`;
    if (beside) CONDITIONS.forEach((condition, i) => sheet.text(gutter + i * (wide + gap), y + size * 0.4, title(condition), { weight: 650 }));
    else ROUTES.forEach(([route], i) => sheet.text(gutter + i * (wide + gap), y + size * 0.4, `route ${route}`, { weight: 650 }));
    down.forEach((second) => {
      const top = y + size * (high ? 2.6 : 3);
      const most = beside ? second[1] : 4.7;
      const foot = top + most * unit;
      sheet.text(0, top - size * 0.6, beside ? words[second[0]] : `${title(second)}, kT`, { weight: beside ? undefined : 650 });
      const up = linear([0, most], [foot, top]);
      across.forEach((first, i) => {
        const [route, [bias, charge]] = beside ? [second[0], first] : [first[0], second];
        const x0 = gutter + i * (wide + gap);
        const at = linear([-0.5, 4.5], [x0, x0 + wide]);
        sheet.rect(x0, top, wide, foot - top, { fill: FRAME });
        for (let tick = 0; tick <= most; tick += 1) {
          sheet.line(x0, up(tick), x0 + wide, up(tick));
          if (i === 0) sheet.text(x0 - 6, up(tick) + size * 0.35, number(tick), { anchor: "end", fill: MUTED });
        }
        sheet.line(x0, foot, x0 + wide, foot, { stroke: EDGE });
        RATIOS.forEach((ratio, k) => {
          const x = at(k);
          sheet.text(x, foot + size * 1.25, number(ratio), { anchor: "middle", fill: MUTED });
          const row = data.rows.find((each) => each.route === route && each.ratio === ratio && each.bias_mV === bias && each.charge_e === charge);
          if (!row) {
            sheet.text(x + size * 0.35, foot - size * 0.5, "not run", { fill: MUTED, rotate: -90, halo: high ? FRAME : undefined });
            return;
          }
          const half = (wide / 5) * 0.42;
          mark(sheet, x - half, up(row.mark_kT), 2 * half, up(0) - up(data.band_kT));
        });
        for (const row of data.rows) {
          if (row.route !== route || row.bias_mV !== bias || row.charge_e !== charge) continue;
          const x = at(RATIOS.indexOf(row.ratio));
          put(sheet, row.state, x, up(row.difference_kT));
          // The number stands beside its point and clear of the mark: over the mark's band where the
          // point is in it or above, else over the point where there is room, else under it.
          const own = up(row.difference_kT);
          const [ceiling, floor] = [up(row.mark_kT + data.band_kT), up(row.mark_kT - data.band_kT)];
          let line = own - size * 0.6;
          if (high || own < floor) line = Math.min(own - size * 0.72, ceiling - size * 0.3);
          else if (own - floor < size * 1.6) line = own + size * 1.3;
          sheet.text(x, line, number(row.difference_kT, 2), { anchor: "middle", size: size * (high ? 0.95 : 0.93), halo: high ? FRAME : undefined, weight: row.state === "holds" ? undefined : 650 });
        }
      });
      y = foot + size * 1.4;
    });
    y += size * 1.5;
    sheet.text(gutter + (width - gutter) / 2, y, words.axis, { anchor: "middle" });
    y = notes(sheet, y + size * (high ? 0 : 0.4), [`The ratio also changes the ${words.sphere}'s surface potential and its screening.`]);
    if (!high) return sheet.finish(y);
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
