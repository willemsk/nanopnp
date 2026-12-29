// Where the map's furniture stands: the plot, the column of bars and the key laid out in CSS pixels, the plane's points
// as pixels and back, the axes' ticks, and the places of the marks and the names. Under 320 px wide the bars stand
// below the map.

import type { Marks } from "../../../src/scenes";
import type { Camera, Colour } from "./draw";
import type { MapScene } from "./scene";

/** A mark the keys or a click chose, to move by the arrows. */
export type Chosen =
  | { kind: "cut"; id: string }
  | { kind: "vertex"; index: number }
  | { kind: "handle"; id: string }
  | { kind: "pick"; id: string };

/**
 * The marks as the map draws them: the server's, one being placed, and one being dragged. `outline`
 * draws the vertices' edges, the dragged one at the pointer, while the scene's own outline is hidden.
 */
export interface MarksDrawn {
  marks: Marks | null;
  outline?: boolean;
  pending: { mark: "probe" | "cut" | "ruler"; at: [number, number] } | null;
  /**
   * The ruler: the ends set, the point its second end follows while it is set, and its distance's text once the
   * server has measured it. The page's alone: it is not written.
   */
  ruler?: { ends: [number, number][]; to: [number, number] | null; text: string | null } | null;
  chosen: Chosen | null;
  /** The box a Shift and a drag draws to select the vertices inside it: its two corners in pixels of the plot. */
  box?: [number, number, number, number] | null;
  dragged:
    | { kind: "cut"; id: string; at: number }
    | { kind: "handle"; id: string; at: number }
    | { kind: "vertex"; index: number; at: [number, number] }
    | null;
}

/** A handle's ends in pixels and its grip, at the middle of its part within the plot; null where none is in it. */
export function handleOf(
  handle: { axis: "r" | "z"; at_nm: number; span_nm: [number, number] },
  at: number,
  camera: Camera,
  plot: Box,
): { ends: [number, number, number, number]; grip: [number, number] | null } {
  const [low, high] = handle.span_nm;
  const [ax, ay] = handle.axis === "r" ? toPixel(camera, plot, at, low) : toPixel(camera, plot, low, at);
  const [bx, by] = handle.axis === "r" ? toPixel(camera, plot, at, high) : toPixel(camera, plot, high, at);
  // The grip stands at the middle of the segment's part the plot shows.
  const along =
    handle.axis === "r"
      ? [Math.max(0, Math.min(ay, by)), Math.min(plot.height, Math.max(ay, by))]
      : [Math.max(0, Math.min(ax, bx)), Math.min(plot.width, Math.max(ax, bx))];
  const across = handle.axis === "r" ? ax : ay;
  const extent = handle.axis === "r" ? plot.width : plot.height;
  const seen = along[0] <= along[1] && across >= 0 && across <= extent;
  const middle = (along[0] + along[1]) / 2;
  const grip: [number, number] | null = seen ? (handle.axis === "r" ? [across, middle] : [middle, across]) : null;
  return { ends: [ax, ay, bx, by], grip };
}

/**
 * The half-side, in CSS pixels, of the square drawn at each vertex of a loop: 0.35 times the median length of its
 * edges on screen, from 2 to 5 px; the largest where it has no edge.
 */
export function vertexHalf(points: [number, number][], closed: boolean, camera: Camera): number {
  const lengths: number[] = [];
  const edges = closed ? points.length : points.length - 1;
  for (let index = 0; index < edges && points.length >= 2; index += 1) {
    const [ar, az] = points[index];
    const [br, bz] = points[(index + 1) % points.length];
    lengths.push(Math.hypot(br - ar, bz - az) * camera.scale);
  }
  if (lengths.length === 0) return VERTEX_MOST_PX;
  lengths.sort((a, b) => a - b);
  const middle = lengths.length >> 1;
  const median = lengths.length % 2 === 1 ? lengths[middle] : (lengths[middle - 1] + lengths[middle]) / 2;
  return Math.min(VERTEX_MOST_PX, Math.max(VERTEX_LEAST_PX, VERTEX_SHARE * median));
}

/** A box in CSS pixels within the map's element. */
export interface Box {
  left: number;
  top: number;
  width: number;
  height: number;
}

/** Where the plot, its canvas, the column of bars and the key stand. */
export interface Layout {
  plot: Box;
  column: Box | null;
  /** The box of the key and the notes under the plot; null where they stand in the column. */
  foot: Box | null;
  below: boolean;
}

/** What stands beside a map's plot, as measured, in CSS pixels. */
export interface Content {
  /** The width of the bars alone, each with its title along its strip; 0 without one. */
  bars: number;
  /** The width of the key and the notes in the column: their longest word's, or more in a low map; 0 without them. */
  key: number;
  /** The height of the key and the notes laid across under the plot. */
  foot: number;
}

