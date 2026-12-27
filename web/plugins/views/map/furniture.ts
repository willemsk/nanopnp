// The map's furniture, drawn as HTML and SVG over its canvas (D7): the axes and their ticks, the
// colour bars outlined at 3:1 with their ends' texts beside them, each end a button to its box in the
// properties, a category's legend, the key of its lines and filled regions, the scene's points and labels.
// Every number but an axis tick's is the server's text. Under 320 px wide the bars stand below the map.
// `paint` draws all of it again on a 2D canvas, for a picture of the map.

import type { Marks } from "../../../src/scenes";
import { nextHeld } from "../chrome";
import { type Camera, type Colour, fillOf, type Look, RECEDING } from "./draw";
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

const MARGIN = { left: 64, right: 16, top: 12, bottom: 48 };
/** The column's content before it is measured, its key kept out of the foot. */
export const UNMEASURED: Content = { bars: 112, key: 112, foot: Number.POSITIVE_INFINITY };
// The column fits its content, at least this wide and at most this share of the map.
const COLUMN_MIN = 56;
const COLUMN_SHARE = 1 / 3;
const NARROW = 320;
// The room below a narrow map for its bars, legends and notes, stacked: the bar's title, strip and
// ends' texts, an end wrapped on two lines, then a note of three lines.
const BELOW = 144;
// Under a plot narrower than this the bars and the key take the map's whole width: a name had 54 px and was cut.
const BELOW_LEAST = 160;
// The least height a bar beside the plot is given, its ends' buttons in it, and the gap between its numbers and title.
const BAR_LEAST = 80;
const TITLE_GAP = 4;
// The gap under a key that stands under the plot.
const FOOT_GAP = 8;
// The least height the key and the notes scroll in, three lines; in a lower column the bars scroll with them.
const FOOT_LEAST = 48;
// The classes of a column whose key and notes scroll in the bars' leave, of one that scrolls whole, and of one laid
// out whole for a picture.
const LOW = "np-map-column-low";
const SCROLLS = "np-map-column-scrolls";
const WHOLE = "np-map-column-whole";
const TICK_PX = 5;
const TICK_GAP_PX = 72;
const POINT_R = 5;
const PROBE_R = 4;
const CROSS_PX = 8;
// A vertex's square has a half-side of this share of the median length of the loop's edges on screen, within
// these bounds: crowded vertices shrink as the map zooms out, apart (D11).
const VERTEX_SHARE = 0.35;
const VERTEX_LEAST_PX = 2;
const VERTEX_MOST_PX = 5;
/** A press within this of a vertex's square, in CSS pixels, lands on the vertex. */
export const VERTEX_REACH_PX = 3;
// A handle's grip: a bar across the segment, long along it.
const GRIP_LONG_PX = 14;
const GRIP_WIDE_PX = 8;
const TEXT_GAP_PX = 8;
// A name wraps within the room beside its point less this gap, and never narrower than the least width.
const LABEL_GAP_PX = 12;
const LABEL_MIN_PX = 96;
/** The gap kept round a name moved off a crowded place. */
const NAME_GAP_PX = 4;
/** What a level line's label keeps from the plot's right edge: the frame's line, and 2 px clear of it. */
const HEIGHT_EDGE_PX = 3;
const ANCHOR_R = 2;
const RULER_END_R = 3;
const SVG = "http://www.w3.org/2000/svg";
// The narrow no-break space the server sets between a number and its unit, and the bar between a sign and its number.
const UNIT_SPACE = "\u202f";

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

const css = (colour: Colour): string => `rgb(${colour.map((channel) => Math.round(channel * 255)).join(" ")})`;

