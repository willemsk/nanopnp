// The words, the colours and the numbers of the map (D3 to D7): its roles' lines, the colour maps and the scales that a
// bar offers, its keys and its modes in words, a position and a number as text and back, and the map's source.

import type { Marks, PickAnswer } from "../../../src/scenes";
import type { Parameters, ViewContext, WorkbenchApi } from "../../../src/workbench-api";
import { Source } from "../source";
import type { Colour, Look } from "./draw";
import type { Bar, Layer } from "./scene";

// How often in a row a map is laid out again for the size of its key and its bars.
export const MOST_REFITS = 3;

// Two radii that run along the outline are told from it and from each other by their dashes too, since at one contrast
// from the ground no two colours stand apart in lightness (WCAG 2.2 1.4.1): a dash and its gap, in CSS pixels.
const DASHES: Record<string, [number, number]> = { probe: [6, 4], lumen: [2, 8 / 3] };

// A role's line: its token and its width in CSS pixels, as the Conditions view drew them.
const ROLES: Record<string, [string, number]> = {
  contour: ["--accent", 2],
  pore: ["--canvas-plot-ink", 1.5],
  membrane: ["--muted", 1.5],
  exclusion: ["--changed", 1.5],
  reservoir: ["--muted", 1],
  probe: ["--warn", 1.5],
  lumen: ["--ok", 1.5],
  original: ["--muted", 1.5],
  picked: ["--accent", 3],
  domain: ["--canvas-plot-ink", 1],
  boundary: ["--canvas-plot-ink", 2.5],
  worst: ["--warn", 1.5],
  plane: ["--muted", 1.5],
  outline: ["--canvas-plot-ink", 1],
  edited: ["--accent", 2],
  mesh: ["--muted", 0.5],
  cut: ["--canvas-plot-ink", 1.5],
  isolevel: ["--canvas-plot-isolevel", 1.5],
};

// The contrast at which a line stands from its casing: one of the two then holds the root of it, 3:1, on any colour of
// any map (WB-24; WCAG 2.2 1.4.11). A cased line is a whole pixel wide wherever it falls, as a contour is.
const CASED_CONTRAST = 9;
const LEAST_CASED_PX = 2;

