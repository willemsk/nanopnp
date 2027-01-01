// The plot's axes: where each stands, its ticks, its title and its bands' labels, and the plot's sizes and colours.
// The page computes the positions and the axis ticks alone (D3).

import type { PlotAxis, PlotScene } from "../../../src/scenes";

export const MARGIN = { l: 72, r: 16, t: 16, b: 44 };
/** The room above a plot whose bands carry labels, which stand there, clear of the curves, in CSS pixels. */
export const BANDED_TOP_PX = 26;
/** The gap between a label and the plot's edge, and between an axis's numbers and its name, in CSS pixels. */
export const LABEL_LIFT_PX = 2;
const NAME_GAP_PX = 6;
/** The gap between two panels, as a fraction of a panel's height. */
export const PANEL_GAP = 0.3;
export const CURVE_WIDTH = 2;
const SQRT_TICKS = 5;
export const BAND_ALPHA = 0.12;
export const CHOSEN_PX = 10;
/** How far one press of *Zoom in* or *Zoom out* zooms, as the map's. */
export const ZOOM_STEP = 1.25;
/** A saved picture's pixels per CSS pixel of the view. */
export const SAVED_SCALE = 2;
/** The colours a saved picture is drawn in: ink on white, whatever the theme (WB-26). */
export const SAVED_COLOURS = { background: "#ffffff", ink: "#16181d", grid: "#d9dce3" };

/** An axis's name in Plotly's layout, `xaxis`, `yaxis2`, …, for a panel's `x` or `y`. */
export type AxisKey = string;
/** Each axis's kept range, in its own values, by its name in the layout. */
export type Ranges = Record<AxisKey, [number, number]>;

/** Where an axis of `scale` places a value: its root on a square-root axis, the value itself otherwise. */
export const placed = (value: number | null, scale: PlotAxis["scale"]): number | null => {
  if (value === null || !Number.isFinite(value)) return null;
  return scale === "sqrt" ? Math.sign(value) * Math.sqrt(Math.abs(value)) : value;
};

/** The value an axis of `scale` stands at a position of Plotly's: the inverse of `placed`, log10 on a log axis. */
export const unplaced = (position: number, scale: PlotAxis["scale"]): number =>
  scale === "sqrt" ? Math.sign(position) * position * position : scale === "log" ? 10 ** position : position;

/** A position of Plotly's for a value of an axis of `scale`, a log axis's in log10. */
export const positioned = (value: number, scale: PlotAxis["scale"]): number =>
  scale === "log" ? Math.log10(value) : (placed(value, scale) ?? 0);

/** A tick's text in two figures, with a true minus. */
const tickText = (value: number): string => String(value === 0 ? 0 : Number(value.toPrecision(2))).replace("-", "−");

/** Five ticks evenly apart in the root between `low` and `high`, each in two figures. */
function sqrtTicks(low: number, high: number): number[] {
  const a = placed(low, "sqrt") ?? 0;
  const b = placed(high, "sqrt") ?? 0;
  const ticks: number[] = [];
  for (let k = 0; k <= SQRT_TICKS; k += 1) {
    const root = a + ((b - a) * k) / SQRT_TICKS;
    const value = Math.sign(root) * root * root;
    const rounded = value === 0 ? 0 : Number(value.toPrecision(2));
    if (!ticks.includes(rounded)) ticks.push(rounded);
  }
  return ticks;
}

/** The low and high of the finite values, or null where there are none. */
function extent(values: (number | null)[]): [number, number] | null {
  let low = Number.POSITIVE_INFINITY;
  let high = Number.NEGATIVE_INFINITY;
  for (const value of values) {
    if (value === null || !Number.isFinite(value)) continue;
    low = Math.min(low, value);
    high = Math.max(high, value);
  }
  return low <= high ? [low, high] : null;
}

/** A band label's width per character and the room kept between two labels, in CSS pixels. */
export const LABEL_CHAR_PX = 7;
const LABEL_GAP_PX = 6;
/** The length a character of an axis's title is given, in CSS pixels, under WCAG 2.2's text spacing (1.4.12) too. */
const TITLE_CHAR_PX = 9;
/** The least height a panel is given, in CSS pixels: a view lower than its panels and its notes scrolls. */
const PANEL_LEAST_PX = 180;
/** The height of a line of words over a plot's panel, in CSS pixels. */
export const BAND_NAME_PX = 16;
/**
 * A key stands under its panel, its entries in rows across the plot. Narrower than this, in CSS pixels, each entry takes
 * a line of its own, and a plot with one entry a panel has its key over the panel.
 */
export const NARROW_PX = 360;
/** The least height of a panel over its key, a line of a key, and the room over and under one, in CSS pixels. */
const OVER_KEY_LEAST_PX = 160;
const KEY_LINE_PX = 19;
const KEY_ROOM_PX = 18;
/** The length of a key's sample of a curve, with the gaps beside it, in CSS pixels. */
const KEY_SAMPLE_PX = 46;