/** The categories of the cells `focus` holds: those a picked material keeps in colour. */
function focused(scene: MapScene, values: string, focus: string): Set<number> {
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

function made<K extends keyof HTMLElementTagNameMap>(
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
interface CutText {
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
function spreadTops(boxes: readonly Box[], plot: Box, taken: readonly Box[] = []): number[] {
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
function placeInView(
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
function leaderTo(x: number, y: number, toX: number, toY: number): SVGElement[] {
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

/** The furniture of one map, built once into its element and drawn again on each change. */
export class Furniture {
  readonly axes = made("div", "np-map-axes");
  readonly column = made("div", "np-map-column");
  /** The key, the legends and the notes: in the column, or under the plot. */
  readonly foot = made("div", "np-map-foot");
  readonly overlay = document.createElementNS(SVG, "svg");
  readonly labels = made("div", "np-map-labels");
  readonly marks = document.createElementNS(SVG, "g");
  /** What a bar's end's button does: show the end's box, `bar:<bar>:low` or `:high`, in the properties. */
  endPressed: ((bar: string, end: "low" | "high") => void) | null = null;

  /** The button under the column's first note, which leads to the stage the note says is not built. */
  next: HTMLButtonElement | null = null;

  private readonly root: HTMLElement;

  constructor(root: HTMLElement) {
    this.axes.setAttribute("aria-hidden", "true");
    this.overlay.classList.add("np-map-overlay");
    this.overlay.setAttribute("aria-hidden", "true");
    this.labels.setAttribute("aria-hidden", "true");
    root.append(this.axes, this.overlay, this.labels, this.column);
    this.root = root;
  }

  /** Draw the axes, the points, the labels and the column for `camera` over `box`. */
  draw(scene: MapScene, look: Look, at: Layout, camera: Camera, shown: (id: string) => boolean): void {
    this.drawAxes(scene, at.plot, camera);
    this.drawPoints(scene, look, at.plot, camera, shown);
    this.drawColumn(scene, look, at, shown);
  }

  /**
   * What the bars, and the key with the notes, need beside or under the plot of a map of `width` by `height` CSS
   * pixels; null where nothing is drawn beside it, or it stands below a narrow map.
   */
  measure(width: number, height: number): Content | null {
    if (this.foot.parentElement === null || this.foot.hidden) return null;
    if (this.column.classList.contains("np-map-column-below")) return null;
    // A bar is as wide as its strip with its numbers on one line, then its title on as many as the strip's height asks.
    const upright = [...this.column.querySelectorAll<HTMLElement>(".np-map-bar")];
    const bars = upright.map((bar) => {
      const [body, title] = [".np-map-bar-body", ".np-map-bar-title"].map((part) => bar.querySelector(part));
      if (!(body instanceof HTMLElement) || title === null) return 0;
      const { width: kept } = body.style;
      // A column too narrow for the bar squeezes its numbers, and would be measured as wide enough.
      Object.assign(body.style, { width: "max-content", flexShrink: "0" });
      const wide = body.getBoundingClientRect().width + TITLE_GAP + title.getBoundingClientRect().width;
      Object.assign(body.style, { width: kept, flexShrink: "" });
      return wide;
    });
    if (this.foot.childElementCount === 0) return { bars: Math.max(0, ...bars), key: 0, foot: 0 };
    const across = this.foot.classList.contains("np-map-foot-across");
    const low = this.column.classList.contains(LOW);
    const scrolled = [this.column.scrollTop, this.foot.scrollTop];
    this.column.classList.remove(LOW);
    const { width: keptWidth, height: keptHeight } = this.foot.style;
    const sized = (wide: string): DOMRect => {
      this.foot.style.width = wide;
      return this.foot.getBoundingClientRect();
    };
    this.foot.style.height = "auto";
    this.foot.classList.remove("np-map-foot-across");
    // In a low map the notes wrap less, up to the column's most, so that they leave the bars their height.
    const room = height - MARGIN.top - MARGIN.bottom - bars.length * BAR_LEAST;
    let key = sized("min-content");
    for (let share = 1; share <= 4 && key.height > room; share += 1) {
      const wide = (width * COLUMN_SHARE * share) / 4;
      if (wide > key.width) key = sized(`${wide}px`);
    }
    this.foot.classList.add("np-map-foot-across");
    const { height: foot } = sized(`${footWidth(width)}px`);
    this.foot.classList.toggle("np-map-foot-across", across);
    Object.assign(this.foot.style, { width: keptWidth, height: keptHeight });
    this.column.classList.toggle(LOW, low);
    [this.column.scrollTop, this.foot.scrollTop] = scrolled;
    return { bars: Math.max(0, ...bars), key: key.width, foot };
  }

  /**
   * Paint the furniture as laid out on a 2D canvas whose origin is `origin`'s top left, in CSS pixels: the axes, the
   * points, labels and marks, then the bars, the legends and the key, in the colours the page computes. `table`
   * gives a bar's colour table by its array's name.
   */
  paint(context: CanvasRenderingContext2D, origin: DOMRect, table: (name: string) => Uint8Array): void {
    paintBoxes(context, this.axes, origin, table);
    paintTexts(context, this.axes, origin);
    paintShapes(context, this.overlay, origin);
    paintTexts(context, this.overlay, origin);
    paintBoxes(context, this.labels, origin, table);
    paintTexts(context, this.labels, origin);
    for (const part of [this.column, this.foot]) {
      // The key in the column is painted with it.
      if (part.parentElement !== this.root) continue;
      paintBoxes(context, part, origin, table);
      paintTexts(context, part, origin);
    }
  }

  /**
   * Run `run` with the key and the notes laid out whole, none of them scrolled, and give it the height that the map
   * takes to hold them, in CSS pixels.
   */
  whole(run: (height: number) => void): void {
    const kept = [this.column, this.foot].map((part) => part.scrollTop);
    this.column.classList.add(WHOLE);
    const { top, height } = this.root.getBoundingClientRect();
    const bottom = this.foot.checkVisibility() ? this.foot.getBoundingClientRect().bottom - top : 0;
    try {
      run(bottom > height ? Math.ceil(bottom + FOOT_GAP) : height);
    } finally {
      this.column.classList.remove(WHOLE);
      [this.column.scrollTop, this.foot.scrollTop] = kept;
    }
  }

  /** Place a box's element in CSS pixels. */
  static place(element: HTMLElement | SVGElement, box: Box): void {
    Object.assign(element.style, {
      left: `${box.left}px`,
      top: `${box.top}px`,
      width: `${box.width}px`,
      height: `${box.height}px`,
    });
  }

  private drawAxes(scene: MapScene, plot: Box, camera: Camera): void {
    const [r0, z1] = toPlane(camera, plot, 0, 0);
    const [r1, z0] = toPlane(camera, plot, plot.width, plot.height);
    const parts: Node[] = [];
    const frame = made("div", "np-map-frame");
    Furniture.place(frame, plot);
    parts.push(frame);
    const along = ticks(r0, r1, Math.max(2, plot.width / TICK_GAP_PX));
    for (const value of along.values) {
      const x = plot.left + (value - camera.centre[0]) * camera.scale + plot.width / 2;
      const tick = made("div", "np-map-tick np-map-tick-r");
      Object.assign(tick.style, { left: `${x}px`, top: `${plot.top + plot.height}px`, height: `${TICK_PX}px` });
      const text = made("div", "np-map-tick-text np-map-tick-text-r", tickText(value, along.digits));
      Object.assign(text.style, { left: `${x}px`, top: `${plot.top + plot.height + TICK_PX + 2}px` });
      parts.push(tick, text);
    }
    const up = ticks(z0, z1, Math.max(2, plot.height / TICK_GAP_PX));
    for (const value of up.values) {
      const y = plot.top + plot.height / 2 - (value - camera.centre[1]) * camera.scale;
      const tick = made("div", "np-map-tick np-map-tick-z");
      Object.assign(tick.style, { left: `${plot.left - TICK_PX}px`, top: `${y}px`, width: `${TICK_PX}px` });
      const text = made("div", "np-map-tick-text np-map-tick-text-z", tickText(value, up.digits));
      Object.assign(text.style, { right: `calc(100% - ${plot.left - TICK_PX - 3}px)`, top: `${y}px` });
      parts.push(tick, text);
    }
    const [rTitle, zTitle] = scene.head.axes;
    const below = made("div", "np-map-axis-title np-map-axis-title-r", rTitle);
    Object.assign(below.style, { left: `${plot.left + plot.width / 2}px`, top: `${plot.top + plot.height + 24}px` });
    const beside = made("div", "np-map-axis-title np-map-axis-title-z", zTitle);
    Object.assign(beside.style, { left: "4px", top: `${plot.top + plot.height / 2}px` });
    parts.push(below, beside);
    this.axes.replaceChildren(...parts);
  }

  private drawPoints(scene: MapScene, look: Look, plot: Box, camera: Camera, shown: (id: string) => boolean): void {
    Furniture.place(this.overlay, plot);
    Furniture.place(this.labels, plot);
    this.overlay.setAttribute("viewBox", `0 0 ${plot.width} ${plot.height}`);
    const circles: SVGElement[] = [];
    const texts: HTMLElement[] = [];
    const heights: [HTMLElement, number][] = [];
    for (const layer of scene.head.layers) {
      if (!shown(layer.id)) continue;
      if (layer.kind === "points") {
        const points = scene.points(layer.points);
        const { colour, width } = look.role(layer.role);
        for (let k = 0; k < points.length / 2; k += 1) {
          const [x, y] = toPixel(camera, plot, points[2 * k], points[2 * k + 1]);
          const circle = document.createElementNS(SVG, "circle");
          circle.setAttribute("cx", String(x));
          circle.setAttribute("cy", String(y));
          circle.setAttribute("r", String(POINT_R));
          circle.setAttribute("class", "np-map-point");
          circle.setAttribute("stroke", layer.colours?.[k] ?? css(colour));
          circle.setAttribute("stroke-width", String(Math.max(2, width)));
          circles.push(circle);
        }
      } else if (layer.kind === "labels") {
        for (const label of layer.labels) {
          const at = placeInView(toPixel(camera, plot, label.at_nm[0], label.at_nm[1]), plot, () =>
            label.outline ? { points: scene.points(label.outline), camera } : null,
          );
          if (at === null) continue;
          const [x, y] = at;
          const text = made("div", "np-map-label", label.text);
          // A name stands on the side of its point with the more room, wrapped within it, so that it
          // crosses neither the plot's edge nor the bars beside it.
          const left = x > plot.width / 2;
          if (left) text.classList.add("np-map-label-left");
          const room = Math.max(LABEL_MIN_PX, (left ? x : plot.width - x) - LABEL_GAP_PX);
          Object.assign(text.style, { left: `${x}px`, top: `${y}px`, maxWidth: `${room}px` });
          text.dataset.at = `${x},${y}`;
          texts.push(text);
        }
      } else if (layer.kind === "lines" && layer.label) {
        // A level line's label stands on its right end, and inside the plot's frame where the line runs past it.
        const points = scene.points(layer.points);
        const [x0, y] = toPixel(camera, plot, points[0], points[1]);
        const [x1] = toPixel(camera, plot, points[points.length - 2], points[points.length - 1]);
        const [start, end] = [Math.min(x0, x1), Math.min(Math.max(x0, x1), plot.width)];
        if (y < 0 || y > plot.height || end < 0 || start > plot.width) continue;
        const text = made("div", "np-map-label np-map-label-left np-map-height", layer.label);
        const maxWidth = `${plot.width - 2 * HEIGHT_EDGE_PX}px`;
        Object.assign(text.style, { left: `${plot.width}px`, top: `${y}px`, maxWidth });
        text.dataset.at = `${end - NAME_GAP_PX},${y}`;
        heights.push([text, end]);
        texts.push(text);
      }
    }
    this.labels.replaceChildren(...texts);
    for (const [text, end] of heights) {
      text.style.left = `${Math.min(plot.width - HEIGHT_EDGE_PX, end + text.offsetWidth)}px`;
    }
    const leaders = texts.length > 0 ? this.spread(texts, plot) : [];
    this.overlay.replaceChildren(...circles, ...leaders, this.marks);
  }

  /**
   * Move a name that overlaps one placed before it, or runs past the plot, to the nearest free place above or below,
   * with a thin line from its point to it; where some name finds none, stack every name down the plot, each in its
   * points' order. Each name stays whole and readable within the plot, and still points at its place.
   */
  private spread(texts: HTMLElement[], plot: Box): SVGElement[] {
    const origin = this.labels.getBoundingClientRect();
    const boxes = texts.map((text) => {
      const box = text.getBoundingClientRect();
      return { left: box.left - origin.left, top: box.top - origin.top, width: box.width, height: box.height };
    });
    const tops = spreadTops(boxes, plot);
    const leaders: SVGElement[] = [];
    texts.forEach((text, k) => {
      const box = boxes[k];
      const shift = tops[k] - box.top;
      if (Math.abs(shift) < 0.5) return;
      const moved = { ...box, top: box.top + shift };
      text.style.top = `${Number.parseFloat(text.style.top) + shift}px`;
      text.dataset.moved = "true";
      const [x, y] = (text.dataset.at ?? "0,0").split(",").map(Number);
      // A name moved less than its height still stands beside its point, and needs no line.
      if (moved.top <= y && y <= moved.top + moved.height) return;
      // The line runs from the name's point to the nearer edge of its box, at the box's end beside the point.
      const toY = shift < 0 ? moved.top + moved.height : moved.top;
      const toX = text.classList.contains("np-map-label-left")
        ? Math.min(moved.left + moved.width - NAME_GAP_PX, x)
        : Math.max(moved.left + NAME_GAP_PX, x);
      leaders.push(...leaderTo(x, y, toX, toY));
    });
    return leaders;
  }

  private drawColumn(scene: MapScene, look: Look, at: Layout, shown: (id: string) => boolean): void {
    this.column.hidden = at.column === null;
    this.foot.hidden = at.column === null && at.foot === null;
    if (this.foot.hidden) return;
    if (at.column !== null) Furniture.place(this.column, at.column);
    this.column.classList.toggle("np-map-column-below", at.below);
    const bars: HTMLElement[] = [];
    const parts: HTMLElement[] = [];
    const drawnBars = new Set<string>();
    // The key names each keyed line and each filled region in its colour, a title in one colour once.
    const key: HTMLElement[] = [];
    const keyed = new Set<string>();
    for (const layer of scene.head.layers) {
      if (!shown(layer.id)) continue;
      if ((layer.kind === "surface" || layer.kind === "cells" || layer.kind === "grid") && layer.bar) {
        if (drawnBars.has(layer.bar)) continue;
        drawnBars.add(layer.bar);
        const bar = scene.head.bars[layer.bar];
        if (bar === undefined) continue;
        const levels = layer.kind === "cells" ? [] : (layer.contours?.levels ?? []);
        bars.push(this.bar(scene, bar, look, at.below, levels, layer.bar));
      } else if (layer.kind === "cells" && layer.palette && layer.legend?.length) {
        const legend = made("ul", "np-map-legend");
        legend.setAttribute("aria-label", layer.title);
        // With a material picked, the others' rows recede as their cells do.
        const kept = layer.focus ? focused(scene, layer.values, layer.focus) : null;
        layer.legend.forEach((name, k) => {
          const row = made("li", "np-map-legend-row");
          const swatch = made("span", "np-map-swatch");
          const recedes = kept !== null && !kept.has(k);
          swatch.style.background = recedes ? css(RECEDING[look.theme]) : (layer.palette?.[k] ?? "transparent");
          row.append(swatch, made("span", "", name));
          legend.append(row);
        });
        parts.push(legend);
      } else if (layer.kind === "lines" && layer.keyed) {
        const colour = layer.colour ? look.parse(layer.colour) : look.role(layer.role).colour;
        const named = `${layer.title} ${css(colour)}`;
        if (keyed.has(named)) continue;
        keyed.add(named);
        const swatch = made("span", "np-map-key-line");
        swatch.style.borderTopColor = css(colour);
        swatch.style.borderTopWidth = `${Math.max(2, look.role(layer.role).width)}px`;
        key.push(this.keyRow(swatch, layer.title));
      } else if (layer.kind === "regions") {
        const fill = fillOf(layer, look);
        if (fill === null) continue;
        for (const title of [layer.title, ...(layer.also ?? [])]) {
          const swatch = made("span", "np-map-swatch");
          swatch.style.background = css(fill);
          key.push(this.keyRow(swatch, title));
        }
      }
    }
    if (key.length) {
      const list = made("ul", "np-map-legend np-map-key");
      list.setAttribute("aria-label", "Key");
      list.append(...key);
      parts.push(list);
    }
    // A scene with no layer says its first note in the map's body.
    const notes = scene.head.layers.length === 0 ? scene.head.notes.slice(1) : scene.head.notes;
    notes.forEach((note, index) => {
      parts.push(made("p", "np-map-note", note));
      if (index === 0 && this.next !== null) parts.push(this.next);
    });
    const focus = nextHeld(this.foot);
    const footHeld = document.activeElement === this.foot;
    const scrolled = [this.column.scrollTop, this.foot.scrollTop];
    this.foot.replaceChildren(...parts);
    this.foot.classList.toggle("np-map-foot-across", at.foot !== null);
    if (at.foot === null) {
      Object.assign(this.foot.style, { left: "", top: "", width: "", height: "" });
      // The key is kept in its place in the page, since moving it would take the keys' focus from it.
      for (const each of [...this.column.children]) if (each !== this.foot) each.remove();
      if (this.foot.parentElement !== this.column) this.column.append(this.foot);
      this.foot.before(...bars);
    } else {
      this.column.replaceChildren(...bars);
      if (this.foot.parentElement !== this.root) this.root.append(this.foot);
      Furniture.place(this.foot, at.foot);
    }
    focus();
    this.spaceTicks();
    this.reach(at.below);
    // Moved under the plot, the key and the notes lose the keys' focus, which then fell to the page.
    if (footHeld && !this.root.contains(document.activeElement)) this.root.focus({ preventScroll: true });
    [this.column.scrollTop, this.foot.scrollTop] = scrolled;
  }

  /**
   * Let what the column has no room for scroll, by the pointer and by the keys: the key and the notes under the bars,
   * and the whole column where they would have less than three lines or where it stands below a narrow map.
   */
  private reach(below: boolean): void {
    const { column, foot } = this;
    column.classList.remove(LOW, SCROLLS);
    // Scrolled, the notes would be found higher than they stand.
    column.scrollTop = 0;
    const inside = !below && foot.parentElement === column && foot.childElementCount > 0;
    const cut = inside && foot.getBoundingClientRect().bottom > column.getBoundingClientRect().bottom + 1;
    column.classList.toggle(LOW, cut);
    const whole = cut && foot.clientHeight < FOOT_LEAST;
    if (whole) column.classList.replace(LOW, SCROLLS);
    const scrolls = [
      [foot, cut && !whole, "Key and notes"],
      [column, whole || (below && column.scrollHeight > column.clientHeight + 1), "Colour bars and notes"],
    ] as const;
    // Each box that scrolls has a name and a place in the keys' order; the focus goes from one that no longer does to
    // the one that does, or to the map.
    for (const [box, on, name] of scrolls)
      if (on) {
        box.tabIndex = 0;
        box.setAttribute("role", "group");
        box.setAttribute("aria-label", name);
      }
    for (const [box, on] of scrolls) {
      if (on) continue;
      if (document.activeElement === box)
        (scrolls.find((each) => each[1])?.[0] ?? this.root).focus({ preventScroll: true });
      for (const each of ["tabindex", "role", "aria-label"]) box.removeAttribute(each);
    }
  }

  /**
   * Hide a bar's tick text that crosses an end's text or a tick shown before it, and widen an upright bar to hold the
   * others, which stand out of its flow, before its title.
   */
  private spaceTicks(): void {
    for (const body of this.column.querySelectorAll<HTMLElement>(".np-map-bar-body")) {
      const taken = [...body.querySelectorAll<HTMLElement>(".np-map-bar-end")].map((each) =>
        each.getBoundingClientRect(),
      );
      // Zero is kept before any other number: a bar across it reads from it.
      const ticks = [...body.querySelectorAll<HTMLElement>(".np-map-bar-tick-text")];
      ticks.sort((a, b) => Number(b.dataset.zero !== undefined) - Number(a.dataset.zero !== undefined));
      for (const tick of ticks) {
        const box = tick.getBoundingClientRect();
        const crosses = taken.some(
          (other) =>
            box.left < other.right && other.left < box.right && box.top < other.bottom && other.top < box.bottom,
        );
        tick.classList.toggle("np-map-bar-tick-hidden", crosses);
        if (!crosses) taken.push(box);
      }
      if (this.column.classList.contains("np-map-column-below")) continue;
      const { left } = body.getBoundingClientRect();
      body.style.minWidth = `${Math.ceil(Math.max(0, ...taken.map((each) => each.right - left)))}px`;
    }
  }

  private keyRow(swatch: HTMLElement, title: string): HTMLElement {
    const row = made("li", "np-map-legend-row");
    row.append(swatch, made("span", "", title));
    return row;
  }

  private bar(
    scene: MapScene,
    bar: MapScene["head"]["bars"][string],
    look: Look,
    below: boolean,
    levels: number[],
    name: string,
  ): HTMLElement {
    const figure = made("figure", below ? "np-map-bar" : "np-map-bar np-map-bar-upright");
    // The title says the unit once: a text in that unit is drawn as its number alone.
    const unit = bar.unit ? `${UNIT_SPACE}${bar.unit}` : null;
    const bare = (text: string): string => (unit && text.endsWith(unit) ? text.slice(0, -unit.length) : text);
    figure.dataset.bar = name;
    const title = bar.unit ? `${bar.quantity} (${bar.unit})` : bar.quantity;
    // The unit is not broken across two lines, as a bar's ends keep theirs.
    const caption = made("figcaption", "np-map-bar-title", bar.unit ? `${bar.quantity} ` : title);
    if (bar.unit) caption.append(made("span", "np-map-bar-unit", `(${bar.unit})`));
    const strip = made("div", "np-map-bar-strip");
    const table = scene.table(look.theme === "dark" ? bar.dark : bar.light);
    strip.style.background = gradient(table, below ? "right" : "top");
    strip.dataset.table = look.theme === "dark" ? bar.dark : bar.light;
    // The levels and the ticks stand at their coordinate within the span the table covers.
    const [from, to] = bar.span;
    const share = (at: number): number | null => (to > from ? (100 * (at - from)) / (to - from) : null);
    const placed = (element: HTMLElement, at: number): boolean => {
      const where = share(at);
      if (where === null || where < -1e-9 || where > 100 + 1e-9) return false;
      if (below) element.style.left = `${where}%`;
      else element.style.bottom = `${where}%`;
      return true;
    };
    for (const level of levels) {
      const mark = made("span", "np-map-bar-level");
      if (placed(mark, level)) strip.append(mark);
    }
    const tickTexts: HTMLElement[] = [];
    for (const tick of bar.ticks) {
      const mark = made("span", "np-map-bar-tick");
      if (!placed(mark, tick.at)) continue;
      strip.append(mark);
      const words = made("span", "np-map-bar-tick-text", bare(tick.text));
      words.dataset.at = String(tick.at);
      if (tick.at === 0 && bar.scale !== "log") words.dataset.zero = "";
      placed(words, tick.at);
      tickTexts.push(words);
    }
    // An end's sign and number, then its unit: a narrow column breaks the line between them alone. The end is a
    // button that shows its box in the properties.
    const end = (which: "high" | "low", beyond: string, whole: string): HTMLElement => {
      const text = bare(whole);
      const element = made("button", `np-map-bar-end np-map-bar-${which}`);
      element.type = "button";
      element.dataset.end = which;
      const at = text.indexOf(UNIT_SPACE);
      const number = made("span", "np-map-bar-number");
      const clipped = bar.clipped_ends[which === "low" ? 0 : 1];
      if (clipped) number.append(made("span", "np-map-bar-beyond", beyond));
      number.append(at < 0 ? text : text.slice(0, at + 1));
      const words = made("span", "np-map-bar-text");
      words.append(number);
      if (at >= 0) words.append(document.createElement("wbr"), made("span", "np-map-bar-unit", text.slice(at + 1)));
      element.append(words);
      // A reversed bar's lesser end, at its foot, is its Colours to.
      const box = (which === "low") !== bar.reversed ? "low" : "high";
      element.setAttribute(
        "aria-label",
        `${clipped ? beyond : ""}${whole}: ${box === "low" ? "Colours from" : "Colours to"}`,
      );
      element.addEventListener("click", () => this.endPressed?.(name, box));
      return element;
    };
    // The sign is held to its number by a narrow no-break space.
    const high = end("high", `≥${UNIT_SPACE}`, bar.high_text);
    const low = end("low", `≤${UNIT_SPACE}`, bar.low_text);
    const body = made("div", "np-map-bar-body");
    body.append(strip, high, low, ...tickTexts);
    // Beside the plot the title runs along the strip, as the z axis's does along its axis.
    figure.append(...(below ? [caption, body] : [body, caption]));
    figure.setAttribute(
      "aria-label",
      bar.reversed
        ? `${title}: from ${bar.high_text} to ${bar.low_text}, the colour map reversed`
        : `${title}: from ${bar.low_text} to ${bar.high_text}`,
    );
    return figure;
  }

  /** Draw the probes with the server's texts, the cuts, an outline's vertices, and a mark in motion. */
  drawMarks(drawn: MarksDrawn, camera: Camera, plot: Box): void {
    const parts: SVGElement[] = [];
    const { marks, pending, chosen, dragged } = drawn;
    const pixel = (r: number, z: number): [number, number] => toPixel(camera, plot, r, z);
    const shape = (tag: string, attributes: Record<string, string | number>, className: string): SVGElement => {
      const element = document.createElementNS(SVG, tag);
      for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, String(value));
      element.setAttribute("class", className);
      return element;
    };
    const text = (x: number, y: number, words: string): SVGElement => {
      const element = shape("text", { x, y, "dominant-baseline": "middle" }, "np-map-mark-text");
      element.textContent = words;
      return element;
    };
    const line = (axis: "r" | "z", at: number, className: string): SVGElement[] => {
      const [x, y] = pixel(axis === "r" ? at : 0, axis === "z" ? at : 0);
      const ends = axis === "r" ? { x1: x, x2: x, y1: 0, y2: plot.height } : { x1: 0, x2: plot.width, y1: y, y2: y };
      return [shape("line", ends, "np-map-mark-halo"), shape("line", ends, `np-map-mark ${className}`)];
    };
    const probe = (r: number, z: number, className: string): SVGElement[] => {
      const [x, y] = pixel(r, z);
      return [
        shape("circle", { cx: x, cy: y, r: PROBE_R }, "np-map-mark-halo"),
        shape("circle", { cx: x, cy: y, r: PROBE_R }, `np-map-mark ${className}`),
        shape("line", { x1: x - CROSS_PX, x2: x + CROSS_PX, y1: y, y2: y }, `np-map-mark ${className}`),
        shape("line", { x1: x, x2: x, y1: y - CROSS_PX, y2: y + CROSS_PX }, `np-map-mark ${className}`),
      ];
    };
    const cutTexts: CutText[] = [];
    for (const cut of marks?.cuts ?? []) {
      const moving = dragged?.kind === "cut" && dragged.id === cut.id;
      const isChosen = chosen?.kind === "cut" && chosen.id === cut.id;
      const at = dragged?.kind === "cut" && moving ? dragged.at : cut.at_nm;
      const group = shape("g", { "data-cut": cut.id }, "np-map-cut");
      // A mirrored map's cut along z stands on both halves, on each at its own run's radius.
      for (const where of cutPlaces(cut, at)) {
        group.append(...line(cut.axis, where, isChosen || moving ? "np-map-mark-chosen" : ""));
        if (moving) continue;
        const [x, y] = pixel(cut.axis === "r" ? where : 0, cut.axis === "z" ? where : 0);
        const words =
          cut.axis === "r"
            ? text(x + (where < 0 ? -1 : 1) * (TEXT_GAP_PX / 2), TEXT_GAP_PX * 1.5, cut.text)
            : text(TEXT_GAP_PX, y - TEXT_GAP_PX - NAME_GAP_PX, cut.text);
        if (cut.axis === "r" && where < 0) words.setAttribute("text-anchor", "end");
        // A line out of the map names nothing in it.
        if (cut.axis === "r" ? x < 0 || x > plot.width : y < 0 || y > plot.height) continue;
        cutTexts.push({ words, id: cut.id, axis: cut.axis, x, y });
      }
      parts.push(group);
    }
    for (const handle of marks?.handles ?? []) {
      const moving = dragged?.kind === "handle" && dragged.id === handle.id;
      const isChosen = (chosen?.kind === "handle" && chosen.id === handle.id) || moving;
      const at = dragged?.kind === "handle" && moving ? dragged.at : handle.at_nm;
      const { ends, grip } = handleOf(handle, at, camera, plot);
      const group = shape("g", { "data-handle": handle.id }, "np-map-handle");
      const chosenClass = isChosen ? " np-map-mark-chosen" : "";
      if (grip !== null) {
        // The segment is drawn within the plot alone, as a cut is: past it stand the bars and the legend.
        const [low, high] = handle.axis === "r" ? [0, plot.height] : [0, plot.width];
        const kept = (value: number): number => Math.max(low, Math.min(high, value));
        const segment =
          handle.axis === "r"
            ? { x1: ends[0], y1: kept(ends[1]), x2: ends[2], y2: kept(ends[3]) }
            : { x1: kept(ends[0]), y1: ends[1], x2: kept(ends[2]), y2: ends[3] };
        group.append(shape("line", segment, "np-map-mark-halo"), shape("line", segment, `np-map-mark${chosenClass}`));
        const [x, y] = grip;
        const [w, h] = handle.axis === "r" ? [GRIP_WIDE_PX, GRIP_LONG_PX] : [GRIP_LONG_PX, GRIP_WIDE_PX];
        group.append(
          shape("rect", { x: x - w / 2, y: y - h / 2, width: w, height: h, rx: 2 }, `np-map-grip${chosenClass}`),
        );
        if (isChosen) {
          // The label stands past the segment's end with the more room, in line with it, so that it crosses neither
          // the segment nor the faces beside it (a membrane's faces lie a few pixels either side of its centre's).
          // Where neither end leaves room for it, it stands on the side of the grip with the more room, so that the
          // plot's edge clips none of it.
          const [from, to] = handle.axis === "r" ? [segment.y1, segment.y2] : [segment.x1, segment.x2];
          const [near, far] = [Math.min(from, to), Math.max(from, to)];
          const extent = handle.axis === "r" ? plot.height : plot.width;
          const before = near >= extent - far;
          const room = before ? near : extent - far;
          let words: SVGElement;
          let left: boolean;
          if (handle.axis === "z" && room >= LABEL_MIN_PX + TEXT_GAP_PX) {
            left = before;
            words = text(before ? near - TEXT_GAP_PX : far + TEXT_GAP_PX, y, handle.text);
          } else if (handle.axis === "r" && room >= 2 * TEXT_GAP_PX) {
            left = x > plot.width / 2;
            words = text(x, before ? near - TEXT_GAP_PX : far + TEXT_GAP_PX, handle.text);
          } else {
            left = x > plot.width / 2;
            words = text(
              x + (left ? -GRIP_LONG_PX : GRIP_LONG_PX),
              y + (y < 2 * GRIP_LONG_PX ? GRIP_LONG_PX : -GRIP_LONG_PX),
              handle.text,
            );
          }
          if (left) words.setAttribute("text-anchor", "end");
          group.append(words);
        }
      }
      parts.push(group);
    }
    const wrapped: [SVGElement, number, number][] = [];
    const mirrored = (marks?.probes ?? []).some((each) => each.r_nm < 0);
    for (const each of marks?.probes ?? []) {
      const group = shape("g", { "data-probe": `${each.r_nm},${each.z_nm}` }, "np-map-probe");
      const [x, y] = pixel(each.r_nm, each.z_nm);
      // The text stands on the side of the probe with the more room, as a chosen grip's does, wrapped within it.
      // On a mirrored map it stands away from the axis where it fits, on its own run's half: over the other half
      // it would cover that run's mark of the same probe.
      const gap = CROSS_PX + TEXT_GAP_PX / 2;
      const outward = each.r_nm < 0 ? x : plot.width - x;
      const own = mirrored && each.r_nm !== 0 && outward >= LABEL_MIN_PX + gap;
      const left = own ? each.r_nm < 0 : x > plot.width / 2;
      const words = text(x + (left ? -1 : 1) * gap, y, each.text);
      if (left) words.setAttribute("text-anchor", "end");
      wrapped.push([words, Math.max(LABEL_MIN_PX, (left ? x : plot.width - x) - gap), plot.height]);
      group.append(...probe(each.r_nm, each.z_nm, ""), words);
      parts.push(group);
    }
    const vertices = marks?.vertices?.points ?? [];
    if (drawn.outline && vertices.length >= 2) {
      // The edges follow the dragged corner: each corner is a point of its own, so the two edges at
      // it are drawn from their neighbours to the pointer, and no other corner moves.
      const corners = vertices.map(([r, z], index) =>
        dragged?.kind === "vertex" && dragged.index === index ? pixel(...dragged.at) : pixel(r, z),
      );
      const points = corners.map(([x, y]) => `${x},${y}`).join(" ");
      const tag = marks?.vertices?.closed === false ? "polyline" : "polygon";
      parts.push(shape(tag, { points, "data-outline": "moving" }, "np-map-outline"));
    }
    // The selected vertices are drawn after the rest and the chosen one last, over the neighbours that crowd them on
    // a loop of many vertices.
    const half = vertexHalf(vertices, marks?.vertices?.closed !== false, camera);
    const selected = new Set(marks?.vertices?.selected ?? []);
    const selectedSquares: SVGElement[] = [];
    let chosenSquare: SVGElement | null = null;
    for (const [index, [r, z]] of vertices.entries()) {
      const moving = dragged?.kind === "vertex" && dragged.index === index;
      const [x, y] = dragged?.kind === "vertex" && moving ? pixel(...dragged.at) : pixel(r, z);
      const isChosen = (chosen?.kind === "vertex" && chosen.index === index) || moving;
      const isSelected = selected.has(index);
      const square = shape(
        "rect",
        { x: x - half, y: y - half, width: 2 * half, height: 2 * half, "data-vertex": index },
        `np-map-vertex${isSelected ? " np-map-vertex-selected" : ""}${isChosen ? " np-map-mark-chosen" : ""}`,
      );
      if (isChosen) chosenSquare = square;
      else if (isSelected) selectedSquares.push(square);
      else parts.push(square);
    }
    parts.push(...selectedSquares);
    if (chosenSquare !== null) parts.push(chosenSquare);
    if (drawn.box) {
      const [x0, y0, x1, y1] = drawn.box;
      const corner = { x: Math.min(x0, x1), y: Math.min(y0, y1), width: Math.abs(x1 - x0), height: Math.abs(y1 - y0) };
      parts.push(shape("rect", { ...corner, "data-box": "" }, "np-map-box"));
    }
    const ruler = drawn.ruler ?? null;
    if (ruler !== null && ruler.ends.length > 0) {
      const group = shape("g", { "data-ruler": ruler.ends.length }, "np-map-ruler");
      const [first] = ruler.ends;
      const second = ruler.ends[1] ?? ruler.to;
      const [ax, ay] = pixel(...first);
      if (second !== null && second !== undefined) {
        const [bx, by] = pixel(...second);
        const ends = { x1: ax, y1: ay, x2: bx, y2: by };
        const set = ruler.ends.length === 2 ? "" : " np-map-mark-pending";
        group.append(shape("line", ends, "np-map-mark-halo"), shape("line", ends, `np-map-mark${set}`));
        group.append(shape("circle", { cx: bx, cy: by, r: RULER_END_R }, "np-map-ruler-end"));
        if (ruler.text !== null && ruler.ends.length === 2) {
          // The distance stands beside the ruler's middle, above it on the side away from the line.
          const words = text((ax + bx) / 2 + TEXT_GAP_PX, (ay + by) / 2 - TEXT_GAP_PX, ruler.text);
          group.append(words);
        }
      }
      group.append(shape("circle", { cx: ax, cy: ay, r: RULER_END_R }, "np-map-ruler-end"));
      parts.push(group);
    }
    if (pending !== null) {
      const [r, z] = pending.at;
      parts.push(
        ...(pending.mark === "cut" ? line("r", r, "np-map-mark-pending") : probe(r, z, "np-map-mark-pending")),
      );
    }
    // The labels are drawn last, so that no line crosses one.
    for (const { words, id } of cutTexts) {
      const group = shape("g", { "data-cut-label": id }, "np-map-cut-label");
      group.append(words);
      parts.push(group);
    }
    this.marks.replaceChildren(...parts);
    for (const [words, room, height] of wrapped) wrapWithin(words, room, height);
    this.spreadCuts(
      cutTexts,
      wrapped.map(([words]) => words),
      (marks?.probes ?? []).map((each) => pixel(each.r_nm, each.z_nm)),
      plot,
    );
  }

  /** Move each cut's label clear of the probes, of their labels and of the cuts' labels before it, along its cut. */
  private spreadCuts(cuts: CutText[], probeTexts: SVGElement[], probes: [number, number][], plot: Box): void {
    const boxOf = (element: SVGElement): Box => {
      const box = (element as SVGTextElement).getBBox();
      return { left: box.x, top: box.y, width: box.width, height: box.height };
    };
    for (const { words, axis, x } of cuts) {
      if (axis !== "r") continue;
      // Where the label's side has no room for it, it stands on the cut's other side.
      const { left, width } = boxOf(words);
      if (left >= 0 && left + width <= plot.width) continue;
      const leftwards = words.getAttribute("text-anchor") !== "end";
      if (leftwards ? x - TEXT_GAP_PX / 2 < width : x + TEXT_GAP_PX / 2 + width > plot.width) continue;
      words.setAttribute("x", String(x + (leftwards ? -1 : 1) * (TEXT_GAP_PX / 2)));
      words.setAttribute("text-anchor", leftwards ? "end" : "start");
    }
    // The upper of two cuts along r is named first, over its line, so that the lower's name goes under both.
    cuts.sort((a, b) => (a.axis === b.axis ? (a.axis === "z" ? a.y - b.y : 0) : a.axis === "r" ? -1 : 1));
    // The labels move up and down alone: one wider than the plot is held to its width.
    const boxes = cuts.map(({ words }) => {
      const box = boxOf(words);
      const left = Math.max(0, box.left);
      return { ...box, left, width: Math.max(0, Math.min(plot.width, box.left + box.width) - left) };
    });
    const crosses = probes.map(([x, y]) => ({
      left: x - CROSS_PX,
      top: y - CROSS_PX,
      width: 2 * CROSS_PX,
      height: 2 * CROSS_PX,
    }));
    // A label is clear of the cuts along r as well, its own among them.
    const lines = cuts
      .filter(({ axis }) => axis === "z")
      .map(({ y }) => ({ left: 0, top: y - 0.5, width: LABEL_MIN_PX, height: 1 }));
    const tops = spreadTops(boxes, plot, [...probeTexts.map(boxOf), ...crosses, ...lines]);
    cuts.forEach(({ words, axis, y }, k) => {
      const box = boxes[k];
      const shift = tops[k] - box.top;
      if (Math.abs(shift) < 0.5) return;
      words.setAttribute("y", String(Number(words.getAttribute("y")) + shift));
      words.dataset.moved = "true";
      // A label moved along a cut along z still stands beside it; one moved off a cut along r takes a leader.
      if (axis === "r") return;
      const top = box.top + shift;
      if (y >= top - 2 * TEXT_GAP_PX && y <= top + box.height + 2 * TEXT_GAP_PX) return;
      words.parentElement?.append(
        ...leaderTo(box.left + NAME_GAP_PX, y, box.left + NAME_GAP_PX, shift < 0 ? top + box.height : top),
      );
    });
  }
}

// A wrapped text's line height, in its font's ems.
const LINE_EM = 1.2;

/**
 * Break a drawn text into lines no wider than `room`, at its spaces, centred on its first place and kept within
 * `height`: SVG wraps no text of its own. The lines' words, joined, are the text's.
 */
function wrapWithin(element: SVGElement, room: number, height: number): void {
  const words = element.textContent ?? "";
  const width = element instanceof SVGTextElement ? element.getComputedTextLength() : 0;
  // A text not laid out, as in a hidden view, measures 0: it is drawn again when shown.
  if (!(width > room) || words.length === 0) return;
  // Each line is measured as it grows: a count of letters misjudges a line of wide ones.
  const measured = (line: string): number => {
    element.textContent = line;
    return (element as SVGTextElement).getComputedTextLength();
  };
  // A line keeps the space after it, which is drawn within the room too.
  const space = measured("n n") - measured("nn");
  const lines: string[] = [];
  let line = "";
  for (const word of words.split(" ")) {
    const longer = line ? `${line} ${word}` : word;
    if (line && measured(longer) > room - space) {
      lines.push(`${line} `);
      line = word;
    } else line = longer;
  }
  lines.push(line);
  element.textContent = words;
  if (lines.length < 2) return;
  const x = element.getAttribute("x") ?? "0";
  const y = Number(element.getAttribute("y") ?? 0);
  const size = Number.parseFloat(getComputedStyle(element).fontSize) || 12;
  const half = ((lines.length - 1) * LINE_EM * size) / 2;
  const top = Math.max(size / 2, Math.min(height - size / 2 - 2 * half, y - half));
  element.setAttribute("y", String(top));
  element.replaceChildren(
    ...lines.map((each, index) => {
      const span = document.createElementNS(SVG, "tspan");
      span.setAttribute("x", x);
      if (index > 0) span.setAttribute("dy", `${LINE_EM}em`);
      span.textContent = each;
      return span;
    }),
  );
}

/** Whether a computed colour paints anything: not transparent. */
function painted(colour: string): boolean {
  return colour !== "" && colour !== "transparent" && !/^rgba\(.*,\s*0\)$/.test(colour) && !/\/\s*0\)$/.test(colour);
}

/** A table's colours as a gradient over a box: up a tall strip, across a wide one. */
function paintStrip(context: CanvasRenderingContext2D, rows: Uint8Array, box: Box): void {
  const across = box.width > box.height;
  const { left, top, width, height } = box;
  const gradient = across
    ? context.createLinearGradient(left, 0, left + width, 0)
    : context.createLinearGradient(0, top + height, 0, top);
  const n = rows.length / 4;
  for (let k = 0; k < n; k += 1) {
    gradient.addColorStop(n === 1 ? 0 : k / (n - 1), `rgb(${rows[4 * k]}, ${rows[4 * k + 1]}, ${rows[4 * k + 2]})`);
  }
  context.fillStyle = gradient;
  context.fillRect(left, top, width, height);
}

const SIDES = ["Top", "Right", "Bottom", "Left"] as const;

/** Paint the fills and edges of `root` and the HTML elements in it, as laid out, a bar's strip from its table. */
function paintBoxes(
  context: CanvasRenderingContext2D,
  root: HTMLElement,
  origin: DOMRect,
  table: (name: string) => Uint8Array,
): void {
  for (const element of [root, ...root.querySelectorAll<HTMLElement>("*")]) {
    if (!(element instanceof HTMLElement)) continue;
    const style = getComputedStyle(element);
    const rect = element.getBoundingClientRect();
    if (style.visibility === "hidden" || (rect.width === 0 && rect.height === 0)) continue;
    const box = { left: rect.left - origin.left, top: rect.top - origin.top, width: rect.width, height: rect.height };
    context.globalAlpha = Number.parseFloat(style.opacity) || 1;
    const named = element.dataset.table;
    if (element.classList.contains("np-map-bar-strip") && named) paintStrip(context, table(named), box);
    else if (painted(style.backgroundColor)) {
      context.fillStyle = style.backgroundColor;
      context.fillRect(box.left, box.top, box.width, box.height);
    }
    for (const side of SIDES) {
      const width = Number.parseFloat(style.getPropertyValue(`border-${side.toLowerCase()}-width`));
      const colour = style.getPropertyValue(`border-${side.toLowerCase()}-color`);
      if (!(width > 0) || style.getPropertyValue(`border-${side.toLowerCase()}-style`) === "none") continue;
      if (!painted(colour)) continue;
      context.fillStyle = colour;
      const { left, top, width: w, height: h } = box;
      if (side === "Top") context.fillRect(left, top, w, width);
      else if (side === "Bottom") context.fillRect(left, top + h - width, w, width);
      else if (side === "Left") context.fillRect(left, top, width, h);
      else context.fillRect(left + w - width, top, width, h);
    }
  }
  context.globalAlpha = 1;
}

/** Paint the SVG overlay's shapes, as drawn: their fills, then their strokes. */
function paintShapes(context: CanvasRenderingContext2D, svg: SVGSVGElement, origin: DOMRect): void {
  const box = svg.getBoundingClientRect();
  context.save();
  context.translate(box.left - origin.left, box.top - origin.top);
  const number = (element: Element, name: string): number => Number(element.getAttribute(name) ?? 0);
  for (const element of svg.querySelectorAll("circle, line, rect, polygon, polyline")) {
    const style = getComputedStyle(element);
    if (style.visibility === "hidden" || style.display === "none") continue;
    const path = new Path2D();
    const tag = element.tagName.toLowerCase();
    if (tag === "circle") path.arc(number(element, "cx"), number(element, "cy"), number(element, "r"), 0, 2 * Math.PI);
    else if (tag === "line") {
      path.moveTo(number(element, "x1"), number(element, "y1"));
      path.lineTo(number(element, "x2"), number(element, "y2"));
    } else if (tag === "rect") {
      path.rect(number(element, "x"), number(element, "y"), number(element, "width"), number(element, "height"));
    } else {
      const points = (element.getAttribute("points") ?? "")
        .trim()
        .split(/\s+/)
        .map((pair) => pair.split(",").map(Number));
      for (const [k, [x, y]] of points.entries()) {
        if (k === 0) path.moveTo(x, y);
        else path.lineTo(x, y);
      }
      if (tag === "polygon") path.closePath();
    }
    context.globalAlpha = Number.parseFloat(style.opacity) || 1;
    if (style.fill !== "none" && painted(style.fill) && tag !== "line") {
      context.fillStyle = style.fill;
      context.fill(path);
    }
    const width = Number.parseFloat(style.strokeWidth);
    if (style.stroke !== "none" && painted(style.stroke) && width > 0) {
      context.strokeStyle = style.stroke;
      context.lineWidth = width;
      context.lineJoin = (style.strokeLinejoin as CanvasLineJoin) || "miter";
      const dashes = style.strokeDasharray;
      context.setLineDash(dashes && dashes !== "none" ? dashes.split(/[\s,]+/).map(Number.parseFloat) : []);
      context.stroke(path);
    }
  }
  context.setLineDash([]);
  context.globalAlpha = 1;
  context.restore();
}

/**
 * Paint every text in `root` where the page laid it out, a word at a time at its own box, so that a wrapped line
 * stays wrapped: each in its colour or fill, over its halo or stroke. The titles of the z axis and of an upright bar
 * are turned.
 */
function paintTexts(context: CanvasRenderingContext2D, root: Element, origin: DOMRect): void {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  for (let node = walker.nextNode(); node !== null; node = walker.nextNode()) {
    const parent = node.parentElement;
    const text = node.textContent ?? "";
    if (parent === null || text.trim() === "") continue;
    const style = getComputedStyle(parent);
    if (style.visibility === "hidden") continue;
    context.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
    context.textBaseline = "middle";
    context.textAlign = "left";
    const svg = parent instanceof SVGElement;
    const fill = svg ? style.fill : style.color;
    const stroke = svg ? style.stroke : style.webkitTextStrokeColor;
    const strokeWidth = Number.parseFloat(svg ? style.strokeWidth : style.webkitTextStrokeWidth) || 0;
    const turned = parent.closest(".np-map-axis-title-z, .np-map-bar-upright > .np-map-bar-title") !== null;
    const word = (start: number, end: number): void => {
      range.setStart(node, start);
      range.setEnd(node, end);
      const rects = range.getClientRects();
      if (rects.length === 0) return;
      // A word broken over two lines is drawn a letter at a time.
      if (rects.length > 1 && end - start > 1) {
        for (let k = start; k < end; k += 1) word(k, k + 1);
        return;
      }
      const rect = rects[0];
      if (turned) {
        context.save();
        context.translate(rect.left - origin.left + rect.width / 2, rect.top - origin.top + rect.height / 2);
        context.rotate(-Math.PI / 2);
        context.textAlign = "center";
        context.fillStyle = fill;
        context.fillText(text.slice(start, end), 0, 0);
        context.restore();
        return;
      }
      const [x, y] = [rect.left - origin.left, rect.top - origin.top + rect.height / 2];
      const words = text.slice(start, end);
      if (stroke !== "none" && painted(stroke) && strokeWidth > 0) {
        context.strokeStyle = stroke;
        context.lineWidth = strokeWidth;
        context.lineJoin = "round";
        context.strokeText(words, x, y);
      }
      context.fillStyle = fill;
      context.fillText(words, x, y);
    };
    for (const match of text.matchAll(/\S+/g)) word(match.index, match.index + match[0].length);
  }
}
