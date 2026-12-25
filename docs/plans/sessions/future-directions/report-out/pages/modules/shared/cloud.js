// The pictures of A2-1, the ion cloud at the mouth: what its upright drawing and the deck's turned one
// share, and the turned one, in which the pore's axis runs from left to right.

import { DASHES, EDGE, INK, LINE, MUTED, SERIES, axisBelow, axisLeft, element, legend, linear, logarithmic, number, stroke, wrapped } from "./draw.js";
import { ILLUSTRATION } from "./animation.js";
import { leader, status } from "./pore.js";

export const PICTURES = ["solved", "V3", "W2"];

/** The map's bands from near bulk upwards, one hue from light to dark. */
export const BANDS = ["#fbfaff", "#ece7ff", "#d8cefb", "#beaff4", "#a28fea", "#8670dd", "#6a51cb", "#4d37ab", "#2f1f7a"];
export const SOLID = "#d3d6de";
export const RANGE = [0.8, 500];

export const charge = (frame) => `${number(frame.wall_charge_C_m2)} C/m²`;

/** What every frame says of itself, as the entry orders. */
export const standing = (frame) =>
  `The spike's point, ${frame.scored ? "a scored design" : "a stepping stone, not scored"}; converged, ${frame.solver.iterations} iterations`;

/** The bands' entries for a legend. */
export const bands = (data, size) =>
  BANDS.map((fill, i) => ({
    name: i === 0 ? `${number(data.levels[0])} to ${number(data.levels[1])}` : `to ${number(data.levels[i + 1])}`,
    swatch: size * 1.2,
    draw: (on, x, y, wide) => on.rect(x, y - wide / 2, wide, wide, { fill, stroke: EDGE, "stroke-width": 0.6 }),
  }));

/**
 * Draw one picture of the window in a box, through ``matrix``, which takes the table's radius and
 * height to px for each side of the axis.
 */
export function picture(sheet, id, bandsOf, { x, y, wide, tall }, matrix, key) {
  const clip = element("clipPath", { id });
  clip.append(element("rect", { x, y, width: wide, height: tall }));
  sheet.add("defs", {}).append(clip);
  sheet.group({ "clip-path": `url(#${id})`, "data-picture": key }, () => {
    sheet.rect(x, y, wide, tall, { fill: SOLID });
    for (const side of [1, -1]) {
      sheet.group({ transform: `matrix(${matrix(side)})`, "fill-rule": "evenodd" }, () => {
        bandsOf.forEach((paths, band) => {
          if (paths.length) sheet.add("path", { d: paths.join(""), fill: BANDS[band], stroke: BANDS[band], "stroke-width": 0.04 });
        });
      });
    }
  });
  sheet.rect(x, y, wide, tall, { fill: "none", stroke: LINE });
}

/** Draw each picture's curve along the axis from ``ends[0]`` to ``ends[1]``, over the membrane's ground. */
export function curves(sheet, data, frame, shown, { x0, x1, y0, y1, title, words, ends = [-12, 12], above = false }) {
  const { size } = sheet;
  const along = linear(ends, [x0, x1]);
  const up = logarithmic(RANGE, [y1, y0]);
  const [low, high] = data.membrane_nm;
  sheet.rect(along(low), y0, along(high) - along(low), y1 - y0, { fill: "#f6f7f9" });
  axisLeft(sheet, up, [1, 10, 100], { x0, x1, y0, y1 });
  for (const face of data.membrane_nm) sheet.line(along(face), y0, along(face), y1, { stroke: EDGE, "stroke-dasharray": "3 3" });
  for (const key of shown) {
    const i = PICTURES.indexOf(key);
    const at = key === "solved" ? data.axis_z_nm : data.picture_z_nm;
    const inside = frame.axis[key].map((value, k) => [at[k], value]).filter(([z]) => z >= ends[0] && z <= ends[1]);
    sheet.curve(
      inside.map(([z, value]) => [along(z), up(value)]),
      { stroke: SERIES[i], "stroke-dasharray": DASHES[i], "stroke-width": 2.2, "data-model": key },
    );
  }
  sheet.text(along(0), y0 + size * (above ? -0.4 : 1.3), words, { anchor: "middle", fill: MUTED });
  const ticks = [-12, -9, -6, -3, 0, 3, 6, 9, 12].filter((z) => z >= ends[0] && z <= ends[1]);
  return axisBelow(sheet, along, ticks, { x0, x1, y: y1, title });
}