export const MARGIN = { left: 64, right: 16, top: 12, bottom: 48 };
/** The column's content before it is measured, its key kept out of the foot. */
export const UNMEASURED: Content = { bars: 112, key: 112, foot: Number.POSITIVE_INFINITY };
// The column fits its content, at least this wide and at most this share of the map.
const COLUMN_MIN = 56;
export const COLUMN_SHARE = 1 / 3;
const NARROW = 320;
// The room below a narrow map for its bars, legends and notes, stacked: the bar's title, strip and
// ends' texts, an end wrapped on two lines, then a note of three lines.
const BELOW = 144;
// Under a plot narrower than this the bars and the key take the map's whole width: a name had 54 px and was cut.
const BELOW_LEAST = 160;
// The least height a bar beside the plot is given, its ends' buttons in it, and the gap between its numbers and title.
export const BAR_LEAST = 80;
export const TITLE_GAP = 4;
// The gap under a key that stands under the plot.
export const FOOT_GAP = 8;
// The least height the key and the notes scroll in, three lines; in a lower column the bars scroll with them.
export const FOOT_LEAST = 48;
// The classes of a column whose key and notes scroll in the bars' leave, of one that scrolls whole, and of one laid
// out whole for a picture.
export const LOW = "np-map-column-low";
export const SCROLLS = "np-map-column-scrolls";
export const WHOLE = "np-map-column-whole";
export const TICK_PX = 5;
export const TICK_GAP_PX = 72;
export const POINT_R = 5;
export const PROBE_R = 4;
export const CROSS_PX = 8;
// A vertex's square has a half-side of this share of the median length of the loop's edges on screen, within
// these bounds: crowded vertices shrink as the map zooms out, apart (D11).
const VERTEX_SHARE = 0.35;
const VERTEX_LEAST_PX = 2;
const VERTEX_MOST_PX = 5;
/** A press within this of a vertex's square, in CSS pixels, lands on the vertex. */
export const VERTEX_REACH_PX = 3;
// A handle's grip: a bar across the segment, long along it.
export const GRIP_LONG_PX = 14;
export const GRIP_WIDE_PX = 8;
export const TEXT_GAP_PX = 8;
// A name wraps within the room beside its point less this gap, and never narrower than the least width.
export const LABEL_GAP_PX = 12;
export const LABEL_MIN_PX = 96;
/** The gap kept round a name moved off a crowded place. */
export const NAME_GAP_PX = 4;
/** What a level line's label keeps from the plot's right edge: the frame's line, and 2 px clear of it. */
export const HEIGHT_EDGE_PX = 3;
const ANCHOR_R = 2;
export const RULER_END_R = 3;
export const SVG = "http://www.w3.org/2000/svg";
// The narrow no-break space the server sets between a number and its unit, and the bar between a sign and its number.
export const UNIT_SPACE = "\u202f";

/** The width under the plot that a map of `width` CSS pixels gives its key and its notes. */
export const footWidth = (width: number): number => Math.max(0, width - MARGIN.left - MARGIN.right);

/**
 * Lay out a map of `width` by `height` CSS pixels over a window of `[across, up]` nm, with a column where it has bars,
 * a key or notes: no wider than its `content` needs, within 56 px and a third of the map. The key and the notes stand
 * in the column, or under the plot where the map's width limits it and the map is drawn no smaller there.
 */
export function layout(
  width: number,
  height: number,
  content: Content | null,
  [across, up]: readonly [number, number],
): Layout {
  const below = content !== null && width < NARROW;
  const laid = (column: number, foot: number): Layout => {
    const room = column > 0 ? Math.max(COLUMN_MIN, Math.min(width * COLUMN_SHARE, Math.ceil(column))) : 0;
    const right = room > 0 ? room + MARGIN.right / 2 : 0;
    const under = below ? BELOW : foot > 0 ? foot + FOOT_GAP : 0;
    const plot = {
      left: MARGIN.left,
      top: MARGIN.top,
      width: Math.max(0, width - MARGIN.left - MARGIN.right - right),
      height: Math.max(0, height - MARGIN.top - MARGIN.bottom - under),
    };
    const inset = plot.width < BELOW_LEAST ? MARGIN.right : MARGIN.left;
    const box = below
      ? { left: inset, top: height - BELOW, width: Math.max(0, width - inset - MARGIN.right), height: BELOW }
      : { left: width - right, top: MARGIN.top, width: room, height: plot.height };
    return {
      plot,
      column: below || room > 0 ? box : null,
      foot: foot > 0 ? { left: MARGIN.left, top: height - under, width: footWidth(width), height: foot } : null,
      below,
    };
  };
  if (content === null || below) return laid(0, 0);
  const beside = laid(Math.max(content.bars, content.key), 0);
  if (content.key <= 0) return beside;
  const under = laid(content.bars, content.foot);
  // The scales of the window fitted to a plot by its width and by its height.
  const wide = ({ plot }: Layout): number => plot.width / Math.max(across, 1e-9);
  const high = ({ plot }: Layout): number => plot.height / Math.max(up, 1e-9);
  return wide(beside) < high(beside) && Math.min(wide(under), high(under)) >= wide(beside) ? under : beside;
}

