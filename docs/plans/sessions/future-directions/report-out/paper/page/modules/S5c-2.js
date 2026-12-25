// S5c-2, the pH along the axis of the 6 nm pore at both biases, for three models of the buffer.

import { EDGE, FRAME, MUTED, PANEL, Sheet, grounds, heading, legend, linear, number } from "./shared/draw.js";
import { STYLE, columns, frame, notes, whisker } from "./shared/plot.js";

// The colours and dashes are A5c-1's.
const MODELS = [
  ["Bf", "two-equation model, local equilibrium", STYLE.judged],
  ["s=1", "explicit reactions at the published rate", STYLE.v1],
  ["s=0", "no reaction", STYLE.third],
];

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    let y = heading(sheet, "S5c-2", "registered: reported beside mark Q6, and the brief's third expectation");
    const line = ({ colour, dash }) => (s, x, at, wide) => s.line(x, at, x + wide, at, { stroke: colour, "stroke-width": 2.4, "stroke-dasharray": dash });
    const entries = MODELS.map(([, name, style]) => ({ name, swatch: size * 2.6, draw: line(style) }));
    const gaps = MODELS.slice(1);
    entries.push({ name: "largest difference from the two-equation model", swatch: size * 1.6, draw: (s, x, at) => gaps.forEach(([, , { colour }], k) => whisker(s, [at - size * 0.6, at + size * 0.6], x + size * (0.4 + 0.8 * k), { across: false, colour })) });
    y = legend(sheet, entries, 0, y + size * 0.9, width);

    const { across, wide, left } = columns(width, 2, size * 2.2);
    const { total_mM, pH, pore_nm } = data.case;
    const start = y;
    const tall = size * 20;
    data.panels.forEach((panel, i) => {
      const x0 = left(i) + size * 3;
      const x1 = left(i) + wide - size * 0.6;
      let top = across === 1 && i ? y + size * 1.4 : start + size * 0.6;
      sheet.text(left(i), top + size, `${panel.bias_mV > 0 ? "+" : ""}${number(panel.bias_mV)} mV`, { weight: 650 });
      top += size * 3.6;
      const at = linear([-6, 6], [x0, x1]);
      const up = linear([3.55, 4.15], [top + tall, top]);
      const [a, b] = data.membrane_nm;
      sheet.rect(at(a), top, at(b) - at(a), tall, { fill: FRAME });
      y = frame(sheet, { x0, x1, y0: top, y1: top + tall, across: at, up, xticks: [-6, -3, 0, 3, 6], yticks: [3.6, 3.7, 3.8, 3.9, 4, 4.1], ylabel: (t) => number(t, 1), title: "pH on the axis", xtitle: "position along the axis, nm", grid: false });
      for (const face of [a, b]) sheet.line(at(face), top, at(face), top + tall, { stroke: EDGE, "stroke-dasharray": "3 3" });
      sheet.text(at(0), top + size * 1.3, "inside the membrane", { anchor: "middle", fill: MUTED, halo: FRAME });
      for (const [key, , { colour, dash }] of MODELS) {
        sheet.curve(panel[key].map((value, k) => [at(data.z_nm[k]), up(value)]), { stroke: colour, "stroke-dasharray": dash, "stroke-width": 2.4, "data-model": key });
      }
      // Both gaps are widest within 0.03 nm of one another, so a bracket stands on either side of
      // them, and its caps reach the two points that it measures.
      const cap = 6;
      const right = panel.widest["s=0"].z_nm < 0;
      const ground = grounds(sheet, view.title, at(right ? b : a), right ? [FRAME, PANEL] : [PANEL, FRAME]);
      gaps.forEach(([key, name, { colour, dash }], k) => {
        const { index, z_nm: z, gap } = panel.widest[key];
        whisker(sheet, [up(panel.Bf[index]), up(panel[key][index])], at(z) + (k ? cap : -cap), { across: false, cap, colour });
        // Their values stand where the curves leave the panel free, each with its curve's stroke.
        const line = top + size * (3.4 + 1.5 * k);
        const words = `${name.startsWith("explicit") ? "reactions" : "no reaction"}: ${number(gap, 3)}`;
        const x = right ? at(-0.9) : at(0.9) - sheet.measure(words, { weight: 650 }) - size * 2.7;
        sheet.line(x, line - size * 0.35, x + size * 2.2, line - size * 0.35, { stroke: colour, "stroke-width": 2.4, "stroke-dasharray": dash });
        sheet.text(x + size * 2.7, line, words, { weight: 650, halo: ground });
      });
    });
    y = notes(sheet, y, [`${total_mM} mM of an acetate-like buffer at pH ${pH}, in the base pore of ${pore_nm} nm.`]);
    return sheet.finish(y);
  },
};
