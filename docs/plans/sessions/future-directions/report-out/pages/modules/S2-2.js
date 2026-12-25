// S2-2, V3's conductance over its bulk value against the 2D reference's.

import { Sheet, heading, legend, number, wrapped } from "./shared/draw.js";
import { beside, crowded, ringedSalts, scatter, stated } from "./shared/scatter.js";

/** The labels of the report's figure; a slide gives its own in their place. */
const LABELS = {
  x: "conductance over its bulk value, by the 2D reference",
  y: "conductance over its bulk value, by V3",
  ringed: "ringed: {charge} C/m², the strongest wall charge",
};
const STATUS = "registered: the error that the brief orders to be reported";
const WORDS = "The marks judge ranks and not values.";

export default {
  draw(data, _state, view) {
    const sheet = new Sheet(view);
    const { width, size } = sheet;
    const labels = { ...LABELS, ...view.labels };
    // A slide has every status at the drawing's lower right.
    const y = view.bare ? 0 : heading(sheet, "S2-2", STATUS);
    const levels = [...new Set(data.designs.map((each) => each.concentration_M))].sort((a, b) => a - b);
    const points = data.designs.map((each) => ({
      x: each.reference,
      y: each.V3,
      salt: levels.indexOf(each.concentration_M),
      strongest: each.wall_charge_C_m2 === data.strongest_C_m2,
      tip: `${each.concentration_M} M, ${each.radius_nm} nm, ${each.thickness_nm} nm thick, ${number(each.wall_charge_C_m2)} C/m²`,
    }));
    const roomy = width >= 760;
    // A slide fixes the height, and the plot takes what the legend leaves of the width.
    const wide = view.height ? width - size * 17 : roomy ? size * 44 : width;
    const top = y + size * 2;
    const end = scatter(sheet, points, { x: 0, y: top, wide, tall: view.height ? view.height - top - size * 3.2 : Math.min(size * 38, wide * 0.9), observable: "G/V0", model: "V3", ringed: (each) => each.strongest, axes: labels, hollow: true, fine: crowded });
    const entries = ringedSalts(levels, labels.ringed.replace("{charge}", number(data.strongest_C_m2)));
    if (!roomy) {
      const below = legend(sheet, entries, 0, end + size * 1.2, width);
      return sheet.finish(sheet.lines(0, below + size * 0.8, wrapped(WORDS, size, width)));
    }
    const x = wide + size * 2;
    const at = beside(sheet, entries, x, top + size);
    sheet.lines(x, at + size * 3, wrapped(WORDS, size, width - x));
    if (view.bare) stated(sheet, STATUS, x, end);
    return sheet.finish(end);
  },
};