/** The pixel of a point of the plane, within the plot's box. */
export function toPixel(camera: Camera, plot: Box, r: number, z: number): [number, number] {
  return [
    (r - camera.centre[0]) * camera.scale + plot.width / 2,
    plot.height / 2 - (z - camera.centre[1]) * camera.scale,
  ];
}

/** The point of the plane at a pixel of the plot's box. */
export function toPlane(camera: Camera, plot: Box, x: number, y: number): [number, number] {
  return [
    camera.centre[0] + (x - plot.width / 2) / camera.scale,
    camera.centre[1] - (y - plot.height / 2) / camera.scale,
  ];
}

/** Ticks over `[low, high]` about every `count`th of it, at 1, 2 or 5 times a power of ten. */
export function ticks(low: number, high: number, count: number): { values: number[]; digits: number } {
  const span = high - low;
  if (!(span > 0) || !(count >= 1)) return { values: [], digits: 0 };
  const raw = span / count;
  const power = 10 ** Math.floor(Math.log10(raw));
  const ratio = raw / power;
  const step = (ratio < 1.5 ? 1 : ratio < 3 ? 2 : ratio < 7 ? 5 : 10) * power;
  const values: number[] = [];
  for (let k = Math.ceil(low / step); k * step <= high + step * 1e-9; k += 1) values.push(k * step);
  return { values, digits: Math.max(0, -Math.floor(Math.log10(step) + 1e-9)) };
}

/** A tick's text: its digits, the minus sign U+2212. */
export function tickText(value: number, digits: number): string {
  const text = (Math.abs(value) < 10 ** -(digits + 3) ? 0 : value).toFixed(digits);
  return text.replace("-", "−");
}

export const css = (colour: Colour): string => `rgb(${colour.map((channel) => Math.round(channel * 255)).join(" ")})`;

/** The categories of the cells `focus` holds: those a picked material keeps in colour. */
export function focused(scene: MapScene, values: string, focus: string): Set<number> {
  const categories = scene.values(values);
  const found = new Set<number>();
  for (const index of scene.indices(focus)) {
    if (index < categories.length) found.add(Math.round(categories[index]));
  }
  return found;
}

/** A colour table as a CSS gradient towards `towards`. */
export function gradient(table: Uint8Array, towards: "top" | "right"): string {
  const n = table.length / 4;
  const stops: string[] = [];
  for (let k = 0; k < n; k += 1) {
    const at = n === 1 ? 0 : (100 * k) / (n - 1);
    stops.push(`rgb(${table[4 * k]} ${table[4 * k + 1]} ${table[4 * k + 2]}) ${at.toFixed(3)}%`);
  }
  return `linear-gradient(to ${towards}, ${stops.join(", ")})`;
}

