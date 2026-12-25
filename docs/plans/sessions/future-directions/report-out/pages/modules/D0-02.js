// D0-02, how a spike runs: six steps in a row, from its brief to the next plan.

import { INK, PANEL, Sheet, wrapped } from "./shared/draw.js";
import { onward, status } from "./shared/pore.js";

/** The steps with their boxes' widths, which are only drawn. The ruling alone may be missing. */
const STEPS = [
  { words: "brief: the question and the pass marks, registered before any run", wide: 218 },
  { words: "the runs", wide: 124 },
  { words: "independent check", wide: 160 },
  { words: "verdict, in the registered words", wide: 166 },
  { words: "ruling of nanopnp's author, where one was given", wide: 204, dash: "8 6" },
  { words: "the next plan", wide: 124 },
];
const TALL = 190;

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const large = size * 1.24;
    const gap = (width - 2 - STEPS.reduce((sum, { wide }) => sum + wide, 0)) / (STEPS.length - 1);
    const top = (high - TALL) / 2 + size;
    const middle = top + TALL / 2;
    let x = 1;
    const boxes = STEPS.map((step) => {
      const box = { ...step, x };
      x += step.wide + gap;
      return box;
    });
    boxes.forEach((box, i) => {
      sheet.rect(box.x, top, box.wide, TALL, { fill: PANEL, stroke: INK, "stroke-width": 2, "stroke-dasharray": box.dash, rx: 6 });
      const lines = wrapped(box.words, large, box.wide - size * 1.6, { weight: 600 });
      sheet.lines(box.x + box.wide / 2, middle + large * (0.35 - 0.675 * (lines.length - 1)), lines, { anchor: "middle", size: large, weight: 600 });
      if (i) onward(sheet, [[box.x - gap + 5, middle], [box.x - 5, middle]]);
    });
    // Past the ruling, straight from the verdict to the plan.
    const [from, to] = [boxes[3], boxes[5]].map((box) => box.x + box.wide / 2);
    onward(sheet, [[from, top - 5], [from, top - 44], [to, top - 44], [to, top - 5]]);
    status(sheet, high);
    return sheet.finish(high);
  },
};
