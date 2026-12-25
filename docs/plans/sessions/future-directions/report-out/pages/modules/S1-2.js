// S1-2, the current through freshly meshed pores, with mark M1's fit and the adjoint's tangent.

import { EDGE, INK, MUTED, PANEL, Sheet, heading, legend, linear, number } from "./shared/draw.js";
import { STYLE, columns, frame, notes, point } from "./shared/plot.js";

const PANELS = {
  s1: { x: "change of the radius, nm", per: "slope by the radius:", most: 26, ticks: [-20, -10, 0, 10, 20] },
  s5: { x: "move of each face outwards, nm", per: "slope by each face's move:", most: 5, ticks: [-4, -2, 0, 2, 4] },
};

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  s1: "Along the radius",
  s5: "Along the membrane's thickness",
  up: "current less the base's, pA",
  fit: "the quadratic fit of M1",
  tangent: "the adjoint's tangent at the base",
  slope: "tangent",
  limit: "bound",
  status: "registered, mark M1",
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const words = { ...LABELS, ...view.labels };
    const high = view.height;
    let y = high ? 0 : heading(sheet, "S1-2", words.status);
    const [fit, tangent] = [STYLE.third, STYLE.v1];
    const line = ({ colour, dash }, wide = 2.2) => ({ stroke: colour, "stroke-width": wide, "stroke-dasharray": dash });
    y = legend(sheet, [
      { name: "a freshly meshed pore", swatch: size, draw: (s, x, at) => point(s, STYLE.judged, x + size / 2, at) },
      { name: words.fit, swatch: size * 2.6, draw: (s, x, at, wide) => s.line(x, at, x + wide, at, line(fit, 3)) },
      { name: words.tangent, swatch: size * 2.6, draw: (s, x, at, wide) => s.line(x, at, x + wide, at, line(tangent)) },
    ], 0, y + size * (high ? 1.05 : 0.9), width);

    const { across, wide, left } = columns(width, 2, size * 2.2);
    const start = y;
    // A slide has the values beside each plot, whose height is not enough to hold them.
    const tall = high ? high - y - size * 10.6 : size * 20;
    const aside = high ? size * 13.6 : 0;
    data.panels.forEach((panel, i) => {
      const { x: along, per, most, ticks } = PANELS[panel.parameter];
      const x0 = left(i) + size * 2.8;
      const x1 = left(i) + wide - size * 0.6 - aside;
      let top = across === 1 && i ? y + size * 1.6 : start + size * 0.6;
      sheet.text(left(i), top + size, words[panel.parameter], { weight: 650 });
      top += size * 3.6;
      const at = linear([-0.225, 0.225], [x0, x1]);
      const up = linear([-most, most], [top + tall, top]);
      y = frame(sheet, { x0, x1, y0: top, y1: top + tall, across: at, up, xticks: [-0.2, -0.1, 0, 0.1, 0.2], xlabel: (t) => number(t, t ? 1 : 0), yticks: ticks, title: words.up, xtitle: along });
      sheet.line(at(0), top, at(0), top + tall, { stroke: INK, "stroke-width": 0.8 });
      sheet.line(x0, up(0), x1, up(0), { stroke: INK, "stroke-width": 0.8 });
      sheet.curve(panel.fit.offset_nm.map((o, k) => [at(o), up(panel.fit.current_pA[k])]), line(fit, 3));
      sheet.line(at(-0.2), up(panel.tangent_pA[0]), at(0.2), up(panel.tangent_pA[1]), line(tangent));
      for (const each of panel.points) point(sheet, STYLE.judged, at(each.offset_nm), up(each.current_pA));
      const rises = panel.gradient_pA_nm > 0;
      const rows = [
        [words.slope, `${number(panel.gradient_pA_nm, 2)} pA/nm`],
        ["fit", `${number(panel.slope_pA_nm, 2)} pA/nm`],
        ["apart", `${panel.apart_percent.toPrecision(2)} %`],
      ];
      if (panel.parameter === data.check.parameter) rows.push(["apart, cubic fit", `${data.check.cubic_percent} %`]);
      // The values stand in the corner that the curve leaves free.
      const mid = aside ? x1 + size * 1.2 : rises ? x0 + size * 0.6 : at(0) + size * 0.6;
      const end = aside ? left(i) + wide : rises ? at(0) - size * 0.6 : x1 - 2;
      sheet.text(mid, top + size * 1.4, per, { halo: PANEL });
      sheet.line(mid, top + size * 4.95, end, top + size * 4.95, { stroke: EDGE });
      rows.forEach(([name, value], k) => {
        // The two slopes stand under their heading, and the rows in per cent apart from them.
        const line = top + size * (2.85 + 1.45 * k + (k > 1 ? 0.8 : 0));
        sheet.text(mid, line, name, { halo: PANEL });
        sheet.text(end, line, value, { anchor: "end", weight: 650, halo: PANEL });
      });
    });
    const said = `The gap by a cubic fit is the independent check's, which finds that the mark resolves the thickness to about ${data.check.about_percent} %, inside its ${words.limit} of ${data.bound_percent} %. The two vertical scales differ.`;
    const end = notes(sheet, y, [said]);
    if (!high) return sheet.finish(end);
    sheet.text(width, high - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(high);
  },
};