/** The width a panel is drawn in, about, and the ends of each panel's x axis as placed, null for one with no value. */
export function across(scene: PlotScene, width: number, ranges: Ranges) {
  const room = Math.max(1, width - MARGIN.l - MARGIN.r);
  const spans = scene.panels.map((panel, index) => {
    const range = ranges[`xaxis${suffix(index)}`] ?? panel.x.range;
    if (range) return extent([...range].map((value) => placed(value, panel.x.scale)));
    return extent(
      [
        ...scene.series.filter((each) => each.panel === index).flatMap((each) => each.x),
        ...scene.bands.filter((band) => band.panel === index).flatMap((band) => band.x),
      ].map((value) => placed(value, panel.x.scale)),
    );
  });
  return { room, spans };
}

/**
 * Where each band's label stands along its axis, over the middle of the part of the band in view; null where it would
 * touch the last one drawn in its panel, from the left, or its band is out of view. `ranges` are those zoomed or typed.
 */
export function bandLabels(scene: PlotScene, width: number, ranges: Ranges): (number | null)[] {
  const { room, spans } = across(scene, width, ranges);
  const last = scene.panels.map(() => Number.NEGATIVE_INFINITY);
  const lastHalf = scene.panels.map(() => 0);
  return scene.bands.map((band) => {
    const span = spans[band.panel];
    const scale = scene.panels[band.panel].x.scale;
    const x0 = placed(band.x[0], scale);
    const x1 = placed(band.x[1], scale);
    if (span === null || x0 === null || x1 === null || x1 <= span[0] || x0 >= span[1]) return null;
    const middle = (Math.max(x0, span[0]) + Math.min(x1, span[1])) / 2;
    const perUnit = room / Math.max(span[1] - span[0], Number.MIN_VALUE);
    const centre = (middle - span[0]) * perUnit;
    const half = ((band.short || band.label || band.title).length * LABEL_CHAR_PX) / 2;
    if (centre - half < last[band.panel] + lastHalf[band.panel] + LABEL_GAP_PX) return null;
    last[band.panel] = centre;
    lastHalf[band.panel] = half;
    return middle;
  });
}

export type Colours = { background: string; ink: string; grid: string; font: string };

/** The colours of the plot from the theme's tokens. */
export function colours(): Colours {
  const style = getComputedStyle(document.documentElement);
  const token = (name: string, fallback: string) => style.getPropertyValue(name).trim() || fallback;
  return {
    background: token("--canvas-plot", "#ffffff"),
    ink: token("--canvas-plot-ink", "#16181d"),
    grid: token("--line", "#d9dce3"),
    font: token("--font-ui", "sans-serif"),
  };
}

/** An axis's title in lines that `room` CSS pixels hold: a long one on one line left a low panel's plot at both ends. */
function folded(title: string, room: number): string {
  const most = Math.max(1, Math.floor(room / TITLE_CHAR_PX));
  const lines: string[] = [];
  for (const word of title.split(" ")) {
    const last = lines[lines.length - 1];
    if (last !== undefined && last.length + 1 + word.length <= most) lines[lines.length - 1] = `${last} ${word}`;
    else lines.push(word);
  }
  return lines.join("<br>");
}

/**
 * One axis's layout: a square-root axis plots the root, ticked at the roots in the axis's own values. `kept` is the
 * range the user zoomed or typed, in the axis's own values, which stands over the scene's; `room` is the length that
 * the title has.
 */
export function axisLayout(
  own: PlotAxis,
  values: (number | null)[],
  ink: string,
  grid: string,
  kept: [number, number] | undefined,
  room: number,
): Record<string, unknown> {
  const axis: PlotAxis = kept === undefined ? own : { ...own, range: kept };
  const base: Record<string, unknown> = {
    title: { text: folded(axis.label, room), standoff: NAME_GAP_PX },
    color: ink,
    gridcolor: grid,
    linecolor: ink,
    zeroline: false,
    fixedrange: false,
    automargin: true,
    // A power of ten for a very small or large number, and else every digit: Plotly's own way writes 10⁻¹⁵ as an f after
    // the number and a thousand as a k, which read as a unit's prefix.
    exponentformat: "power",
    minexponent: 5,
    ...(axis.range ? { autorange: false } : {}),
  };
  if (axis.scale === "log") {
    return {
      ...base,
      type: "log",
      ...(axis.range ? { range: axis.range.map((value) => Math.log10(value)) } : {}),
      ...(axis.ticks.length ? { tickvals: axis.ticks } : {}),
    };
  }
  if (axis.scale === "sqrt") {
    const span = own.range ?? extent(values) ?? [0, 1];
    const given = axis.ticks.length > 0;
    const ticks = given ? axis.ticks : sqrtTicks(span[0], span[1]);
    return {
      ...base,
      type: "linear",
      ...(axis.range ? { range: axis.range.map((value) => placed(value, "sqrt")) } : {}),
      tickmode: "array",
      tickvals: ticks.map((value) => placed(value, "sqrt")),
      // A tick the scene gives is written as it is, so its text names the value it stands at.
      ticktext: ticks.map((value) => (given ? String(value).replace("-", "−") : tickText(value))),
    };
  }
  return {
    ...base,
    type: "linear",
    ...(axis.range ? { range: axis.range } : {}),
    ...(axis.ticks.length ? { tickmode: "array", tickvals: axis.ticks } : {}),
  };
}

