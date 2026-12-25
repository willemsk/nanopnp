// S5b-2, Newton iterations on the path to three under-resolved configurations of pore P.

import { FRAME, INK, LINE, MUTED, PANEL, SERIES, Sheet, axisBelow, hatch, heading, legend, linear, number, wrapped } from "./shared/draw.js";
import { columns, notes } from "./shared/plot.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  A: "ePNP-NS",
  "C+": "consistent model",
  S: "coupled-flux model",
  sl: "streamline term alone",
  slcw: "with the crosswind term",
  judged: "fixed beforehand",
  axis: "Newton iterations in total",
  volts: "bias",
  status: "the framed configuration is registered: mark T2 judges slcw, and sl is reported beside it; the other two are exploratory, run after the independent check",
};
const MODELS = ["A", "C+", "S"];

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? 0 : heading(sheet, "S5b-2", words.status);
    const hatched = hatch(sheet, view.title, SERIES[1]);
    const look = { sl: { fill: SERIES[0] }, slcw: { fill: hatched, stroke: SERIES[1], "stroke-width": 1.4 } };
    const stalled = { ...look.slcw, "stroke-dasharray": "4 3" };
    const cross = (s, x, at) => s.text(x, at + size * 0.45, "×", { size: size * 1.3, weight: 700, anchor: "middle" });
    const box = (attributes) => (s, x, at, wide) => s.rect(x, at - size * 0.5, wide, size, attributes);
    y = legend(sheet, [
      { name: words.sl, draw: box(look.sl) },
      { name: words.slcw, draw: box(look.slcw) },
      { name: "a path that stalled, its bar up to the last charge solved", swatch: size * 2.6, draw: (s, x, at) => { box(stalled)(s, x, at, size * 1.9); cross(s, x + size * 2.3, at); } },
    ], 0, y + size * (high ? 1.15 : 0.9), width);

    const { across, wide, left } = columns(width, 3, size * 1.2, 800);
    const start = y - (high ? size * 0.2 : 0);
    data.groups.forEach((group, i) => {
      const registered = group.status === "registered";
      const [x, pad] = [left(i), size * (high ? 0.4 : 0.9)];
      const top = across === 1 && i ? y + size : start + size * 0.4;
      const back = sheet.rect(x + 1, top, wide - 2, 0, { fill: registered ? FRAME : PANEL, stroke: registered ? INK : LINE, "stroke-width": registered ? 1.8 : 1, rx: 4, "data-row": i });
      let at = top + size * (high ? 1.35 : 1.7);
      sheet.text(x + pad, at, words.of ? `${words.of} ${number(group.wall_nm, 1)} nm at the wall, ${number(group.charge_C_m2, 2)} C/m²` : `${number(group.wall_nm, 1)} nm at the wall, ${number(group.charge_C_m2, 2)} C/m²`, { weight: 650 });
      at += size * (high ? 1.3 : 1.4);
      sheet.text(x + pad, at, registered ? words.judged : "run afterwards", { fill: registered ? INK : MUTED });
      const [x0, x1] = [x + pad + size * (high ? 4.7 : 0.4), x + wide - size * (high ? 3.9 : 2.6)];
      const scale = linear([0, 200], [x0, x1]);
      at += size * (high ? 0.7 : 1.1);
      const first = at;
      for (const model of MODELS) {
        // A slide's names are long, and take two lines beside their bars.
        if (high) sheet.lines(x + pad, at + size, wrapped(words[model], size, size * 4.6, { weight: 650 }), { weight: 650 });
        ["sl", "slcw"].forEach((mode, k) => {
          const path = group.paths.find((each) => each.model === model && each.mode === mode);
          const tall = size * (high ? 0.88 : 1.25);
          if (k === 0 && !high) sheet.text(x0 + size * 0.3, (at += size * 1.25) - size * 0.4, words[model], { weight: 650, halo: registered ? FRAME : PANEL });
          sheet.rect(x0, at, scale(path.iterations) - x0, tall, path.stalled ? stalled : look[mode]);
          const end = scale(path.iterations);
          if (path.stalled) {
            const told = { weight: high ? 500 : 650 };
            cross(sheet, end + size * 0.55, at + tall / 2);
            sheet.text(end + size * 1.2, at + size * (high ? 0.85 : 1), `${path.iterations}, stalled at ${number(path.stalled_at_C_m2, 2)} C/m²,`, told);
            sheet.text(end + size * 1.2, at + size * (high ? 2.1 : 2.3), `solved to ${number(path.reached_C_m2, 2)} C/m²`, told);
          } else sheet.text(end + 5, at + size * (high ? 0.8 : 1), number(path.iterations));
          at += tall + size * (high ? 0.1 : 0.2);
        });
        at += size * (high ? 1 : 1.5);
        // The words at a stalled bar take a second line, in every case, so that the rows line up.
        if (high && data.groups.some(({ paths }) => paths.some((each) => each.model === model && each.stalled))) at += size * 0.8;
      }
      sheet.line(x0, first - 3, x0, at, { stroke: INK });
      y = axisBelow(sheet, scale, [0, 50, 100, 150, 200], { x0, x1, y: at, title: words.axis }) + size * 0.4;
      back.setAttribute("height", y - top);
    });
    y = notes(sheet, y, [`A path is the raising of the wall charge and then of the ${words.volts} to +50 mV. The totals hide that some steps were harder than others.`]);
    if (!high) return sheet.finish(y);
    const lines = wrapped(words.status, size, width - size * 4);
    lines.forEach((line, i) => sheet.text(width, high - 4 - (lines.length - 1 - i) * size * 1.3, line, { anchor: "end", fill: MUTED }));
    return sheet.finish(high);
  },
};