/** The relative luminance of a colour, as WCAG 2.2 defines it. */
function luminance(colour: Colour): number {
  const [r, g, b] = colour.map((share) => (share <= 0.04045 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

/** The colour, moved no further towards the ink than it takes to stand 9:1 from the ground; the ink where none does. */
function legible(colour: Colour, look: Pick<Look, "ink" | "background">): Colour {
  const ground = luminance(look.background);
  // In the bytes in which it is drawn, so that no rounding brings it under.
  for (let step = 0; step < 255; step += 1) {
    const mixed = colour.map(
      (channel, k) => Math.round(255 * (channel + (step / 255) * (look.ink[k] - channel))) / 255,
    ) as Colour;
    const [low, high] = [luminance(mixed), ground].sort((one, other) => one - other);
    if ((high + 0.05) / (low + 0.05) >= CASED_CONTRAST) return mixed;
  }
  return look.ink;
}

/** How long a line stands in the key, in CSS pixels, which its dashes fill. */
export const KEY_LINE_PX = 16;

/** A line's dash and its gap in CSS pixels, on the map and in the key; null for a whole line. */
export const dashOf = (layer: Extract<Layer, { kind: "lines" }>): [number, number] | null =>
  layer.cased ? (DASHES[layer.role] ?? null) : null;

/** A line's colour and its width in CSS pixels, on the map and in the key: its own or its role's, or legible if cased. */
export function lineOf(layer: Extract<Layer, { kind: "lines" }>, look: Look): { colour: Colour; width: number } {
  const { colour: roleColour, width } = look.role(layer.role);
  const colour = layer.colour ? look.parse(layer.colour) : roleColour;
  return layer.cased ? { colour: legible(colour, look), width: Math.max(LEAST_CASED_PX, width) } : { colour, width };
}

/** The colour maps a bar offers, the scene's own first. */
export const PALETTES: { value: string; label: string }[] = [
  { value: "", label: "Map default" },
  { value: "viridis", label: "Viridis" },
  { value: "cividis", label: "Cividis" },
  { value: "diverging", label: "Diverging" },
  { value: "diverging_r", label: "Diverging, reversed" },
  { value: "magma", label: "Magma" },
];

/** The scales a bar offers. */
export const SCALES: { value: BarKept["scale"] & string; label: string }[] = [
  { value: "linear", label: "Linear" },
  { value: "log", label: "Log" },
  { value: "symlog", label: "Symmetric log" },
];

/** A saved picture is drawn at this many times the view's CSS pixels. */
export const PICTURE_SCALE = 2;

export const HIT_CUT_PX = 6;
export const HIT_LINE_PX = 6;
export const HIT_PROBE_PX = 8;
// An arrow moves a mark by 0.01 nm, with Shift by 0.1 nm: the writes keep 0.01 nm.
export const FINE_NM = 0.01;
export const COARSE_NM = 0.1;
// The margin, in CSS pixels, around what a handle brought into view is framed with.
export const BRING_MARGIN_PX = 24;
export const PAN_SHARE = 0.1;
export const SCALE_LIMITS = [1e-3, 1e7];
// How long a pan or a zoom by the pointer rests, in ms, before a slow map is drawn again.
export const REST_MS = 150;
/** Whether a pick's answer names a field to show. */
export const isPickAnswer = (answer: unknown): answer is PickAnswer =>
  typeof answer === "object" &&
  answer !== null &&
  typeof (answer as PickAnswer).item === "string" &&
  typeof (answer as PickAnswer).field === "string";

/** The map's keys in words, those its marks' writes take alone. */
export function hintOf(writes: Marks["writes"]): string {
  const placing =
    writes.probe && writes.cut
      ? "P places a probe, C a cut"
      : writes.probe
        ? "P places a probe"
        : writes.cut
          ? "C places a cut"
          : "";
  const moving = Boolean(writes.cut || writes.vertex || writes.handle);
  const choosing =
    moving && writes.pick
      ? "[ and ] choose a mark to move or a line or region to select"
      : moving
        ? "[ and ] choose a mark to move"
        : writes.pick
          ? "[ and ] choose a line or a region, Enter selects it"
          : "";
  const editing =
    writes.insert && writes.remove
      ? "Insert adds a vertex after the chosen one, Delete removes it"
      : writes.insert
        ? "Insert adds a vertex after the chosen one"
        : writes.remove
          ? "Delete removes the chosen vertex"
          : "";
  const selecting = writes.select
    ? "Shift with [ or ], or with a click, selects a range of vertices. Shift with a drag selects those in a box"
    : "";
  const marks = [placing, choosing, moving ? "M moves the chosen mark to the next click" : "", editing, selecting]
    .filter(Boolean)
    .join(". ");
  return `Arrows pan, + and − zoom, 0 fits, R measures.${marks ? ` ${marks}.` : ""}`;
}

/** The keys the map takes, for `aria-keyshortcuts`, those its marks' writes take alone. */
export function keysOf(writes: Marks["writes"]): string {
  const keys = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "+", "-", "0"];
  if (writes.probe) keys.push("P");
  if (writes.cut) keys.push("C");
  keys.push("R");
  if (writes.cut || writes.vertex || writes.handle) keys.push("M");
  if (writes.probe || writes.cut || writes.pick) keys.push("Enter");
  keys.push("Escape");
  if (writes.cut || writes.vertex || writes.handle || writes.pick) keys.push("[", "]");
  if (writes.select) keys.push("Shift+[", "Shift+]");
  if (writes.insert) keys.push("Insert");
  if (writes.remove) keys.push("Delete");
  return keys.join(" ");
}
// What a click and a drag do with each of the strip's modes; with none pressed, a drag on the plane
// pans and one on a mark moves it, and a click picks.
export const SAID: Record<Tool, string> = {
  select: "A drag pans or moves a mark. A click selects.",
  pan: "A drag moves the map. A click centres it there.",
  probe: "A click places a probe.",
  cut: "A click places a cut along z.",
  ruler: "The first click sets one end of the ruler, the second sets the other.",
  move: "A click moves the chosen mark there.",
};

/** The strip's mode: none pressed, the pan's, the probe's, the cut's, the ruler's or the move's. */
export type Tool = "select" | "pan" | "probe" | "cut" | "ruler" | "move";

/** The texts `views/ruler` answers for a ruler's ends. */
export interface Measured {
  dr: string;
  dz: string;
  distance: string;
}

/** The read that measures a ruler: the shared views' own. */
export const RULER_READ = "views/ruler";

/** A position written to 0.01 nm, as the writes keep it. */
export const hundredths = (value: number): number => Math.round(value * 100) / 100;

/** A number box's text as a plain number, in the field's unit; a box left empty or holding no number is refused. */
export function plainNumber(value: unknown): number {
  if (typeof value === "number") return value;
  const number = typeof value === "string" && value.trim() !== "" ? Number(value) : Number.NaN;
  if (!Number.isFinite(number)) throw new Error("Write a number, as 2.5 or 1e-3.");
  return number;
}
export const nm = (value: number): string => `${hundredths(value).toFixed(2).replace("-", "−")} nm`;

/**
 * An end of a bar as its box shows it: the number its text on the bar shows, in the user's figures, so that the box
 * and the bar read alike; the end's value where the text reads as no number close to it.
 */
export function endShown(value: number, text: string): number {
  const read = shownValue(text);
  const near = Number.isFinite(read) && Math.abs(read - value) <= 1e-2 * Math.max(Math.abs(value), 1e-300);
  return near ? read : value;
}
const RAISED = "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079";
/** A number as the workbench writes it, `−4.165 × 10⁹` or `10⁻³` with its power raised, or `2.5`; NaN where none. */
function shownValue(text: string): number {
  const plain = text.replace(/\u2212/g, "-");
  const power = /(?:(-?[0-9.]+)\s*\u00d7\s*)?10(\u207b?)([\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)/.exec(plain);
  if (power === null) return Number(plain.replace(/[^0-9eE+\-.]/g, ""));
  const exponent = [...power[3]].map((digit) => RAISED.indexOf(digit)).join("");
  return Number(`${power[1] ?? "1"}e${power[2] ? "-" : ""}${exponent}`);
}
/** A CSS colour, `#rgb`, `#rrggbb` or `rgb()`, as channels in [0, 1]; black where it is none. */
function parseColour(text: string): Colour {
  const value = text.trim();
  const hex = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(value);
  if (hex) {
    const digits = hex[1].length === 3 ? [...hex[1]].map((d) => d + d).join("") : hex[1];
    return [0, 2, 4].map((k) => Number.parseInt(digits.slice(k, k + 2), 16) / 255) as Colour;
  }
  const rgb = /^rgba?\(([^)]+)\)$/i.exec(value);
  if (rgb) {
    const parts = rgb[1]
      .split(/[\s,/]+/)
      .filter(Boolean)
      .slice(0, 3)
      .map(Number);
    if (parts.length === 3 && parts.every(Number.isFinite)) return parts.map((p) => p / 255) as Colour;
  }
  return [0, 0, 0];
}

/** The theme's look, read from the tokens on `element`. */
export function lookOf(element: HTMLElement, theme: "light" | "dark"): Look {
  const style = getComputedStyle(element);
  const token = (name: string): Colour => parseColour(style.getPropertyValue(name) || "#000000");
  const ink = token("--canvas-plot-ink");
  return {
    theme,
    background: token("--canvas-plot"),
    ink,
    role(role) {
      const [name, width] = ROLES[role] ?? ["--canvas-plot-ink", 1.5];
      return { colour: token(name), width };
    },
    parse: parseColour,
  };
}

/** Whether a point lies inside rings filled even-odd. */
export function within(rings: Float32Array[], r: number, z: number): boolean {
  let inside = false;
  for (const ring of rings) {
    const n = ring.length / 2;
    for (let i = 0, j = n - 1; i < n; j = i, i += 1) {
      const [ri, zi, rj, zj] = [ring[2 * i], ring[2 * i + 1], ring[2 * j], ring[2 * j + 1]];
      if (zi > z !== zj > z && r < ((rj - ri) * (z - zi)) / (zj - zi) + ri) inside = !inside;
    }
  }
  return inside;
}

/** The distance in pixels from a point to a segment. */
export function toSegment(x: number, y: number, ax: number, ay: number, bx: number, by: number): number {
  const [dx, dy] = [bx - ax, by - ay];
  const length = dx * dx + dy * dy;
  const t = length > 0 ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / length)) : 0;
  return Math.hypot(x - (ax + t * dx), y - (ay + t * dy));
}