/** A colour of the form `#rrggbb` at `alpha`, or the colour as it is. */
export function faded(colour: string, alpha: number): string {
  const found = /^#([0-9a-f]{6})$/i.exec(colour);
  if (!found) return colour;
  const value = Number.parseInt(found[1], 16);
  return `rgba(${(value >> 16) & 255}, ${(value >> 8) & 255}, ${value & 255}, ${alpha})`;
}

/** A key under a panel: each entry's name in its lines, whether the entries stand in rows, and the key's height. */
interface UnderKey {
  names: Map<string, string>;
  rows: boolean;
  height: number;
}

/** The key's entries: in each panel, the series of one label, colour and dash, which the key names once. */
export function entriesOf(scene: PlotScene): { ids: string[]; label: string; panel: number }[] {
  const found = new Map<string, { ids: string[]; label: string; panel: number }>();
  for (const each of scene.series) {
    const key = `${each.panel}\u0000${each.label}\u0000${each.colour}\u0000${each.dash.join(",")}`;
    const entry = found.get(key) ?? { ids: [], label: each.label, panel: each.panel };
    entry.ids.push(each.id);
    found.set(key, entry);
  }
  return [...found.values()];
}

/** The height of a key whose entries, of `lines` lines each, stand in rows across `room` CSS pixels. */
function rowsHeight(names: string[][], room: number): number {
  const widths = names.map((lines) => KEY_SAMPLE_PX + Math.max(...lines.map((line) => line.length)) * LABEL_CHAR_PX);
  // Plotly keeps one row where every entry fits in it, and else gives each entry the widest one's room.
  const one = widths.reduce((sum, each) => sum + each, 0) <= room;
  const columns = one ? names.length : Math.max(1, Math.floor(room / Math.max(...widths)));
  let lines = 0;
  for (let at = 0; at < names.length; at += columns)
    lines += Math.max(...names.slice(at, at + columns).map((each) => each.length));
  return lines === 0 ? 0 : lines * KEY_LINE_PX + KEY_ROOM_PX;
}

/**
 * The key of each panel where they stand under the panels, by the series' labels; null where they do not: the plot
 * holds one series, keys over its panels, or is narrow and keys one a panel. `width` is the plot's.
 */
export function underKeys(scene: PlotScene, width: number): UnderKey[] | null {
  const narrow = width < NARROW_PX;
  const entries = entriesOf(scene);
  const keyed = scene.panels.map((_, panel) => entries.filter((entry) => entry.panel === panel));
  if (narrow ? keyed.every((each) => each.length <= 1) : entries.length <= 1 || scene.key === "above") return null;
  if (!narrow) {
    return keyed.map((each) => {
      // A joined name, as four curves in one, takes a line for each.
      const names = new Map(each.map(({ label }) => [label, label.replaceAll("; ", ";<br>")]));
      const lines = each.map(({ label }) => names.get(label)?.split("<br>") ?? [label]);
      return { names, rows: true, height: rowsHeight(lines, width - MARGIN.l - MARGIN.r) };
    });
  }
  const room = width - KEY_SAMPLE_PX;
  return keyed.map((entries) => {
    const names = new Map(
      entries.map(({ label }) => [
        label,
        label
          .split("; ")
          .map((part) => folded(part, room))
          .join(";<br>"),
      ]),
    );
    const lines = entries.map(({ label }) => names.get(label)?.split("<br>").length ?? 1);
    return { names, rows: false, height: lines.reduce((sum, each) => sum + each, 0) * KEY_LINE_PX + KEY_ROOM_PX };
  });
}

/** The least height of a plot `width` wide, in CSS pixels, by which a lower view scrolls. */
export function leastHeight(scene: PlotScene, width: number): number {
  const under = underKeys(scene, width);
  if (under === null) return PANEL_LEAST_PX * Math.max(1, scene.panels.length);
  // A wide plot's panel keeps the height it has without a key, which adds its own.
  if (width >= NARROW_PX) return under.reduce((sum, key) => sum + PANEL_LEAST_PX + key.height, 0);
  return under.reduce((sum, key) => sum + BANDED_TOP_PX + OVER_KEY_LEAST_PX + MARGIN.b + key.height, 0);
}

export const suffix = (panel: number) => (panel === 0 ? "" : String(panel + 1));