export function made<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className: string,
  text?: string,
): HTMLElementTagNameMap[K] {
  const element = document.createElement(tag);
  element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

/** A cut's label, and where its line meets the plot's axes. */
export interface CutText {
  words: SVGElement;
  id: string;
  axis: "r" | "z";
  x: number;
  y: number;
}

/** Where a cut's line stands, its `at` as it is held or dragged: on both halves for a mirrored one off the axis. */
export function cutPlaces(cut: Marks["cuts"][number], at = cut.at_nm): number[] {
  return cut.mirrored && at !== 0 ? [Math.abs(at), -Math.abs(at)] : [at];
}

/**
 * The top of each box in turn, at the nearest place, a pixel at a time, that crosses neither the plot's edge nor a box
 * before it nor one `taken`. Boxes too many for their places stand one under another, from as near their own places as
 * the plot allows.
 */
export function spreadTops(boxes: readonly Box[], plot: Box, taken: readonly Box[] = []): number[] {
  const placed: Box[] = [...taken];
  const clear = (box: Box): boolean =>
    box.left >= 0 &&
    box.top >= 0 &&
    box.left + box.width <= plot.width &&
    box.top + box.height <= plot.height &&
    placed.every(
      (other) =>
        box.left + box.width + NAME_GAP_PX <= other.left ||
        other.left + other.width + NAME_GAP_PX <= box.left ||
        box.top + box.height + NAME_GAP_PX <= other.top ||
        other.top + other.height + NAME_GAP_PX <= box.top,
    );
  const tops: number[] = [];
  for (const box of boxes) {
    let found: number | undefined;
    for (let shift = 0; shift <= plot.height && found === undefined; shift += 1)
      found = [box.top - shift, box.top + shift].find((each) => clear({ ...box, top: each }));
    if (found === undefined) break;
    placed.push({ ...box, top: found });
    tops.push(found);
  }
  if (tops.length === boxes.length) return tops;
  const height = boxes.reduce((sum, box) => sum + box.height + NAME_GAP_PX, -NAME_GAP_PX);
  const order = boxes.map((_, k) => k).sort((a, b) => boxes[a].top - boxes[b].top);
  const stacked = boxes.map(() => 0);
  let top = Math.max(0, Math.min(boxes[order[0]].top, plot.height - height));
  for (const k of order) {
    stacked[k] = top;
    top += boxes[k].height + NAME_GAP_PX;
  }
  return stacked;
}

/** The spacing in pixels of the points at which a domain's part in view is looked for. */
const NAME_GRID_PX = 24;

/**
 * Where a name stands in the plot: at its own point while that is in view; else, given the segments that bound its
 * domain, at the point of the domain's part in view farthest from its boundary and the plot's edge. Null where the
 * point is out of view and no part of the domain is in it.
 */
export function placeInView(
  at: [number, number],
  plot: Box,
  domain: () => { points: Float32Array; camera: Camera } | null,
): [number, number] | null {
  const [x, y] = at;
  // A point on the plot's edge is in view: rounding leaves it a hair outside.
  if (x >= -1 && x <= plot.width + 1 && y >= -1 && y <= plot.height + 1) return at;
  const bounds = domain();
  if (bounds === null) return null;
  const { points, camera } = bounds;
  const across = Math.max(2, Math.ceil(plot.width / NAME_GRID_PX));
  const down = Math.max(2, Math.ceil(plot.height / NAME_GRID_PX));
  // The rows' stretches inside the domain, filled even-odd, and the grid's points that lie in one.
  const inside = Array.from({ length: down }, () => new Array<number>(across).fill(0));
  let widest: { x: number; y: number; width: number } | null = null;
  for (let row = 0; row < down; row += 1) {
    const rowY = ((row + 0.5) * plot.height) / down;
    const [, z] = toPlane(camera, plot, 0, rowY);
    const crossings: number[] = [];
    for (let k = 0; k + 3 < points.length; k += 4) {
      const [ra, za, rb, zb] = [points[k], points[k + 1], points[k + 2], points[k + 3]];
      if (za > z !== zb > z) crossings.push(toPixel(camera, plot, ra + ((rb - ra) * (z - za)) / (zb - za), z)[0]);
    }
    crossings.sort((a, b) => a - b);
    for (let k = 0; k + 1 < crossings.length; k += 2) {
      const from = Math.max(0, crossings[k]);
      const to = Math.min(plot.width, crossings[k + 1]);
      if (to <= from) continue;
      if (widest === null || to - from > widest.width) widest = { x: (from + to) / 2, y: rowY, width: to - from };
      for (let column = 0; column < across; column += 1) {
        const columnX = ((column + 0.5) * plot.width) / across;
        if (columnX >= from && columnX <= to) inside[row][column] = 1;
      }
    }
  }
  // Each point's steps to the nearest point outside, the plot's edge among them, by two passes over the grid.
  const steps = (row: number, column: number): number => inside[row]?.[column] ?? 0;
  let best: [number, number] | null = null;
  let most = 0;
  for (const forward of [true, false])
    for (let i = 0; i < down * across; i += 1) {
      const k = forward ? i : down * across - 1 - i;
      const [row, column] = [Math.floor(k / across), k % across];
      if (inside[row][column] === 0) continue;
      const by = forward ? -1 : 1;
      const near = 1 + Math.min(steps(row + by, column), steps(row, column + by));
      inside[row][column] = forward ? near : Math.min(inside[row][column], near);
      if (!forward && inside[row][column] > most) {
        most = inside[row][column];
        best = [((column + 0.5) * plot.width) / across, ((row + 0.5) * plot.height) / down];
      }
    }
  // A domain narrower than the grid's step is named at its widest stretch.
  return best ?? (widest === null ? null : [widest.x, widest.y]);
}

/** A leader from a name's point, marked by a dot, to its box. */
export function leaderTo(x: number, y: number, toX: number, toY: number): SVGElement[] {
  const line = document.createElementNS(SVG, "line");
  line.setAttribute("class", "np-map-leader");
  line.setAttribute("x1", String(x));
  line.setAttribute("y1", String(y));
  line.setAttribute("x2", String(toX));
  line.setAttribute("y2", String(toY));
  const dot = document.createElementNS(SVG, "circle");
  dot.setAttribute("class", "np-map-anchor");
  dot.setAttribute("cx", String(x));
  dot.setAttribute("cy", String(y));
  dot.setAttribute("r", String(ANCHOR_R));
  return [line, dot];
}