/** A bar's colours as the user set them: each the scene's own where absent. */
export interface BarKept {
  palette?: string;
  scale?: "linear" | "log" | "symlog";
  low?: number;
  high?: number;
  width?: number;
  /** The unit the bar read in when its range or its linear width was typed. */
  unit?: string;
}

/** The map's kept settings in the tab: each layer's shown state, each bar's colours, and whether it is linked. */
export interface Kept {
  layers?: Record<string, boolean>;
  bars?: Record<string, BarKept>;
  linked?: boolean;
}

/** The scale a bar is drawn on: the one chosen, unless the bar as now drawn does not offer it. */
export function scaleOf(own: BarKept, bar: Bar): Bar["scale"] {
  return own.scale !== undefined && bar.scales.includes(own.scale) ? own.scale : bar.scale;
}

/** What a saved picture is drawn on and in, over whatever the theme's canvas is. */
const SAVED_CANVAS = { "--canvas-plot": "#ffffff", "--canvas-plot-ink": "#1a1917" };

/**
 * Run `look` with the page in its shipped light theme on a white canvas, and give the theme back before anything
 * is painted. A user's theme is set aside too, whose dark colours would be pale on white.
 */
export function inLight<T>(look: () => T): T {
  const page = document.documentElement;
  const { theme, userTheme } = page.dataset;
  const before = Object.keys(SAVED_CANVAS).map((name) => [name, page.style.getPropertyValue(name)]);
  page.dataset.theme = "light";
  delete page.dataset.userTheme;
  for (const [name, value] of Object.entries(SAVED_CANVAS)) page.style.setProperty(name, value);
  try {
    return look();
  } finally {
    if (theme === undefined) delete page.dataset.theme;
    else page.dataset.theme = theme;
    if (userTheme !== undefined) page.dataset.userTheme = userTheme;
    for (const [name, value] of before) page.style.setProperty(name, value);
  }
}

/** The look of `element` with every role's colour read now, so that it holds once the theme is given back. */
export function frozenLook(element: HTMLElement, theme: "light" | "dark"): Look {
  const live = lookOf(element, theme);
  const roles = new Map(Object.keys(ROLES).map((role) => [role, live.role(role)]));
  const other = live.role("");
  return { ...live, role: (role) => roles.get(role) ?? other };
}

export const css = (colour: Colour): string => `rgb(${colour.map((channel) => Math.round(channel * 255)).join(", ")})`;

/** A map's source: its subject's read, with the colour map and range the user set over it. */
export class MapSource extends Source<"arrays"> {
  constructor(
    workbench: WorkbenchApi,
    context: ViewContext,
    draw: ConstructorParameters<typeof Source<"arrays">>[3],
    private readonly over: () => Parameters,
  ) {
    super(workbench, context, "arrays", draw);
  }

  override read(extra: Parameters = {}): Promise<void> {
    return super.read({ ...this.over(), ...extra });
  }
}
