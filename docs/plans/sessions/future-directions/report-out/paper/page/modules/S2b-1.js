// S2b-1, the rank agreement in each cell, for the two terms and the control.

import { MUTED, Sheet, hatch, heading } from "./shared/draw.js";
import { fitting, grid, key } from "./shared/ranks.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  W1: "Single series",
  W2: "Corrected, ion-specific",
  V3: "Original mouth term",
  salt: "NaCl, M",
  status: "registered; the hatched cells are not scored and enter no registered class",
};

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const hatched = hatch(sheet, view.title);
    const words = { ...LABELS, ...view.labels };
    // A slide has every status at the drawing's lower right.
    let y = view.bare ? 0 : heading(sheet, "S2b-1", words.status);
    y = key(sheet, { x: 0, y: y + size, width, hatched, floor: data.floor, ...words.key });

    const left = size * 4.4;
    const gap = size * 1.3;
    // Three grids stand side by side where a cell is wide enough for its number.
    const across = (width - left - 2 * gap) / 18 >= size * 3.35 ? 3 : 1;
    const cell = Math.min(size * 5, (width - left - (across - 1) * gap) / (6 * across));
    // On a slide the long name of the rows takes a line of its own, above the names of the models.
    const own = view.height ? size * 1.4 : 0;
    const tall = view.height ? Math.min(size * 4.4, (view.height - y - own - size * 6.9) / 4) : size * 2.7;
    const type = fitting(sheet, data.models.flatMap((model) => data.cells.map((each) => each[model])), cell);
    if (own) sheet.text(0, y + size * 1.7, words.salt);
    y += own;
    let bottom = y;
    data.models.forEach((model, i) => {
      const x = left + (i % across) * (6 * cell + gap);
      const top = across === 1 && i ? bottom + size * 1.6 : y + size;
      sheet.text(x, top + size, words[model], { weight: 650 });
      const end = grid(sheet, data.cells, (each) => each[model], {
        x,
        y: top + size * 1.6,
        cell,
        tall,
        floor: data.floor,
        hatched,
        type,
        rows: across === 1 || i === 0,
      });
      if (!own && i % across === 0) sheet.text(0, top + size, words.salt);
      sheet.text(x + 3 * cell, end + size * 1.5, "pore radius, nm", { anchor: "middle" });
      bottom = end + size * 1.5;
    });
    if (view.bare) sheet.text(width, view.height - 4, words.status, { anchor: "end", fill: MUTED });
    return sheet.finish(view.bare ? view.height : bottom + size * 0.6);
  },
};
