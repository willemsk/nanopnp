// D2b-10, the classes of Spike 2b in plain words. No colour, mark or size ranks one.

import { EDGE, INK, PANEL, Sheet } from "./shared/draw.js";
import { status } from "./shared/pore.js";

const TESTS = { M1: ["ranking test", "ranking"], M4: ["filter test", "filtering"] };
const MODELS = { W1: "W1", W2: "W2", V3: "Spike 2's model" };

const said = ({ class: word, mark }) => (word === "pass" ? "passes" : mark ? `fails the ${TESTS[mark][0]}` : "fails");

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const high = view.height;
    const large = size * 1.3;
    const columns = [250, 260, 350];
    const wide = columns.reduce((sum, each) => sum + each, 0);
    const x = (width - wide) / 2;
    const place = (i) => x + columns.slice(0, i).reduce((sum, each) => sum + each, 0) + size * 1.2;
    const row = large * 1.95;

    sheet.text(width / 2, large, "at the reference error the brief assumed", { anchor: "middle", size: large });
    const top = large * 1.75;
    const tall = row * (data.rows.length + 1);
    sheet.rect(x, top, wide, tall, { fill: PANEL, stroke: INK, "stroke-width": 1.6, rx: 6 });
    const put = (i, r, words) => sheet.text(place(i), top + (r + 0.5) * row + large * 0.35, words, { size: large });
    ["all pores", `radius of ${data.second_range_nm} nm and above`].forEach((words, i) => put(i + 1, 0, words));
    data.rows.forEach(({ model, classes }, r) => {
      sheet.line(x, top + (r + 1) * row, x + wide, top + (r + 1) * row, r ? {} : { stroke: EDGE });
      put(0, r + 1, MODELS[model]);
      classes.forEach((each, i) => put(i + 1, r + 1, said(each)));
    });
    const parts = data.measured.map(({ model, mark }) => `${model} fails ${TESTS[mark][1]}`);
    sheet.text(width / 2, top + tall + large * 1.7, `exploratory, as measured, both ranges: ${parts.join(", ")}`, { anchor: "middle", size: large });
    status(sheet, high, "registered");
    return sheet.finish(high);
  },
};
