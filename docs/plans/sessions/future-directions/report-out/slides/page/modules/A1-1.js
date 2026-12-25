// A1-1, where along the wall a displacement changes the current, beside the pore. Each frame is one solve.

import { FRAME, INK, MUTED, SERIES, axisBelow, linear, number } from "./shared/draw.js";
import { LIQUID, done, inside, pore, sheet, tag } from "./shared/kit.js";

const NEAR = 0.5; // nm from a rim
const SHADE = "#f7ecc8";
const SCALE = { 0.1: { most: 110, ticks: [-100, -50, 0, 50, 100] }, 1: { most: 440, ticks: [-400, -200, 0, 200, 400] } };
const KEY = "per_nm_of_normal_displacement_per_nm";
const signed = (value) => `${value > 0 ? "+" : ""}${number(value)}`;

export default {
  table: "A1-1",
  swept: "bias and salt",
  frames: (data) => data.frames.length,
  openingFrame: (data) => data.frames.findIndex((each) => each.bias_mV === 100 && each.concentration_M === 0.1),
  frameName: (data, i) => `${signed(data.frames[i].bias_mV)} mV, ${data.frames[i].concentration_M} M`,

  draw(data, { frame: at }, view) {
    const s = sheet(view);
    const frame = data.frames[at];
    const { most, ticks } = SCALE[frame.concentration_M];
    const [low, high] = data.membrane_nm;
    const [top, foot] = [36, view.height - 66];
    const v = linear([high + 0.6, low - 0.6], [top, foot]);
    const unit = v(0) - v(1);
    const wide = 2 * (data.radius_nm + 1.1) * unit;

    // The pore, and the stretches of its wall that lie close to a rim.
    pore(s, [0, top, wide, foot - top], { half: data.radius_nm * unit, top: v(high), bottom: v(low), charged: false, liquid: LIQUID });
    const [a, b] = [wide + 78, view.width - 14];
    s.rect(a, top, b - a, foot - top, { fill: FRAME });
    const face = wide / 2 + data.radius_nm * unit;
    for (const z of [high, low + NEAR]) {
      s.rect(face - 9, v(z), 18, NEAR * unit, { fill: SHADE, stroke: INK, "stroke-width": 1.4 });
      s.rect(a, v(z), b - a, NEAR * unit, { fill: SHADE });
      s.line(face + 9, v(z) + (NEAR * unit) / 2, a, v(z) + (NEAR * unit) / 2, { stroke: "#b99a2e", "stroke-dasharray": "3 4", "stroke-width": 1.6 });
    }
    tag(s, face - 16, v(high) + 22, "rim", { anchor: "end", weight: 650, opacity: 0 });
    tag(s, face - 16, v(low) - 10, "rim", { anchor: "end", weight: 650, opacity: 0 });
    s.line(face, v(high - NEAR) - 0, face, v(low + NEAR), { stroke: SERIES[0], "stroke-width": 4 });

    const u = linear([-most, most], [a, b]);
    const curve = data.z_nm.map((z, k) => [u(frame[KEY][k] * 1e12), v(z)]);
    inside(s, [a, top, b - a, foot - top], () => {
      s.curve([[u(0), curve[0][1]], ...curve, [u(0), curve.at(-1)[1]]], { fill: "#a9d5e0", "fill-opacity": 0.75, stroke: "none" });
      s.curve(curve, { stroke: SERIES[0], "stroke-width": 3.6 });
    });
    s.line(u(0), top, u(0), foot, { stroke: INK, "stroke-width": 1.8 });
    for (const z of [-3, -2, -1, 0, 1, 2, 3]) s.text(a - 9, v(z) + 6, number(z), { anchor: "end", fill: MUTED });
    s.text(a - 42, (top + foot) / 2, "position along the wall, nm", { anchor: "middle", rotate: -90 });
    axisBelow(s, u, ticks, { x0: a, x1: b, y: foot, label: signed });
    s.text(view.width, foot + 56, "change of the current, pA per nm of displacement and nm of wall", { anchor: "end" });
    const side = frame.bias_mV < 0 ? 1 : -1;
    const words = side > 0 ? { x: b - 10, anchor: "end" } : { x: a + 10, anchor: "start" };
    s.lines(words.x, v(high - NEAR) + 26, ["within 0.5 nm", "of a rim"], { anchor: words.anchor });
    if (frame.concentration_M === 1) s.text(words.x, v(0), "another scale", { anchor: words.anchor, weight: 700, size: 22 });
    s.text((a + b) / 2, 22, `${signed(frame.bias_mV)} mV, ${frame.concentration_M} M`, { anchor: "middle", weight: 650, size: 20 });
    if (frame[KEY].some((value) => Math.abs(value * 1e12) > most)) {
      // The curve leaves the scale at both rims, on the side where the current responds.
      const [x, anchor] = side > 0 ? [a + 10, "start"] : [b - 8, "end"];
      s.lines(x, v(high - NEAR) + 26, ["curve cut at", "the edge of", "the scale"], { anchor, fill: MUTED });
    }
    return done(s);
  },
};
