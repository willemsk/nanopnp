// D4-07, the four questions of D4-03 with their answers. No colour, mark or size ranks a class.

import { EDGE, LINE, Sheet, wrapped } from "./shared/draw.js";
import { status } from "./shared/pore.js";
import { cards } from "./D4-03.js";

/** A line's height in the type's size, which leaves room for a tag's outline. */
const TALL = 1.55;

/** Return each card's answers; a pair is an answer with its tag. */
const answers = ({ cost, calibration, wall }) => ({
  plumbing: [["Colab: usable unattended, with code run at each poll"]],
  cost: [...Object.entries(cost).map(([salt, word]) => [`${word} at ${salt} mol/kg`]), ["viscosity: no class"]],
  calibration: [[`scaled-charge ions: ${calibration.M}`, "narrow"], [`whole-charge ions: ${calibration.O}`]],
  wall: [[wall, "narrow"]],
});

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { size } = sheet;
    const high = view.height;
    const told = answers(data);
    const weight = 600;
    cards(sheet, ({ name }, x, first, wide) => {
      let y = first;
      told[name].forEach(([words, tag], i) => {
        const left = x + size * 0.4;
        if (i) sheet.line(left, y - size * 1.35, x + wide - size * 0.4, y - size * 1.35, { stroke: LINE });
        const lines = wrapped(words, size, wide - size * 0.8, { weight });
        // The tag stands at the right of its class, in the class's own type.
        if (tag) {
          const at = left + sheet.measure(lines.at(-1), { weight }) + size * 0.9;
          const base = y + (lines.length - 1) * size * TALL;
          sheet.rect(at, base - size * 1.05, sheet.measure(tag, { weight }) + size, size * 1.45, { fill: "none", stroke: EDGE, "stroke-width": 1.2, rx: 4 });
          sheet.text(at + size * 0.5, base, tag, { weight });
        }
        lines.forEach((line, k) => sheet.text(left, y + k * size * TALL, line, { weight }));
        y += lines.length * size * TALL + size * 0.6;
      });
    });
    status(sheet, high, "registered");
    return sheet.finish(high);
  },
};
