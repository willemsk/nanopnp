// D5b-01, two ions that a field drives, each alone: the friction between them is left out.

import { EDGE, MUTED, Sheet } from "./shared/draw.js";
import { leader, status } from "./shared/pore.js";
import { driven } from "./shared/pairs.js";

export default {
  schematic: true,
  draw(_data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const { axis } = driven(sheet, view.height);
    const middle = width / 2;
    sheet.line(middle - 42, axis, middle + 42, axis, { stroke: EDGE, "stroke-width": 2.4, "stroke-dasharray": "5 6" });
    sheet.text(middle, axis - size * 0.5, "?", { anchor: "middle", weight: 700, size: size * 1.7, fill: MUTED });
    sheet.text(middle, axis - 102, "friction between the ions: left out", { anchor: "middle", weight: 600 });
    leader(sheet, middle, axis - 96, middle, axis - 36);
    status(sheet, view.height);
    return sheet.finish(view.height);
  },
};