/** A legend's entries for the curves. */
export const lines = (shown, names, swatch) =>
  shown.map((key) => ({ name: names[key], swatch, draw: stroke(SERIES[PICTURES.indexOf(key)], DASHES[PICTURES.indexOf(key)]) }));

/** Draw a frame with the axis from left to right: the maps at the left, the curves at the right. */
export function turned(sheet, data, frame, shown, labels, height) {
  const { width, size } = sheet;
  const large = { size: size * 1.2, weight: 650 };
  const told = (each) => `Wall charge ${charge(each)}`;
  sheet.text(0, size * 1.2, told(frame), large);
  sheet.text(sheet.measure(told(frame), large) + size * 1.4, size * 1.2, standing(frame), { fill: MUTED });

  // The maps keep the window's length along the axis and take what the height leaves across it.
  const title = size * 2.9;
  sheet.text(0, title, labels.map);
  const wide = shown.length > 2 ? size * 12.6 : size * 16;
  const step = wide + size * 0.9;
  const head = title + size * 1.6;
  const heads = shown.map((key) => wrapped(labels[key], size, wide, { weight: 650 }));
  const top = head + (Math.max(...heads.map((each) => each.length)) - 1) * size * 1.35 + size * 0.6;
  const tall = height - 1 - top;
  const scale = wide / data.window_nm[1];
  shown.forEach((key, i) => {
    const x = i * step;
    sheet.lines(x, head, heads[i], { weight: 650 });
    const centre = top + tall / 2;
    const matrix = (side) => `0 ${-side * scale} ${scale} 0 ${x} ${centre}`;
    picture(sheet, `turned-${shown.length}-${i}-window`, frame.bands[key], { x, y: top, wide, tall }, matrix, key);
    const face = x + data.membrane_nm[1] * scale;
    const foot = top + tall - size * 0.6;
    sheet.text(face + size, foot, "membrane");
    leader(sheet, face - size * 0.7, foot - size * 0.36, face + size * 0.8, foot - size * 0.36);
    // A bar of 2 nm gives the pictures their scale.
    const end = x + wide - size * 0.6;
    sheet.line(end - 2 * scale, top + size * 1.7, end, top + size * 1.7, { stroke: INK, "stroke-width": 2 });
    sheet.text(end - scale, top + size * 1.3, "2 nm", { anchor: "middle" });
  });

  // The bands run down beside the last picture, the highest at the top.
  const key = shown.length * step;
  const each = Math.min(size * 1.5, tall / BANDS.length);
  bands(data, size).reverse().forEach(({ name, swatch, draw }, i) => {
    const y = top + (i + 0.5) * each;
    draw(sheet, key, y, swatch);
    sheet.text(key + swatch + 6, y + size * 0.36, name);
  });

  // The curves start on the first line where no frame's words reach them.
  const from = key + size * 7.6;
  const reach = Math.max(...data.frames.map((one) => sheet.measure(told(one), large) + size * 2.4 + sheet.measure(standing(one))));
  const first = reach < from ? size * 1.2 : title;
  sheet.text(from, first, labels.curve);
  // Close enough for all three to share a line, which the words over the plot need below them.
  legend(sheet, lines(shown, labels.names, size * 1.25), from, first + size * 1.65, width - from, 0.7);
  const [left, foot] = [from + size * 2.4, height - size * 5.6];
  curves(sheet, data, frame, shown, { x0: left, x1: width - size * 0.6, y0: first + size * 3.6, y1: foot, words: "inside the membrane", ends: [-9, 9], above: true });
  // Where the axis's title is wider than its axis, it breaks after its first part.
  const said = sheet.measure(labels.axis) > width - left ? labels.axis.split(/(?<=;) /) : [labels.axis];
  sheet.lines((left + width) / 2, foot + size * (said.length > 1 ? 2.65 : 2.9), said, { anchor: "middle" });
  status(sheet, height, ILLUSTRATION);
  return sheet.finish(height);
}
