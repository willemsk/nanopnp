// The colour scales of the new routes (WP8.02's D2): each of SCALES as 256 RGBA entries, the value's
// place between `min` and `max` read as an index. The stops are Plotly 4.3.1's own
// (`plotly.js-dist-min`'s `Viridis`, `Cividis` and `RdBu`), interpolated linearly in RGB as Plotly's
// colour scale is, so that a map reads the same on every route.

import { SCALES, type Scale } from "./shared/plots";

type Stop = [number, number, number, number];

const STOPS: Record<Scale, Stop[]> = {
  Viridis: [
    [0, 0x44, 0x01, 0x54], [0.06274509803921569, 0x48, 0x18, 0x6a], [0.12549019607843137, 0x47, 0x2d, 0x7b],
    [0.18823529411764706, 0x42, 0x40, 0x86], [0.25098039215686274, 0x3b, 0x52, 0x8b], [0.3137254901960784, 0x33, 0x63, 0x8d],
    [0.3764705882352941, 0x2c, 0x72, 0x8e], [0.4392156862745098, 0x26, 0x82, 0x8e], [0.5019607843137255, 0x21, 0x91, 0x8c],
    [0.5647058823529412, 0x1f, 0xa0, 0x88], [0.6274509803921569, 0x28, 0xae, 0x80], [0.6901960784313725, 0x3f, 0xbc, 0x73],
    [0.7529411764705882, 0x5e, 0xc9, 0x62], [0.8156862745098039, 0x84, 0xd4, 0x4b], [0.8784313725490196, 0xad, 0xdc, 0x30],
    [0.9411764705882353, 0xd8, 0xe2, 0x19], [1, 0xfd, 0xe7, 0x25],
  ],
  Cividis: [
    [0, 0, 32, 76], [0.058824, 0, 42, 102], [0.117647, 0, 52, 110], [0.176471, 39, 63, 108], [0.235294, 60, 74, 107],
    [0.294118, 76, 85, 107], [0.352941, 91, 95, 109], [0.411765, 104, 106, 112], [0.470588, 117, 117, 117],
    [0.529412, 131, 129, 120], [0.588235, 146, 140, 120], [0.647059, 161, 152, 118], [0.705882, 176, 165, 114],
    [0.764706, 192, 177, 109], [0.823529, 209, 191, 102], [0.882353, 225, 204, 92], [0.941176, 243, 219, 79], [1, 255, 233, 69],
  ],
  RdBu: [[0, 5, 10, 172], [0.35, 106, 137, 247], [0.5, 190, 190, 190], [0.6, 220, 170, 132], [0.7, 230, 145, 90], [1, 178, 10, 28]],
};

function build(stops: Stop[]): Uint8ClampedArray {
  const out = new Uint8ClampedArray(256 * 4);
  let k = 0;
  for (let i = 0; i < 256; i++) {
    const s = i / 255;
    while (k < stops.length - 2 && s > stops[k + 1][0]) k++;
    const [s0, r0, g0, b0] = stops[k], [s1, r1, g1, b1] = stops[k + 1];
    const w = s1 > s0 ? Math.min(1, Math.max(0, (s - s0) / (s1 - s0))) : 0;
    out.set([r0 + w * (r1 - r0), g0 + w * (g1 - g0), b0 + w * (b1 - b0), 255], 4 * i);
  }
  return out;
}

const TABLES = new Map<Scale, Uint8ClampedArray>(SCALES.map((s) => [s, build(STOPS[s])]));

/** The scale's 256 RGBA entries, entry 0 at the value `min` and entry 255 at `max`. */
export function table(scale: Scale): Uint8ClampedArray {
  return TABLES.get(scale)!;
}

/** The table's entry of a value: its index, clamped to the table. */
export function entry(value: number, min: number, max: number): number {
  const i = max > min ? Math.round(((value - min) / (max - min)) * 255) : 0;
  return i < 0 ? 0 : i > 255 ? 255 : i;
}
