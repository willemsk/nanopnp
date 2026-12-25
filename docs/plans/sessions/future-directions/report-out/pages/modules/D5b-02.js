// D5b-02, the same two ions with the friction between them, and with their drag on the water reset.

import { INK, PANEL, SERIES, Sheet } from "./shared/draw.js";
import { leader, status } from "./shared/pore.js";
import { R, driven } from "./shared/pairs.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const { axis, places } = driven(sheet, view.height, { drag: true });
    const middle = width / 2;

    // The link is a dashpot: a rod with its piston in an open cylinder.
    const look = { stroke: INK, "stroke-width": 3 };
    const [a, b] = [middle - 46, middle + 46];
    sheet.line(a, axis, middle + 2, axis, look);
    sheet.line(middle + 2, axis - 10, middle + 2, axis + 10, { ...look, "stroke-width": 4 });
    sheet.curve([[middle - 14, axis - 15], [middle + 20, axis - 15], [middle + 20, axis + 15], [middle - 14, axis + 15]], { ...look, "stroke-linejoin": "miter", "stroke-linecap": "butt" });
    sheet.line(middle + 20, axis, b, axis, look);
    sheet.text(middle, axis - 102, "friction between the ions", { anchor: "middle", weight: 600 });
    leader(sheet, middle, axis - 96, middle, axis - 20);
    // Two lines, so that the tag stands between the two lines that pass it.
    const tag = ["stand-in,", "from v1's fits"];
    const long = Math.max(...tag.map((each) => sheet.measure(each, { weight: 600 }))) + size;
    sheet.rect(middle - long / 2, axis + 40, long, size * 3.2, { fill: "#fff3cf", stroke: INK, "stroke-width": 1.4, rx: 4 });
    sheet.lines(middle, axis + 40 + size * 1.3, tag, { anchor: "middle", weight: 600 });
    leader(sheet, middle, axis + 40, middle, axis + 17);

    // The water round each ion.
    for (const x of places) {
      for (let i = 0; i < 18; i += 1) {
        const turn = (i * 2 * Math.PI) / 18 + 0.17;
        sheet.add("circle", { cx: x + Math.cos(turn) * (R + 15), cy: axis + Math.sin(turn) * (R + 15), r: 4.5, fill: PANEL, stroke: SERIES[2], "stroke-width": 1.8 });
      }
    }
    const foot = axis + R + size * 1.5;
    for (const [x, words] of [[places[0] - 60, "drag from the other ion"], [places[1] + 60, "drag on the water: reset"]]) sheet.text(x, foot + size * 1.8, words, { anchor: "middle", weight: 600 });
    leader(sheet, places[0] - 58, foot + size * 0.8, places[0] - 74, axis + 11);
    leader(sheet, places[1] + 30, foot + size * 0.8, places[1] + 24, axis + R + 22);
    status(sheet, view.height);
    return sheet.finish(view.height);
  },
};
