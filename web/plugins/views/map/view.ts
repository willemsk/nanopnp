// The map of the (r, z) plane (D3 to D7): it reads its scene from its
// subject's source, draws it on one WebGL canvas, and draws its axes, bars, points, labels and marks
// over it. The canvas is kept while the view is moved, hidden and shown again, unless the drawing rested. The
// marks are the opener's: a light read lists them, a named write moves one, and the view draws what it
// reads back. A dragged cut tells the plugin where it is as it moves (D6).

import type { Hovered, Marks, MarkTool, MarkWrites, PickAnswer, Place } from "../../../src/scenes";
import type { Field, Form, Parameters, ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { isPinned, moved, pin, unpin } from "../cameras";
import {
  choosers,
  commandTools,
  fileName,
  frame,
  nextButton,
  nextHeld,
  readout,
  type StripTool,
  saveFile,
  strip,
} from "../chrome";
import { moving } from "../marks";
import { NUMBERS, Source, sourceOf } from "../source";
import { inWords, reasonOf } from "../words";
import { type Camera, type Colour, Drawing, type Look } from "./draw";
import { Furniture } from "./furniture";
import { gestures, type Hit, type KeyAction, keyAction, ZOOM_STEP } from "./gestures";
import {
  type Chosen,
  cutPlaces,
  handleOf,
  type Layout,
  layout,
  type MarksDrawn,
  toPixel,
  toPlane,
  UNMEASURED,
  VERTEX_REACH_PX,
  vertexHalf,
} from "./layout";
import { type Bar, type MapScene, sceneOf } from "./scene";

// How often in a row a map is laid out again for the size of its key and its bars.
const MOST_REFITS = 3;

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

/** The colour maps a bar offers, the scene's own first. */
const PALETTES: { value: string; label: string }[] = [
  { value: "", label: "The map's own" },
  { value: "viridis", label: "Viridis" },
  { value: "cividis", label: "Cividis" },
  { value: "diverging", label: "Diverging" },
  { value: "diverging_r", label: "Diverging, reversed" },
  { value: "magma", label: "Magma" },
];

/** The scales a bar offers. */
const SCALES: { value: BarKept["scale"] & string; label: string }[] = [
  { value: "linear", label: "Linear" },
  { value: "log", label: "Log" },
  { value: "symlog", label: "Symmetric log" },
];

/** A saved picture is drawn at this many times the view's CSS pixels. */
const PICTURE_SCALE = 2;

const HIT_CUT_PX = 6;
const HIT_LINE_PX = 6;
const HIT_PROBE_PX = 8;
// An arrow moves a mark by 0.01 nm, with Shift by 0.1 nm: the writes keep 0.01 nm.
const FINE_NM = 0.01;
const COARSE_NM = 0.1;
// The margin, in CSS pixels, around what a handle brought into view is framed with.
const BRING_MARGIN_PX = 24;
const PAN_SHARE = 0.1;
const SCALE_LIMITS = [1e-3, 1e7];
// How long a pan or a zoom by the pointer rests, in ms, before a slow map is drawn again.
const REST_MS = 150;
/** Whether a pick's answer names a field to show. */
const isPickAnswer = (answer: unknown): answer is PickAnswer =>
  typeof answer === "object" &&
  answer !== null &&
  typeof (answer as PickAnswer).item === "string" &&
  typeof (answer as PickAnswer).field === "string";

/** The map's keys in words, those its marks' writes take alone. */
function hintOf(writes: Marks["writes"]): string {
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
      ? "[ and ] choose a mark to move or a line or region to pick"
      : moving
        ? "[ and ] choose a mark to move"
        : writes.pick
          ? "[ and ] choose a line or a region, Enter picks it"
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
    ? "Shift with [ and ] or a click on a vertex selects a run, Shift and a drag a box of them"
    : "";
  const marks = [placing, choosing, moving ? "M moves the chosen mark to the next click" : "", editing, selecting]
    .filter(Boolean)
    .join("; ");
  return `Arrows pan, + and − zoom, 0 fits, R measures.${marks ? ` ${marks}.` : ""}`;
}

/** The keys the map takes, for `aria-keyshortcuts`, those its marks' writes take alone. */
function keysOf(writes: Marks["writes"]): string {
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
const SAID: Record<Tool, string> = {
  select: "A drag pans or moves a mark. A click picks.",
  pan: "A drag moves the map. A click centres it there.",
  probe: "A click places a probe.",
  cut: "A click places a cut along z.",
  ruler: "A click sets the ruler's first end, the next its second.",
  move: "A click moves the chosen mark there.",
};

/** The strip's mode: none pressed, the pan's, the probe's, the cut's, the ruler's or the move's. */
type Tool = "select" | "pan" | "probe" | "cut" | "ruler" | "move";

/** The texts `views/ruler` answers for a ruler's ends. */
interface Measured {
  dr: string;
  dz: string;
  distance: string;
}

/** The read that measures a ruler: the shared views' own. */
const RULER_READ = "views/ruler";

/** A position written to 0.01 nm, as the writes keep it. */
const hundredths = (value: number): number => Math.round(value * 100) / 100;

/** A number box's text as a plain number, in the field's unit; a box left empty or holding no number is refused. */
function plainNumber(value: unknown): number {
  if (typeof value === "number") return value;
  const number = typeof value === "string" && value.trim() !== "" ? Number(value) : Number.NaN;
  if (!Number.isFinite(number)) throw new Error("Write a number, as 2.5 or 1e-3.");
  return number;
}
const nm = (value: number): string => `${hundredths(value).toFixed(2).replace("-", "−")} nm`;

/** A CSS colour, `#rgb`, `#rrggbb` or `rgb()`, as channels in [0, 1]; black where it is none. */

/**
 * An end of a bar as its box shows it: the number its text on the bar shows, in the user's figures, so that the box
 * and the bar read alike; the end's value where the text reads as no number close to it.
 */
function endShown(value: number, text: string): number {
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
export function parseColour(text: string): Colour {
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
function within(rings: Float32Array[], r: number, z: number): boolean {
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
function toSegment(x: number, y: number, ax: number, ay: number, bx: number, by: number): number {
  const [dx, dy] = [bx - ax, by - ay];
  const length = dx * dx + dy * dy;
  const t = length > 0 ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / length)) : 0;
  return Math.hypot(x - (ax + t * dx), y - (ay + t * dy));
}

/** A bar's colours as the user set them: each the scene's own where absent. */
interface BarKept {
  palette?: string;
  scale?: "linear" | "log" | "symlog";
  low?: number;
  high?: number;
  width?: number;
  /** The unit the bar read in when its range or its linear width was typed. */
  unit?: string;
}

/** The map's kept settings in the tab: each layer's shown state, each bar's colours, and whether it is linked. */
interface Kept {
  layers?: Record<string, boolean>;
  bars?: Record<string, BarKept>;
  linked?: boolean;
}

/** The scale a bar is drawn on: the one chosen, unless the bar as now drawn does not offer it. */
function scaleOf(own: BarKept, bar: Bar): Bar["scale"] {
  return own.scale !== undefined && bar.scales.includes(own.scale) ? own.scale : bar.scale;
}

/** Run `look` with the page in its light theme, and give the theme back before anything is painted. */
function inLight<T>(look: () => T): T {
  const page = document.documentElement;
  const before = page.dataset.theme;
  page.dataset.theme = "light";
  try {
    return look();
  } finally {
    if (before === undefined) delete page.dataset.theme;
    else page.dataset.theme = before;
  }
}

/** The look of `element` with every role's colour read now, so that it holds once the theme is given back. */
function frozenLook(element: HTMLElement, theme: "light" | "dark"): Look {
  const live = lookOf(element, theme);
  const roles = new Map(Object.keys(ROLES).map((role) => [role, live.role(role)]));
  const other = live.role("");
  return { ...live, role: (role) => roles.get(role) ?? other };
}

const css = (colour: Colour): string => `rgb(${colour.map((channel) => Math.round(channel * 255)).join(", ")})`;

/** A map's source: its subject's read, with the colour map and range the user set over it. */
class MapSource extends Source<"arrays"> {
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

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, top, bottom, stale } = frame(element, "map");
  const line = readout();
  bottom.append(line.element);
  const chooser = choosers((name, values) => workbench.server.write(name, values), line.set, reasonOf);
  const root = document.createElement("div");
  root.className = "np-map";
  root.tabIndex = 0;
  root.setAttribute("role", "application");
  root.setAttribute("aria-roledescription", "map");
  root.setAttribute("aria-label", "Map of the (r, z) plane");
  root.setAttribute("aria-keyshortcuts", keysOf({}));
  const plot = document.createElement("div");
  plot.className = "np-map-plot";
  root.append(plot);
  body.append(root);
  const drawing = new Drawing(plot, {
    redraw: () => schedule(),
    failed: (error) => workbench.views.refused(context.id, error === null ? null : reasonOf(error)),
  });
  const furniture = new Furniture(root);
  // A scene with no layer says why where the drawing would stand, and its tools are disabled.
  const empty = document.createElement("div");
  empty.className = "np-map-empty";
  empty.hidden = true;
  const emptySaid = document.createElement("p");
  empty.append(emptySaid);
  // The button that leads to what is missing, under that note or, over a drawing, under the column's first.
  const onward = (): HTMLButtonElement | null =>
    nextButton((id, args) => workbench.commands.execute(id, args), line.set, scene?.head.next);
  root.append(empty);
  let blank = false;

  const keptKey = `map:${context.id}`;
  const kept: Kept = structuredClone((workbench.state.get(keptKey) as Kept | undefined) ?? {});
  const keep = (): void => workbench.state.set(keptKey, kept);
  const { parameters: own } = sourceOf(context.subject);

  let scene: MapScene | null = null;
  let look = lookOf(root, workbench.state.theme());
  let camera: Camera | null = null;
  // Whether the camera is still the window's fit, which a resize fits again.
  let fitted = true;
  // The window of the place *Zoom to* chose, while the camera is still its fit: a resize, as the readout's line
  // saying it, fits it again.
  let zoomed: [number, number, number, number] | null = null;
  let at: Layout = layout(0, 0, null, [1, 1]);
  let frameAsked = 0;
  let disposed = false;

  // The marks: the server's, and what the keys and the pointer are doing with them.
  let marks: Marks | null = null;
  let marksAsked = 0;
  let marksListening: { key: string; stop: (() => void)[] } = { key: "", stop: [] };
  let tool: Tool = "select";
  let pending: MarksDrawn["pending"] = null;
  let chosen: Chosen | null = null;
  let dragged: MarksDrawn["dragged"] = null;
  // A mark held under the pointer: each pixel keeps its point through a resize till the release, so that the
  // readout growing as the press chooses the mark neither fits the map again nor moves the mark from under it.
  let holding = false;
  // The pointer is over the plot: the readout below it changes height as it reads out, and the map must
  // not move under the pointer for that.
  let hovering = false;
  // While a vertex is dragged, and until the scene is read again after its write, the marks draw the
  // outline's edges and the scene's layer that draws it is hidden.
  let reshaping: { layer: string | null; settling: boolean } | null = null;
  // How many scenes the map has drawn: a scene drawn after a corner's write began holds the corner.
  let sceneDraws = 0;
  // Where the arrows have moved the chosen mark to: each step is written from here.
  let target: { chosen: Chosen; at: [number, number] } | null = null;
  // A probe or a cut just written, said in the readout once the marks read back hold it.
  let placed: { mark: "probe" | "cut"; at: [number, number] } | null = null;
  // The box a Shift and a drag is drawing, its first corner and the pointer in pixels of the plot.
  let box: [number, number, number, number] | null = null;
  // A pick just written, said in the readout once the scene read back draws it (WCAG 2.2 4.1.3).
  let pickSaid = false;
  let writing: Promise<unknown> = Promise.resolve();
  // The ruler: its ends, the point its second end follows while it is set, and the server's texts once it has
  // measured them. The page's alone: nothing is written.
  let ruler: { ends: [number, number][]; to: [number, number] | null; texts: Measured | null } | null = null;
  let rulerAsked = 0;
  // The value under the pointer, as the scene's `values` read last answered it: one read in flight, the newest point
  // waiting.
  let hovered: { r_nm: number; z_nm: number; value: number | null; text: string } | null = null;
  let hoverInFlight = false;
  let hoverWaiting: [number, number] | null = null;
  // What stands beside the plot, as last measured, and how often in a row it was measured anew: a title that wraps in
  // one layout alone would lay the map out for ever.
  let content = UNMEASURED;
  let refits = 0;
  // A scene, a layer or a theme may bring other content: it is measured anew, from the first guess where nothing stood
  // beside the plot, for which no room is kept to measure it in.
  const remeasure = (): void => {
    refits = 0;
    if (content.bars <= 0 && content.key <= 0) content = UNMEASURED;
  };

  const shown = (id: string): boolean =>
    kept.layers?.[id] ?? scene?.head.layers.find((each) => each.id === id)?.shown ?? true;

  const hasColumn = (found: MapScene): boolean =>
    found.head.layers.some(
      (layer) =>
        ((layer.kind === "surface" || layer.kind === "grid") && Boolean(layer.bar)) ||
        (layer.kind === "cells" && (Boolean(layer.bar) || Boolean(layer.legend?.length))) ||
        (layer.kind === "lines" && Boolean(layer.keyed)) ||
        (layer.kind === "regions" && Boolean(layer.fill)),
    ) || found.head.notes.length > (found.head.layers.length === 0 ? 1 : 0);

  // The camera that fits a window, `[r_low, r_high, z_low, z_high]` in nm, to the plot; null before it is laid out.
  const framing = ([r0, r1, z0, z1]: [number, number, number, number]): Camera | null => {
    if (at.plot.width <= 0 || at.plot.height <= 0) return null;
    const scale = Math.min(at.plot.width / Math.max(r1 - r0, 1e-9), at.plot.height / Math.max(z1 - z0, 1e-9));
    // A window on one side of the axis starts at its left edge, the plot's spare width to its right: the space at
    // r < 0 holds nothing.
    const r = r0 >= 0 ? r0 + at.plot.width / (2 * scale) : (r0 + r1) / 2;
    return { centre: [r, (z0 + z1) / 2], scale };
  };
  const fit = (): void => {
    const framed = scene === null ? null : framing(scene.head.window_nm);
    if (framed === null) return;
    camera = framed;
    fitted = true;
    zoomed = null;
  };

  const place = (): void => {
    const { width, height } = root.getBoundingClientRect();
    const before = at.plot;
    const [r0, r1, z0, z1] = scene?.head.window_nm ?? [0, 1, 0, 1];
    at = layout(width, height, scene !== null && hasColumn(scene) ? content : null, [r1 - r0, z1 - z0]);
    Furniture.place(plot, at.plot);
    // The note of a scene with no layer stands in the plot's frame, clear of the axes and the column.
    Furniture.place(empty, at.plot);
    drawing.resize(at.plot.width, at.plot.height);
    if ((holding || hovering) && camera !== null) {
      // The plot keeps its top left corner as it resizes: each pixel keeps its point, so the held mark stays
      // under the pointer rather than moving by half the readout's new line.
      const { centre, scale } = camera;
      camera = {
        centre: [
          centre[0] + (at.plot.width - before.width) / (2 * scale),
          centre[1] + (before.height - at.plot.height) / (2 * scale),
        ],
        scale,
      };
    } else if (fitted || camera === null) fit();
    else if (zoomed !== null) camera = framing(zoomed) ?? camera;
  };

  const drawMarks = (): void => {
    // *Move* takes a chosen mark: with none, it is disabled and its mode left.
    const movable = chosen !== null && chosen.kind !== "pick";
    tools?.able("move", movable);
    if (!movable && tool === "move") {
      tool = "select";
      tools?.set("move", false);
    }
    if (camera === null) return;
    const outline = reshaping !== null && (reshaping.layer === null || shown(reshaping.layer));
    const drawnRuler =
      ruler === null
        ? null
        : {
            ends: ruler.ends,
            to: pending?.mark === "ruler" ? pending.at : ruler.to,
            text: ruler.texts?.distance ?? null,
          };
    furniture.drawMarks({ marks, pending, chosen, dragged, outline, ruler: drawnRuler, box }, camera, at.plot);
  };

  // The column and the key fit their content: once drawn, a content of another size lays the map out again.
  const fitColumn = (): void => {
    const { width, height } = root.getBoundingClientRect();
    const found = furniture.measure(width, height);
    if (found === null) return;
    const moved = (["bars", "key", "foot"] as const).some((part) => !(Math.abs(found[part] - content[part]) < 1));
    refits = moved ? refits + 1 : 0;
    if (!moved || refits > MOST_REFITS) return;
    content = found;
    place();
    schedule();
  };

  // While a pointer pans or zooms a map whose drawing is slow, each frame moves the last drawing and
  // the furniture follows; the map is drawn again once the gesture rests.
  let gesturing = false;
  let resting = 0;
  const render = (): void => {
    frameAsked = 0;
    if (scene === null || camera === null) return;
    if (gesturing && drawing.slow() && drawing.shift(camera)) {
      furniture.draw(scene, look, at, camera, shown);
      drawMarks();
      return;
    }
    drawing.look(camera);
    if (!drawing.render()) return;
    furniture.draw(scene, look, at, camera, shown);
    drawMarks();
    // A pan or a zoom changes neither the bars' texts nor the key: they are measured once it rests.
    if (!gesturing) fitColumn();
    workbench.drawn(context.id);
  };

  const schedule = (): void => {
    if (frameAsked === 0) frameAsked = requestAnimationFrame(render);
  };

  const gestured = (): void => {
    gesturing = true;
    window.clearTimeout(resting);
    resting = window.setTimeout(() => {
      gesturing = false;
      schedule();
    }, REST_MS);
  };

  // The strip: the probe's and the cut's tools where the marks take them, and the fit.
  let stripKey = "";
  let tools: ReturnType<typeof strip> | null = null;
  // The commands the scene gives, as a plot group's Python, drawn after the tools as icons alone (WB-122).
  let commanded = "";
  const command = (): void => {
    const given = scene?.head.commands ?? [];
    tools?.tail(commandTools((id, args) => workbench.commands.execute(id, args), line.set, reasonOf, given));
    commanded = JSON.stringify(given);
  };
  const setTool = (next: Tool): void => {
    tool = tool === next ? "select" : next;
    for (const each of ["pan", "probe", "cut", "ruler", "move"] as const) tools?.set(each, tool === each);
    // A ruler left half set is dropped with its mode.
    if (tool !== "ruler" && ruler !== null && ruler.ends.length < 2 && pending?.mark !== "ruler") ruler = null;
    line.set(SAID[tool]);
    drawMarks();
  };
  const movesMarks = (writes: Marks["writes"]): boolean => Boolean(writes.cut || writes.vertex || writes.handle);
  const selectedCount = (): number => marks?.vertices?.selected?.length ?? 0;
  // The marks' tools, each on the strip by the id `marks:<id>`, held with its reason in place as the marks change.
  const markTools = (): MarkTool[] => (marks?.writes.tool || marks?.writes.paste ? (marks.tools ?? []) : []);
  const holdTools = (): void => {
    for (const each of markTools()) tools?.hold(`marks:${each.id}`, each.held ?? null);
  };
  const refreshStrip = (): void => {
    const writes = marks?.writes ?? {};
    const given = markTools();
    const key = `${Boolean(writes.probe)}${Boolean(writes.cut)}${movesMarks(writes)}${Boolean(writes.clear)}${JSON.stringify(
      given.map(({ id, label, icon }) => [id, label, icon]),
    )}`;
    if (key === stripKey && tools !== null) {
      holdTools();
      return;
    }
    stripKey = key;
    // A strip drawn again keeps the focus on the tool it was on.
    const focusedTool = top.contains(document.activeElement)
      ? (document.activeElement as HTMLElement | null)?.dataset.tool
      : undefined;
    // The pan's mode moves the map by a click as well as a drag, and the zoom's buttons by single
    // presses: a pointer that cannot drag or wheel still pans and zooms (WCAG 2.2 2.5.7).
    const listed: StripTool[] = [
      {
        id: "pan",
        icon: "pan",
        label: "Pan",
        hint: "a drag moves the map, a click centres it there",
        pressed: tool === "pan",
        run: () => setTool("pan"),
      },
    ];
    if (writes.probe)
      listed.push({
        id: "probe",
        icon: "probe",
        label: "Probe",
        keys: "P",
        hint: "a click places one",
        pressed: tool === "probe",
        run: () => setTool("probe"),
      });
    if (writes.cut)
      listed.push({
        id: "cut",
        icon: "cut",
        label: "Cut",
        keys: "C",
        hint: "a click places one along z",
        pressed: tool === "cut",
        run: () => setTool("cut"),
      });
    listed.push({
      id: "ruler",
      icon: "ruler",
      label: "Ruler",
      keys: "R",
      hint: "two clicks measure between them",
      pressed: tool === "ruler",
      run: () => setTool("ruler"),
    });
    if (movesMarks(writes))
      listed.push({
        id: "move",
        icon: "move",
        label: "Move",
        keys: "M",
        hint: "the next click moves the chosen mark there",
        pressed: tool === "move",
        disabled: chosen === null || chosen.kind === "pick",
        run: () => act({ kind: "move" }),
      });
    // The marks' tools, as an outline's vertex tools, stand after *Move* as icons alone (WB-128).
    for (const [index, each] of given.entries())
      listed.push({
        id: `marks:${each.id}`,
        icon: each.icon,
        label: each.label,
        held: each.held ?? null,
        separator: index === 0,
        run: () => pressTool(each.id),
      });
    if (writes.clear)
      listed.push({
        id: "clear",
        icon: "clear",
        label: "Clear marks",
        hint: "removes the marks placed on the map",
        run: clearMarks,
      });
    const centre = (): [number, number] => [at.plot.width / 2, at.plot.height / 2];
    listed.push(
      { id: "zoom-in", icon: "zoom-in", label: "Zoom in", keys: "+", run: () => zoomAbout(ZOOM_STEP, ...centre()) },
      {
        id: "zoom-out",
        icon: "zoom-out",
        label: "Zoom out",
        keys: "−",
        run: () => zoomAbout(1 / ZOOM_STEP, ...centre()),
      },
      { id: "fit", icon: "fit", label: "Fit", keys: "0", run: () => act({ kind: "fit" }) },
      {
        id: "link",
        icon: "link",
        label: "Link",
        hint: "linked maps share the view last moved",
        pressed: isPinned(context.id),
        run: () => link(!isPinned(context.id)),
      },
      {
        id: "save-png",
        icon: "save-png",
        label: "Save PNG",
        hint: "a picture of the map on white, at twice its size",
        run: () => void savePicture(),
      },
    );
    tools = strip("Map tools", listed);
    command();
    tools.enable(!blank);
    top.replaceChildren(tools.element, chooser.element, places.element);
    if (focusedTool !== undefined) top.querySelector<HTMLElement>(`[data-tool="${focusedTool}"]`)?.focus();
  };

  // A tool of the marks pressed: one held says its reason; *Paste vertices* reads the clipboard and sends its text.
  function pressTool(id: string): void {
    const each = marks?.tools?.find((tool) => tool.id === id);
    if (each === undefined) return;
    if (each.held) {
      line.set(`${each.label}: ${each.held}`);
      return;
    }
    target = null;
    if (each.clipboard) {
      void pasteClipboard();
      return;
    }
    void write("tool", { id });
  }
  async function pasteClipboard(): Promise<void> {
    let text: string;
    try {
      text = await navigator.clipboard.readText();
    } catch {
      line.set("The browser did not let the page read the clipboard. Press Ctrl+V on the Vertices table.");
      return;
    }
    void write("paste", { text });
  }

  // *Zoom to*: the scene's places, each fitting the camera to its window; nothing is written.
  const places = ((): { element: HTMLElement; draw(given: Place[] | undefined): void } => {
    const element = document.createElement("div");
    element.className = "np-views-choosers";
    const chooser = document.createElement("label");
    chooser.className = "np-views-chooser";
    const words = document.createElement("span");
    words.textContent = "Zoom to";
    const select = document.createElement("select");
    select.dataset.places = "";
    chooser.append(words, select);
    element.append(chooser);
    element.hidden = true;
    let drawn = "";
    let listed: Place[] = [];
    select.addEventListener("change", () => {
      const place = listed.find((each) => each.id === select.value);
      // The list shows its prompt again, so that the same place can be chosen once more.
      select.value = "";
      const framed = place === undefined ? null : framing(place.window_nm);
      if (place === undefined || framed === null) return;
      camera = framed;
      fitted = false;
      zoomed = place.window_nm;
      cameraMoved();
      schedule();
      line.set(`Zoomed to ${place.label}.`);
    });
    return {
      element,
      draw(given) {
        const key = JSON.stringify(given ?? []);
        if (key === drawn) return;
        drawn = key;
        listed = given ?? [];
        const prompt = document.createElement("option");
        prompt.value = "";
        prompt.textContent = "Choose a place";
        prompt.disabled = true;
        select.replaceChildren(
          prompt,
          ...listed.map((place) => {
            const option = document.createElement("option");
            option.value = place.id;
            option.textContent = place.label;
            return option;
          }),
        );
        select.value = "";
        element.hidden = listed.length === 0;
      },
    };
  })();

  // Each write carries the marks' context, such as the project and the model the map shows.
  const write = <K extends keyof MarkWrites>(kind: K, values: MarkWrites[K]): Promise<unknown> => {
    const name = marks?.writes[kind];
    if (!name) {
      line.set(`This map takes no ${kind}.`);
      return Promise.resolve(null);
    }
    const sent = { ...(marks?.context ?? {}), ...(values as Record<string, unknown>) };
    writing = writing
      .then(() => workbench.server.write(name, sent))
      .catch((error: unknown) => {
        line.set(`Refused: ${reasonOf(error)}`);
        return null;
      });
    return writing;
  };

  // A pick written, said in the readout once the scene read back draws it; where it answers the field the part picked
  // sets, the properties pane shows that field, focused.
  const pickTo = (id: string | null): void => {
    pickSaid = true;
    void write("pick", { id }).then((answer) => {
      if (disposed || !isPickAnswer(answer)) return;
      void workbench.commands
        .execute("app:show-field", { item: answer.item, path: answer.field })
        .catch((error: unknown) => line.set(`Not shown: ${reasonOf(error)}`));
    });
  };

  // Listen on the marks' topics; returns whether any is newly listened on.
  const listenMarks = (named: string[]): boolean => {
    const topics = [...new Set([...named, NUMBERS])];
    const key = [...topics].sort().join("\n");
    if (key === marksListening.key) return false;
    for (const stop of marksListening.stop) stop();
    marksListening = { key, stop: topics.map((topic) => workbench.server.on(topic, () => void readMarks())) };
    return topics.length > 0;
  };

  async function readMarks(): Promise<void> {
    const name = scene?.head.marks;
    if (!name) {
      marks = null;
      root.setAttribute("aria-keyshortcuts", keysOf({}));
      refreshStrip();
      return;
    }
    marksAsked += 1;
    const asked = marksAsked;
    const heard = workbench.server.heard();
    try {
      const found = await workbench.server.read<Marks>(name, own);
      if (disposed || asked !== marksAsked) return;
      const before = marks?.vertices?.points.length ?? 0;
      marks = found;
      // Where the server holds the chosen vertex, the map draws its choice. A vertex the marks no longer
      // choose, deleted, its edit dropped or its tool left, is said gone, not described from the old marks.
      const count = found.vertices?.points.length ?? 0;
      if (found.writes.choose && dragged === null) {
        const index = found.vertices?.chosen;
        if (typeof index === "number" && index < count) {
          if (chosen?.kind !== "vertex" || chosen.index !== index) {
            chosen = { kind: "vertex", index };
            target = null;
            line.set(describe(chosen));
          }
        }
      }
      if (
        chosen?.kind === "vertex" &&
        dragged === null &&
        (chosen.index >= count || (found.writes.choose && found.vertices?.chosen !== chosen.index))
      ) {
        const gone = chosen.index;
        chosen = null;
        target = null;
        // Said only where the vertex went; a choice the server has not yet heard keeps the readout's height.
        if (!holding && (count < before || gone >= count)) {
          line.set(
            count > 0 && count < before
              ? `Vertex ${gone + 1} deleted. No vertex is chosen. ${hintOf(found.writes)}`
              : hintOf(found.writes),
          );
        }
      }
      root.setAttribute("aria-keyshortcuts", keysOf(found.writes));
      const fresh = listenMarks(found.topics ?? []);
      refreshStrip();
      announce(found);
      drawMarks();
      workbench.views.changed(context.id);
      workbench.drawn(context.id);
      // A write heard before its topics were listened on may be newer than the marks read.
      if (fresh && workbench.server.heard() !== heard) void readMarks();
    } catch (error) {
      if (!disposed) line.set(`The marks were refused: ${reasonOf(error)}`);
    }
  }

  // Whether the scene draws the line or region `id` names as picked; the titles of those it draws so.
  const isPicked = (id: string): boolean =>
    scene?.head.layers.some((layer) => "pick" in layer && layer.pick === id && layer.role === "picked") ?? false;
  const pickedTitles = (): string[] => [
    ...new Set(
      (scene?.head.layers ?? [])
        .filter((layer) => "role" in layer && layer.role === "picked" && shown(layer.id))
        .map((layer) => layer.title),
    ),
  ];
  // The lines a pick names, then the regions, each once, in the scene's order: what `[` and `]` choose among.
  const pickable = (): { id: string; title: string }[] => {
    const found = new Map<string, string>();
    for (const kind of ["lines", "regions"] as const) {
      for (const layer of scene?.head.layers ?? []) {
        if (layer.kind === kind && layer.pick && shown(layer.id) && !found.has(layer.pick))
          found.set(layer.pick, layer.title);
      }
    }
    return [...found].map(([id, title]) => ({ id, title }));
  };
  /** The pickable line within `HIT_LINE_PX` of a pixel, the nearest, or null. */
  const lineAt = (x: number, y: number): string | null => {
    if (camera === null || scene === null) return null;
    let best: string | null = null;
    let bestPx = HIT_LINE_PX;
    for (const layer of scene.head.layers) {
      if (layer.kind !== "lines" || !layer.pick || !shown(layer.id)) continue;
      const points = scene.points(layer.points);
      const step = layer.segments ? 4 : 2;
      for (let k = 0; k + 3 < points.length; k += step) {
        const [ax, ay] = toPixel(camera, at.plot, points[k], points[k + 1]);
        const [bx, by] = toPixel(camera, at.plot, points[k + 2], points[k + 3]);
        const distance = toSegment(x, y, ax, ay, bx, by);
        if (distance <= bestPx) [best, bestPx] = [layer.pick, distance];
      }
    }
    return best;
  };
  const choices = (): Chosen[] => [
    ...(marks?.writes.cut ? (marks?.cuts ?? []).map((cut): Chosen => ({ kind: "cut", id: cut.id })) : []),
    ...(marks?.writes.vertex
      ? (marks?.vertices?.points ?? []).map((_, index): Chosen => ({ kind: "vertex", index }))
      : []),
    ...(marks?.writes.handle ? (marks?.handles ?? []).map((each): Chosen => ({ kind: "handle", id: each.id })) : []),
    ...(marks?.writes.pick ? pickable().map(({ id }): Chosen => ({ kind: "pick", id })) : []),
  ];
  const same = (a: Chosen | null, b: Chosen | null): boolean =>
    a !== null &&
    b !== null &&
    ((a.kind === "cut" && b.kind === "cut" && a.id === b.id) ||
      (a.kind === "vertex" && b.kind === "vertex" && a.index === b.index) ||
      (a.kind === "handle" && b.kind === "handle" && a.id === b.id) ||
      (a.kind === "pick" && b.kind === "pick" && a.id === b.id));
  const handleNamed = (id: string) => marks?.handles?.find((each) => each.id === id);
  const positionOf = (mark: Chosen): [number, number] | null => {
    if (mark.kind === "pick") return null;
    if (mark.kind === "handle") {
      const handle = handleNamed(mark.id);
      return handle ? (handle.axis === "r" ? [handle.at_nm, 0] : [0, handle.at_nm]) : null;
    }
    if (mark.kind === "cut") {
      const cut = marks?.cuts.find((each) => each.id === mark.id);
      return cut ? (cut.axis === "r" ? [cut.at_nm, 0] : [0, cut.at_nm]) : null;
    }
    const point = marks?.vertices?.points[mark.index];
    return point ? [point[0], point[1]] : null;
  };
  const describe = (mark: Chosen): string => {
    if (mark.kind === "pick") {
      const title = pickable().find((each) => each.id === mark.id)?.title ?? mark.id;
      return isPicked(mark.id)
        ? `${title}, picked: Enter unpicks it, Escape leaves.`
        : `${title}: Enter picks it, Escape leaves.`;
    }
    if (mark.kind === "cut") {
      const cut = marks?.cuts.find((each) => each.id === mark.id);
      return `Cut ${mark.id}${cut ? `, ${cut.text}` : ""}: arrows or a click move it, Escape leaves.`;
    }
    if (mark.kind === "handle") {
      const handle = handleNamed(mark.id);
      // A grip is named by its label, as the cis face from the trans, then by the value it sets.
      const said =
        handle === undefined
          ? mark.id
          : handle.text.startsWith(handle.label)
            ? handle.text
            : `${handle.label}, ${handle.text.charAt(0).toLowerCase()}${handle.text.slice(1)}`;
      return `${said}: arrows or a click move it along ${handle?.axis ?? "its axis"}, Escape leaves.`;
    }
    const point = marks?.vertices?.points[mark.index];
    return `Vertex ${mark.index + 1}${point ? ` at r = ${nm(point[0])}, z = ${nm(point[1])}` : ""}: arrows or a click move it, Escape leaves.`;
  };
  // The readout says where a moved mark now stands, and the value at a placed probe, which the
  // map's marks show only in its picture (WCAG 2.2 4.1.3).
  const near = (a: number, b: number): boolean => Math.abs(a - b) < 1e-6;
  function announce(found: Marks): void {
    if (chosen !== null) {
      line.set(describe(chosen));
      return;
    }
    if (placed === null) return;
    const [r, z] = placed.at;
    // A map that keeps no probe or cut, as one whose probe picks a residue, still says it was placed.
    if (placed.mark === "probe") {
      const probe = found.probes.find((each) => near(each.r_nm, r) && near(each.z_nm, z));
      const where = `r = ${nm(r)}, z = ${nm(z)}`;
      line.set(probe ? `Probe placed at ${where}: ${probe.text}.` : `Probe placed at ${where}.`);
    } else {
      const cut = found.cuts.find((each) => each.axis === "r" && near(Math.abs(each.at_nm), Math.abs(r)));
      line.set(cut ? `Cut ${cut.id} placed, ${cut.text}.` : `Cut placed at r = ${nm(r)}.`);
    }
    placed = null;
  }

  // A camera the user moved is passed to the maps linked with this one.
  const cameraMoved = (): void => {
    if (camera !== null && isPinned(context.id)) moved("map", context.id, structuredClone(camera));
  };
  const panBy = (dr: number, dz: number): void => {
    if (camera === null) return;
    camera = { centre: [camera.centre[0] + dr, camera.centre[1] + dz], scale: camera.scale };
    fitted = false;
    zoomed = null;
    cameraMoved();
    schedule();
  };
  const panShare = (dr: number, dz: number): void => {
    if (camera === null) return;
    panBy((dr * PAN_SHARE * at.plot.width) / camera.scale, (dz * PAN_SHARE * at.plot.height) / camera.scale);
  };
  const zoomAbout = (factor: number, x: number, y: number): void => {
    if (camera === null) return;
    const [r, z] = toPlane(camera, at.plot, x, y);
    const scale = Math.min(SCALE_LIMITS[1], Math.max(SCALE_LIMITS[0], camera.scale * factor));
    const applied = scale / camera.scale;
    camera = { centre: [r - (r - camera.centre[0]) / applied, z - (z - camera.centre[1]) / applied], scale };
    fitted = false;
    zoomed = null;
    cameraMoved();
    schedule();
  };

  // *Link* pins the map: linked maps share the camera last moved in any of them. A map mounted linked says nothing.
  function link(on: boolean, say = true): void {
    if (on) {
      pin("map", context.id, (given) => {
        const shared = given as Camera;
        camera = { centre: [shared.centre[0], shared.centre[1]], scale: shared.scale };
        fitted = false;
        zoomed = null;
        schedule();
      });
      cameraMoved();
    } else unpin(context.id);
    // An unlinked map keeps false, so that a subject opened linked stays unlinked once the user unlinks it.
    kept.linked = on;
    keep();
    tools?.set("link", on);
    if (say) line.set(on ? "Linked: linked maps share the view last moved." : "Unlinked.");
  }

  // A picture of the map: the drawing at twice its size in the light look, and the axes, bars, key, labels and
  // marks painted over it as laid out, on white; the page's look is given back after.
  let saving = false;
  async function savePicture(): Promise<void> {
    const shownScene = scene;
    if (shownScene === null || camera === null || saving) return;
    saving = true;
    try {
      const light = inLight(() => frozenLook(root, "light"));
      drawing.restyle(light);
      drawing.look(camera);
      const address = drawing.capture(PICTURE_SCALE);
      const image = new Image();
      image.src = address;
      await image.decode();
      const box = root.getBoundingClientRect();
      const picture = document.createElement("canvas");
      const painter = picture.getContext("2d");
      if (painter === null) throw new Error("The browser gave no canvas to draw the picture on.");
      inLight(() => {
        if (camera !== null) {
          furniture.draw(shownScene, light, at, camera, shown);
          drawMarks();
        }
        // The picture of a low map is taller than the map where the notes that scroll in the page need it.
        furniture.whole((height) => {
          picture.width = Math.round(box.width * PICTURE_SCALE);
          picture.height = Math.round(height * PICTURE_SCALE);
          painter.scale(PICTURE_SCALE, PICTURE_SCALE);
          painter.fillStyle = css(light.background);
          painter.fillRect(0, 0, box.width, height);
          painter.drawImage(image, at.plot.left, at.plot.top, at.plot.width, at.plot.height);
          furniture.paint(painter, root.getBoundingClientRect(), (name) => shownScene.table(name));
        });
      });
      const blob = await new Promise<Blob | null>((done) => picture.toBlob(done, "image/png"));
      if (blob === null) throw new Error("The browser drew no picture.");
      saveFile(blob, fileName(shownScene.head.title || "map", "png"));
      line.set("The picture is saved.");
    } catch (error) {
      line.set(`The picture was not saved: ${reasonOf(error)}`);
    } finally {
      saving = false;
      drawing.restyle(look);
      schedule();
    }
  }

  // The ruler's ends measured by the server, its texts said in the readout and its distance drawn beside it.
  function measure(): void {
    const measuring = ruler;
    if (measuring === null || measuring.ends.length !== 2) return;
    const [[r0, z0], [r1, z1]] = measuring.ends;
    measuring.to = null;
    rulerAsked += 1;
    const asked = rulerAsked;
    workbench.server
      .read<Measured>(RULER_READ, { r0_nm: r0, z0_nm: z0, r1_nm: r1, z1_nm: z1 })
      .then((texts) => {
        if (disposed || asked !== rulerAsked || ruler !== measuring) return;
        measuring.texts = texts;
        line.set(`Ruler: Δr = ${texts.dr}, Δz = ${texts.dz}, distance ${texts.distance}.`);
        drawMarks();
      })
      .catch((error: unknown) => {
        if (!disposed && asked === rulerAsked) line.set(`The ruler was refused: ${reasonOf(error)}`);
      });
  }

  // The marks' own clear: the server takes its marks away, and the map lets go of what it chose.
  function clearMarks(): void {
    chosen = null;
    pending = null;
    target = null;
    ruler = null;
    rulerAsked += 1;
    if (tool === "move") setTool("move");
    void write("clear", {});
    line.set("The marks are cleared.");
    drawMarks();
  }

  // The value under the pointer, read where the scene names a `values` read: said after r and z where the readout
  // still says that point and no newer point waits.
  function readValue(r: number, z: number): void {
    const name = scene?.head.values;
    if (!name) return;
    if (hoverInFlight) {
      hoverWaiting = [r, z];
      return;
    }
    hoverInFlight = true;
    workbench.server
      .read<Hovered>(name, { ...own, r_nm: r, z_nm: z })
      .then((found) => {
        if (disposed) return;
        hovered = { r_nm: r, z_nm: z, value: found.value, text: found.text };
        const said = `r = ${nm(r)}, z = ${nm(z)}`;
        if (hoverWaiting === null && line.element.textContent === said) line.set(`${said}, ${found.text}`);
      })
      // A point the read refuses says r and z alone.
      .catch(() => undefined)
      .finally(() => {
        hoverInFlight = false;
        const next = hoverWaiting;
        hoverWaiting = null;
        if (next !== null && !disposed) readValue(...next);
      });
  }

  // A handle chosen outside the view: the camera fits the scene's window and the handle's segment.
  function bringIn(id: string): void {
    const handle = handleNamed(id);
    if (handle === undefined || camera === null || scene === null) return;
    if (handleOf(handle, handle.at_nm, camera, at.plot).grip !== null) return;
    const [r0, r1, z0, z1] = scene.head.window_nm;
    const [low, high] = handle.span_nm;
    const [rs, zs] = handle.axis === "r" ? [[handle.at_nm], [low, high]] : [[low, high], [handle.at_nm]];
    const box = [Math.min(r0, ...rs), Math.max(r1, ...rs), Math.min(z0, ...zs), Math.max(z1, ...zs)];
    // A margin keeps a grip on the box's edge whole inside the plot, within reach of the pointer.
    const scale = Math.min(
      Math.max(at.plot.width - 2 * BRING_MARGIN_PX, 1) / Math.max(box[1] - box[0], 1e-9),
      Math.max(at.plot.height - 2 * BRING_MARGIN_PX, 1) / Math.max(box[3] - box[2], 1e-9),
    );
    camera = { centre: [(box[0] + box[1]) / 2, (box[2] + box[3]) / 2], scale };
    fitted = false;
    zoomed = null;
    cameraMoved();
    schedule();
  }

  function act(action: KeyAction): boolean {
    if (camera === null) return false;
    switch (action.kind) {
      case "arrow": {
        const step = action.fine ? FINE_NM : COARSE_NM;
        if (pending !== null) {
          const [r, z] = pending.at;
          const dr = pending.mark === "cut" ? action.dr || action.dz : action.dr;
          const dz = pending.mark === "cut" ? 0 : action.dz;
          pending = { mark: pending.mark, at: [hundredths(r + dr * step), hundredths(z + dz * step)] };
          const where = `r = ${nm(pending.at[0])}, z = ${nm(pending.at[1])}`;
          line.set(
            pending.mark === "ruler"
              ? `The ruler's ${ruler?.ends.length === 1 ? "second" : "first"} end at ${where}: Enter sets it.`
              : pending.mark === "probe"
                ? `Probe at ${where}: Enter places it.`
                : `Cut at r = ${nm(pending.at[0])}: Enter places it.`,
          );
          drawMarks();
          return true;
        }
        // Several vertices selected step together, one write a press.
        if (chosen?.kind === "vertex" && selectedCount() > 1 && marks?.writes.shift) {
          void write("shift", { dr_nm: action.dr * step, dz_nm: action.dz * step });
          return true;
        }
        if (chosen !== null && chosen.kind !== "pick") {
          // A relative grip's value counts from its drawn place, which already holds the server's last move: each
          // step starts there, not from the step before.
          const relative = chosen.kind === "handle" && handleNamed(chosen.id)?.relative === true;
          const kept = target !== null && same(target.chosen, chosen) && !relative;
          const start = kept && target !== null ? target.at : positionOf(chosen);
          if (start === null) return true;
          if (chosen.kind === "handle") {
            const handle = handleNamed(chosen.id);
            if (!handle) return true;
            const delta = handle.axis === "r" ? action.dr || action.dz : action.dz || action.dr;
            const index = handle.axis === "r" ? 0 : 1;
            const next: [number, number] = [...start];
            next[index] = hundredths(start[index] + delta * step);
            target = { chosen, at: next };
            void write("handle", { id: handle.id, at_nm: next[index] });
          } else if (chosen.kind === "cut") {
            const id = chosen.id;
            const cut = marks?.cuts.find((each) => each.id === id);
            if (!cut) return true;
            const delta = cut.axis === "r" ? action.dr || action.dz : action.dz || action.dr;
            const index = cut.axis === "r" ? 0 : 1;
            const next: [number, number] = [...start];
            next[index] = hundredths(start[index] + delta * step);
            target = { chosen, at: next };
            void write("cut", { id, axis: cut.axis, at_nm: next[index] });
          } else {
            const next: [number, number] = [
              hundredths(start[0] + action.dr * step),
              hundredths(start[1] + action.dz * step),
            ];
            target = { chosen, at: next };
            void write("vertex", { index: chosen.index, r_nm: next[0], z_nm: next[1] });
          }
          return true;
        }
        panShare(action.dr, action.dz);
        return true;
      }
      case "zoom":
        zoomAbout(action.factor, at.plot.width / 2, at.plot.height / 2);
        return true;
      case "fit":
        fit();
        cameraMoved();
        schedule();
        return true;
      case "start": {
        if (!marks?.writes[action.mark]) {
          line.set(`This map takes no ${action.mark}.`);
          return true;
        }
        if (ruler !== null && ruler.ends.length < 2) ruler = null;
        chosen = null;
        pending = { mark: action.mark, at: [hundredths(camera.centre[0]), hundredths(camera.centre[1])] };
        line.set(
          `${action.mark === "probe" ? "Probe" : "Cut"} at the centre: arrows move it, Enter places it, Escape leaves.`,
        );
        drawMarks();
        return true;
      }
      case "ruler": {
        chosen = null;
        target = null;
        rulerAsked += 1;
        ruler = { ends: [], to: null, texts: null };
        pending = { mark: "ruler", at: [hundredths(camera.centre[0]), hundredths(camera.centre[1])] };
        line.set("The ruler's first end at the centre: arrows move it, Enter sets it, Escape leaves.");
        drawMarks();
        return true;
      }
      case "move": {
        if (!movesMarks(marks?.writes ?? {})) {
          line.set("This map has no mark to move.");
          return true;
        }
        if (chosen === null || chosen.kind === "pick") {
          line.set("No mark is chosen: [ and ] choose one, as a click on it does.");
          return true;
        }
        setTool("move");
        return true;
      }
      case "place": {
        if (pending === null && chosen?.kind === "pick") {
          pickTo(chosen.id);
          return true;
        }
        if (pending === null) return false;
        if (pending.mark === "ruler") {
          const end = pending.at;
          ruler ??= { ends: [], to: null, texts: null };
          ruler.ends.push(end);
          if (ruler.ends.length === 1) {
            pending = { mark: "ruler", at: end };
            line.set(`The ruler's second end at r = ${nm(end[0])}, z = ${nm(end[1])}: arrows move it, Enter sets it.`);
          } else {
            pending = null;
            measure();
          }
          drawMarks();
          return true;
        }
        const [r, z] = pending.at;
        placed = { mark: pending.mark, at: [r, z] };
        if (pending.mark === "probe") void write("probe", { r_nm: r, z_nm: z });
        else void write("cut", { axis: "r", at_nm: r });
        pending = null;
        drawMarks();
        return true;
      }
      case "leave": {
        if (pending === null && chosen === null) {
          // Escape takes a half-set ruler away, and with no mode pressed a set one.
          if (ruler !== null && (ruler.ends.length < 2 || tool === "select")) {
            ruler = null;
            rulerAsked += 1;
            line.set(hintOf(marks?.writes ?? {}));
            drawMarks();
            return true;
          }
          if (tool === "select") return false;
          setTool(tool);
          return true;
        }
        if (chosen?.kind === "vertex" && marks?.writes.choose) void write("choose", { index: null });
        if (pending?.mark === "ruler") ruler = null;
        pending = null;
        chosen = null;
        target = null;
        line.set(hintOf(marks?.writes ?? {}));
        drawMarks();
        return true;
      }
      case "choose": {
        const listed = choices();
        if (listed.length === 0) {
          line.set("This map has no mark to move.");
          return true;
        }
        pending = null;
        const now = listed.findIndex((each) => same(each, chosen));
        const next =
          now < 0 ? (action.step > 0 ? 0 : listed.length - 1) : (now + action.step + listed.length) % listed.length;
        chosen = listed[next];
        target = null;
        if (chosen.kind === "handle") bringIn(chosen.id);
        if (chosen.kind === "vertex" && marks?.writes.choose) void write("choose", { index: chosen.index });
        line.set(describe(chosen));
        drawMarks();
        return true;
      }
      case "extend": {
        if (!marks?.writes.select) return false;
        if (chosen?.kind !== "vertex") {
          line.set("No vertex is chosen: [ and ] choose one, as a click on it does.");
          return true;
        }
        target = null;
        void write("select", { extend: action.step });
        return true;
      }
      case "insert": {
        if (chosen?.kind !== "vertex" || !marks?.writes.insert) return false;
        target = null;
        void write("insert", { edge: chosen.index });
        return true;
      }
      case "remove": {
        if (chosen?.kind !== "vertex" || !marks?.writes.remove) return false;
        target = null;
        // Where the marks have a tool that deletes, Delete removes every selected vertex, held with its reason.
        if (marks.tools?.some((each) => each.id === "delete") && marks.writes.tool) {
          pressTool("delete");
          return true;
        }
        void write("remove", { index: chosen.index });
        return true;
      }
    }
  }

  const onKey = (event: KeyboardEvent): void => {
    if (event.target !== root) return;
    const action = keyAction(event);
    if (action !== null && act(action)) {
      event.preventDefault();
      event.stopPropagation();
    }
  };
  root.addEventListener("keydown", onKey);
  root.addEventListener("focus", () => {
    if (pending === null && chosen === null) line.set(hintOf(marks?.writes ?? {}));
  });

  const nearestProbe = (x: number, y: number): Marks["probes"][number] | null => {
    if (camera === null) return null;
    let best: Marks["probes"][number] | null = null;
    let bestPx = HIT_PROBE_PX;
    for (const each of marks?.probes ?? []) {
      const [px, py] = toPixel(camera, at.plot, each.r_nm, each.z_nm);
      const distance = Math.hypot(px - x, py - y);
      if (distance <= bestPx) [best, bestPx] = [each, distance];
    }
    return best;
  };

  const hitAt = (x: number, y: number, shift = false): Hit => {
    // In the pan's mode a drag moves the map wherever it starts; in the probe's and the cut's, a
    // click on a mark places one there.
    if (camera === null || tool !== "select") return { kind: "plane" };
    // With Shift, a press on a vertex selects the run to it, and one on the plane draws a box.
    const selects = shift && Boolean(marks?.writes.select);
    if (marks?.writes.vertex || selects) {
      const points = marks?.vertices?.points ?? [];
      // The nearest vertex within reach: on a long loop zoomed out, several squares are within reach of one pixel.
      let nearest: number | null = null;
      let nearestPx = vertexHalf(points, marks?.vertices?.closed !== false, camera) + VERTEX_REACH_PX;
      for (const [index, [r, z]] of points.entries()) {
        const [px, py] = toPixel(camera, at.plot, r, z);
        const distance = Math.hypot(px - x, py - y);
        if (distance <= nearestPx) [nearest, nearestPx] = [index, distance];
      }
      if (nearest !== null) return selects ? { kind: "span", index: nearest } : { kind: "vertex", index: nearest };
    }
    if (selects) return { kind: "box" };
    if (marks?.writes.handle) {
      for (const handle of marks.handles ?? []) {
        const { ends } = handleOf(handle, handle.at_nm, camera, at.plot);
        if (toSegment(x, y, ...ends) <= HIT_CUT_PX) return { kind: "handle", id: handle.id };
      }
    }
    if (marks?.writes.cut) {
      for (const cut of marks.cuts) {
        for (const where of cutPlaces(cut)) {
          const [px, py] = toPixel(camera, at.plot, where, where);
          if (Math.abs(cut.axis === "r" ? px - x : py - y) <= HIT_CUT_PX) return { kind: "cut", id: cut.id };
        }
      }
    }
    return { kind: "plane" };
  };

  // The outline's edge within reach of a point of the plot: the index of the vertex it starts at.
  function edgeAt(x: number, y: number): number | null {
    const points = marks?.vertices?.points ?? [];
    if (camera === null || points.length < 2) return null;
    const closed = marks?.vertices?.closed !== false;
    let best: number | null = null;
    let bestPx = HIT_CUT_PX;
    for (let index = 0; index < points.length - (closed ? 0 : 1); index += 1) {
      const [ax, ay] = toPixel(camera, at.plot, points[index][0], points[index][1]);
      const next = points[(index + 1) % points.length];
      const [bx, by] = toPixel(camera, at.plot, next[0], next[1]);
      const distance = toSegment(x, y, ax, ay, bx, by);
      if (distance <= bestPx) [best, bestPx] = [index, distance];
    }
    return best;
  }

  // A double click on the outline's edge inserts a vertex at its middle.
  const onDouble = (event: MouseEvent): void => {
    if (!marks?.writes.insert || tool !== "select") return;
    const box = plot.getBoundingClientRect();
    const edge = edgeAt(event.clientX - box.left, event.clientY - box.top);
    if (edge === null) return;
    event.preventDefault();
    target = null;
    void write("insert", { edge });
  };
  root.addEventListener("dblclick", onDouble);

  const stopGestures = gestures(root, {
    plot: () => plot.getBoundingClientRect(),
    hit: hitAt,
    pan(dx, dy) {
      if (camera === null) return;
      gestured();
      panBy(-dx / camera.scale, dy / camera.scale);
    },
    zoom(factor, x, y) {
      gestured();
      zoomAbout(factor, x, y);
    },
    click(x, y) {
      if (camera === null || scene === null) return;
      const [r, z] = toPlane(camera, at.plot, x, y);
      const [rh, zh] = [hundredths(r), hundredths(z)];
      if (tool === "pan") {
        camera = { centre: [r, z], scale: camera.scale };
        fitted = false;
        zoomed = null;
        cameraMoved();
        line.set(`Centred at r = ${nm(r)}, z = ${nm(z)}.`);
        schedule();
        return;
      }
      if (tool === "ruler") {
        const end: [number, number] = [r, z];
        if (ruler === null || ruler.ends.length !== 1) {
          rulerAsked += 1;
          ruler = { ends: [end], to: null, texts: null };
          line.set(`The ruler from r = ${nm(r)}, z = ${nm(z)}: a click sets its other end.`);
        } else {
          ruler.ends.push(end);
          measure();
        }
        pending = null;
        drawMarks();
        return;
      }
      // Under *Move*, a click moves the chosen cut, vertex or grip there: a single-pointer way to move a mark that
      // is otherwise dragged (WCAG 2.2 2.5.7). The mark stays chosen, and the mode is left.
      if (tool === "move" && chosen !== null && chosen.kind !== "pick") {
        const mark = chosen;
        if (mark.kind === "cut") {
          const cut = marks?.cuts.find((each) => each.id === mark.id);
          if (cut) void write("cut", { id: cut.id, axis: cut.axis, at_nm: cut.axis === "r" ? rh : zh });
        } else if (mark.kind === "handle") {
          const handle = handleNamed(mark.id);
          if (handle) void write("handle", { id: handle.id, at_nm: handle.axis === "r" ? rh : zh });
        } else void write("vertex", { index: mark.index, r_nm: rh, z_nm: zh });
        target = null;
        setTool("move");
        return;
      }
      // With no mode pressed, a click on empty canvas lets the chosen mark go and moves nothing.
      if (tool === "select" && chosen !== null && chosen.kind !== "pick") {
        const mark = chosen;
        // A click on the outline's edge is the first of a double click that inserts there.
        if (mark.kind === "vertex" && marks?.writes.insert && edgeAt(x, y) !== null) return;
        if (mark.kind === "vertex" && marks?.writes.choose) void write("choose", { index: null });
        chosen = null;
        target = null;
        line.set(hintOf(marks?.writes ?? {}));
        drawMarks();
        return;
      }
      chosen = null;
      pending = null;
      if (tool === "probe" || tool === "cut") placed = { mark: tool, at: [rh, zh] };
      if (tool === "probe") void write("probe", { r_nm: rh, z_nm: zh });
      else if (tool === "cut") void write("cut", { axis: "r", at_nm: rh });
      else if (marks?.writes.pick) {
        // A line within reach is picked before the region under the pointer.
        const near = lineAt(x, y);
        let picked: string | null = near;
        for (const layer of near === null ? scene.head.layers : []) {
          if (layer.kind !== "regions" || !layer.pick || !shown(layer.id)) continue;
          if (
            within(
              layer.rings.map((ring) => scene?.points(ring) ?? new Float32Array()),
              r,
              z,
            )
          )
            picked = layer.pick;
        }
        pickTo(picked);
      }
      drawMarks();
    },
    drag(hit, x, y, phase) {
      if (camera === null || hit.kind === "plane") return;
      if (hit.kind === "span") {
        // Shift and a press on a vertex select the run from the chosen vertex to it, the shorter way round.
        if (phase === "end" || phase === "cancel") {
          target = null;
          void write("select", { index: hit.index, span: true });
        }
        return;
      }
      if (hit.kind === "box") {
        if (phase === "start") box = [x, y, x, y];
        else if (phase === "move" && box !== null) box = [box[0], box[1], x, y];
        else if (phase === "end" && box !== null) {
          const [r0, z0] = toPlane(camera, at.plot, box[0], box[1]);
          const [r1, z1] = toPlane(camera, at.plot, x, y);
          box = null;
          target = null;
          void write("select", {
            box_nm: [Math.min(r0, r1), Math.max(r0, r1), Math.min(z0, z1), Math.max(z0, z1)],
          });
        } else box = null;
        drawMarks();
        return;
      }
      // The point under the pointer by the camera it was held with; a map fitted before the press fits again
      // once the mark is let go.
      const [r, z] = toPlane(camera, at.plot, x, y);
      const released = holding && (phase === "end" || phase === "cancel");
      holding = phase === "start" || phase === "move";
      if (released && fitted) {
        fit();
        schedule();
      }
      if (hit.kind === "handle") {
        const handle = handleNamed(hit.id);
        if (!handle) return;
        const position = hundredths(handle.axis === "r" ? r : z);
        if (phase === "start") {
          chosen = hit;
          target = null;
          dragged = { kind: "handle", id: handle.id, at: handle.at_nm };
          line.set(describe(hit));
        } else if (phase === "move") {
          dragged = { kind: "handle", id: handle.id, at: position };
          line.set(`${handle.label}: ${handle.axis} = ${nm(position)}`);
        } else if (phase === "end") {
          chosen = null;
          target = null;
          dragged = { kind: "handle", id: handle.id, at: position };
          void write("handle", { id: handle.id, at_nm: position })
            .then(() => readMarks())
            .finally(() => {
              dragged = null;
              drawMarks();
            });
        } else {
          dragged = null;
        }
      } else if (hit.kind === "cut") {
        const cut = marks?.cuts.find((each) => each.id === hit.id);
        if (!cut) return;
        // Either half's line moves the one cut, held at its radius.
        const along = cut.axis === "r" ? r : z;
        const position = hundredths(cut.mirrored ? Math.abs(along) : along);
        if (phase === "start") {
          chosen = hit;
          target = null;
          dragged = { kind: "cut", id: cut.id, at: cut.at_nm };
          line.set(describe(hit));
        } else if (phase === "move") {
          dragged = { kind: "cut", id: cut.id, at: position };
          moving(cut.id, position);
          line.set(`Cut ${cut.id}: ${cut.axis} = ${nm(position)}`);
        } else if (phase === "end") {
          // A drag leaves no mark chosen: only a click chooses one for the next click to move.
          chosen = null;
          target = null;
          dragged = { kind: "cut", id: cut.id, at: position };
          void write("cut", { id: cut.id, axis: cut.axis, at_nm: position })
            .then(() => readMarks())
            .finally(() => {
              dragged = null;
              moving(cut.id, null);
              drawMarks();
            });
        } else {
          dragged = null;
          moving(cut.id, null);
        }
      } else {
        const position: [number, number] = [hundredths(r), hundredths(z)];
        if (phase === "start") {
          chosen = hit;
          target = null;
          if (marks?.writes.choose) void write("choose", { index: hit.index });
          line.set(describe(hit));
        } else if (phase === "move") {
          dragged = { kind: "vertex", index: hit.index, at: position };
          if (reshaping === null) reshape();
          line.set(`Vertex ${hit.index + 1}: r = ${nm(position[0])}, z = ${nm(position[1])}`);
        } else if (phase === "end") {
          chosen = null;
          target = null;
          dragged = { kind: "vertex", index: hit.index, at: position };
          if (reshaping === null) reshape();
          const asked = reshaping;
          const drawnBefore = sceneDraws;
          void write("vertex", { index: hit.index, r_nm: position[0], z_nm: position[1] })
            .then(() => readMarks())
            .finally(() => {
              dragged = null;
              // The scene's outline returns once the scene is read again with the corner written, at
              // once where it was read meanwhile or the scene has no such layer.
              if (reshaping !== null && reshaping === asked) {
                const { layer } = reshaping;
                if (layer === null || !hasLayer(layer) || sceneDraws > drawnBefore) reshaped();
                else reshaping.settling = true;
              }
              drawMarks();
            });
        } else {
          dragged = null;
          reshaped();
        }
      }
      drawMarks();
    },
    hover(x, y) {
      if (camera === null) return;
      hovering = true;
      const hit = hitAt(x, y);
      root.style.cursor =
        tool === "pan"
          ? "grab"
          : hit.kind === "vertex"
            ? "move"
            : hit.kind === "handle"
              ? handleNamed(hit.id)?.axis === "z"
                ? "ns-resize"
                : "ew-resize"
              : hit.kind === "cut"
                ? marks?.cuts.find((each) => each.id === hit.id)?.axis === "z"
                  ? "ns-resize"
                  : "ew-resize"
                : "";
      const [r, z] = toPlane(camera, at.plot, x, y);
      if (tool === "ruler" && ruler !== null && ruler.ends.length === 1) {
        ruler.to = [r, z];
        drawMarks();
      }
      if (pending !== null || chosen !== null || dragged !== null) return;
      const probe = nearestProbe(x, y);
      if (probe) {
        line.set(`${probe.text} at r = ${nm(probe.r_nm)}, z = ${nm(probe.z_nm)}`);
        return;
      }
      line.set(`r = ${nm(r)}, z = ${nm(z)}`);
      readValue(r, z);
    },
    leave() {
      root.style.cursor = "";
      if (hovering) {
        hovering = false;
        if (fitted) {
          fit();
          schedule();
        }
      }
    },
  });
  // The pointer's readout stays while the pointer moves onto it, and clears once it leaves the view
  // (WCAG 2.2 1.4.13).
  const leftView = (): void => {
    if (pending === null && chosen === null && dragged === null) line.set("");
  };
  element.addEventListener("pointerleave", leftView);

  // The vertices' outline drawn by the marks in place of the scene's layer, and given back.
  const hasLayer = (id: string): boolean => scene?.head.layers.some((each) => each.id === id) ?? false;
  function reshape(): void {
    const layer = marks?.vertices?.layer ?? null;
    reshaping = { layer: layer !== null && hasLayer(layer) ? layer : null, settling: false };
    if (reshaping.layer !== null && shown(reshaping.layer)) {
      drawing.show(reshaping.layer, false);
      schedule();
    }
  }
  function reshaped(): void {
    if (reshaping === null) return;
    const { layer } = reshaping;
    reshaping = null;
    if (layer !== null && hasLayer(layer)) {
      drawing.show(layer, shown(layer));
      schedule();
    }
    drawMarks();
  }

  // The properties: each layer's toggle, a field's colour map and range, and each cut's position.
  const setShown = (id: string, value: boolean): void => {
    kept.layers = { ...(kept.layers ?? {}), [id]: value };
    keep();
    drawing.show(id, value && reshaping?.layer !== id);
    if (scene) {
      remeasure();
      place();
      schedule();
    }
    workbench.views.changed(context.id);
  };
  const reread = (): void => {
    keep();
    workbench.views.changed(context.id);
    void source.read();
  };
  const properties = (): Form => {
    const sections: Form["sections"] = [];
    if (scene === null) return { sections };
    sections.push({
      title: "Layers",
      fields: scene.head.layers.map(
        (layer): Field => ({
          id: `layer:${layer.id}`,
          label: layer.title,
          kind: "toggle",
          value: shown(layer.id),
          default: layer.shown,
          changed: shown(layer.id) !== layer.shown ? "value" : undefined,
          set: (value) => setShown(layer.id, Boolean(value)),
          reset: () => setShown(layer.id, layer.shown),
        }),
      ),
    });
    // Each bar takes a colour map, a scale and a range, and a symmetric log a linear width: its read's
    // `<bar>.palette`, `.scale`, `.low` with `.high`, and `.width`.
    const named = new Set<string>();
    for (const layer of scene.head.layers) {
      if (!("bar" in layer) || !layer.bar || named.has(layer.bar)) continue;
      named.add(layer.bar);
      const name = layer.bar;
      const bar = scene.head.bars[name];
      if (bar === undefined) continue;
      const own = kept.bars?.[name] ?? {};
      const setBar = (next: BarKept): void => {
        kept.bars = { ...(kept.bars ?? {}), [name]: next };
        reread();
      };
      const typed = own.low !== undefined && own.high !== undefined;
      const scale = scaleOf(own, bar);
      const fields: Field[] = [
        {
          id: `bar:${name}:palette`,
          label: "Colour map",
          kind: "choice",
          value: own.palette ?? "",
          choices: PALETTES,
          default: "",
          changed: own.palette ? "value" : undefined,
          set: (value) => setBar({ ...own, palette: String(value) || undefined }),
          reset: () => setBar({ ...own, palette: undefined }),
        },
        {
          id: `bar:${name}:scale`,
          label: "Scale",
          kind: "choice",
          value: scale,
          choices: SCALES.filter((each) => bar.scales.includes(each.value)),
          changed: own.scale !== undefined ? "value" : undefined,
          help:
            scale === "log" ? "A log scale draws a value at or below its low end in the low end's colour." : undefined,
          set: (value) => setBar({ ...own, scale: SCALES.find((each) => each.value === value)?.value }),
          reset: () => setBar({ ...own, scale: undefined, width: undefined }),
        },
        ...(["low", "high"] as const).map(
          (end): Field => ({
            id: `bar:${name}:${end}`,
            label: end === "low" ? "Colours from" : "Colours to",
            kind: "number",
            unit: bar.unit || undefined,
            // A reversed bar's lesser end is its Colours to. A box shows the number its end on the bar shows.
            value:
              (end === "low") !== bar.reversed ? endShown(bar.low, bar.low_text) : endShown(bar.high, bar.high_text),
            changed: typed ? "value" : undefined,
            help:
              end === "high"
                ? "Values beyond the range take its end's colour. Colours from > Colours to reverses the colour map."
                : undefined,
            set: (value) =>
              setBar({
                ...own,
                low: own.low ?? bar.low,
                high: own.high ?? bar.high,
                [end]: plainNumber(value),
                unit: bar.unit,
              }),
            reset: () => setBar({ ...own, low: undefined, high: undefined }),
          }),
        ),
      ];
      if (scale === "symlog") {
        fields.push({
          id: `bar:${name}:width`,
          label: "Linear within ±",
          kind: "number",
          unit: bar.unit || undefined,
          value: own.width ?? null,
          changed: own.width !== undefined ? "value" : undefined,
          hint: "Empty: a thousandth of the larger end's magnitude.",
          set: (value) => {
            const width = plainNumber(value);
            if (!(width > 0)) throw new Error("The linear width is above zero: write a number > 0.");
            setBar({ ...own, width, unit: bar.unit });
          },
          reset: () => setBar({ ...own, width: undefined }),
        });
      }
      sections.push({ title: `Colours of ${bar.quantity}`, fields });
    }
    if (marks?.writes.cut && marks.cuts.length > 0) {
      sections.push({
        title: "Cuts",
        fields: marks.cuts.map(
          (cut): Field => ({
            id: `cut:${cut.id}`,
            label: `Cut ${cut.id} at ${cut.axis}`,
            kind: "number",
            unit: "nm",
            step: FINE_NM,
            digits: 2,
            value: cut.at_nm,
            set: (value) => void write("cut", { id: cut.id, axis: cut.axis, at_nm: hundredths(plainNumber(value)) }),
          }),
        ),
      });
    }
    if (marks?.writes.handle && (marks.handles ?? []).length > 0) {
      sections.push({
        title: "Handles",
        fields: (marks.handles ?? []).map(
          (handle): Field => ({
            id: `handle:${handle.id}`,
            label: `${handle.label} at ${handle.axis}`,
            kind: "number",
            unit: "nm",
            step: FINE_NM,
            digits: 2,
            value: handle.at_nm,
            set: (value) => void write("handle", { id: handle.id, at_nm: hundredths(plainNumber(value)) }),
          }),
        ),
      });
    }
    return { sections };
  };

  const over = (): Parameters => {
    const found: Parameters = {};
    for (const [name, own] of Object.entries(kept.bars ?? {})) {
      if (own.palette) found[`${name}.palette`] = own.palette;
      if (own.scale) found[`${name}.scale`] = own.scale;
      // A typed range is sent with its unit: the server leaves out one the bar no longer has.
      if (own.unit === undefined) continue;
      const bar = scene?.head.bars[name];
      const scale = bar === undefined ? own.scale : scaleOf(own, bar);
      const typed = own.low !== undefined && own.high !== undefined;
      const wide = own.width !== undefined && scale === "symlog";
      if (typed) Object.assign(found, { [`${name}.low`]: own.low, [`${name}.high`]: own.high });
      if (wide) Object.assign(found, { [`${name}.width`]: own.width });
      if (typed || wide) found[`${name}.unit`] = own.unit;
    }
    return found;
  };

  // A read that lands with a bar in another unit drops the range typed in the one before; its colours stay.
  const dropRanges = (bars: MapScene["head"]["bars"]): void => {
    let dropped = false;
    for (const [name, own] of Object.entries(kept.bars ?? {})) {
      const { low, high, width, unit, ...colours } = own;
      const typed = low !== undefined || high !== undefined || width !== undefined;
      if (!typed || bars[name] === undefined || bars[name].unit === unit) continue;
      kept.bars = { ...kept.bars, [name]: colours };
      dropped = true;
    }
    if (dropped) keep();
  };

  const source = new MapSource(
    workbench,
    context,
    (read) => {
      const found = sceneOf(read);
      const first = scene === null;
      const marksBefore = scene?.head.marks;
      const windowBefore = scene?.head.window_nm;
      scene = found;
      dropRanges(found.head.bars);
      root.setAttribute("aria-label", `Map of ${found.head.title || "the (r, z) plane"}`);
      chooser.draw(found.head.choosers);
      stale(found.head.stale);
      places.draw(found.head.places);
      if (JSON.stringify(found.head.commands ?? []) !== commanded) command();
      blank = found.head.layers.length === 0;
      empty.hidden = !blank;
      emptySaid.textContent = blank ? (found.head.notes[0] ?? "Nothing to draw.") : "";
      const focus = nextHeld(empty);
      empty.replaceChildren(emptySaid, ...[blank ? onward() : null].filter((each) => each !== null));
      focus();
      furniture.next = blank ? null : onward();
      tools?.enable(!blank);
      // A scene read after a dragged corner's write draws the outline again; one read during the drag
      // keeps it hidden.
      sceneDraws += 1;
      if (reshaping?.settling === true) reshaping = null;
      const hidden = reshaping?.layer ?? null;
      drawing.setScene(found, look, (id) => shown(id) && id !== hidden);
      const moved = windowBefore?.some((each, k) => each !== found.head.window_nm[k]) === true;
      // A map mounted linked keeps the shared camera its pin applied rather than fitting over it.
      const shared = first && camera !== null && isPinned(context.id);
      remeasure();
      place();
      if ((first && !shared) || (fitted && moved)) fit();
      schedule();
      if (first || found.head.marks !== marksBefore || (marks === null && found.head.marks)) void readMarks();
      if (pickSaid) {
        pickSaid = false;
        const titles = pickedTitles();
        line.set(
          chosen?.kind === "pick"
            ? describe(chosen)
            : titles.length > 0
              ? `${inWords(titles)} picked.`
              : "Nothing picked.",
        );
      }
      workbench.views.changed(context.id);
    },
    over,
  );

  const stopTheme = workbench.state.on("theme", () => {
    look = lookOf(root, workbench.state.theme());
    drawing.restyle(look);
    remeasure();
    schedule();
  });
  const observer = new ResizeObserver(() => {
    refits = 0;
    place();
    schedule();
  });
  observer.observe(root);
  refreshStrip();
  // A bar's end shows its box in the properties pane.
  furniture.endPressed = (bar, end) =>
    void workbench.commands.execute("app:show-property", { field: `bar:${bar}:${end}` });
  // A subject opened `linked: yes`, as each of two maps side by side, mounts linked until the user unlinks it.
  if (kept.linked ?? context.subject.linked === "yes") link(true, false);

  await source.read();

  return {
    resize() {
      place();
      schedule();
    },
    rest: () => drawing.rest(),
    wake: () => drawing.wake(),
    drawings() {
      return drawing.read();
    },
    properties,
    // A coloured layer's values are as many as its points, megabytes on a charge map: the probe names the layers.
    measures: { values: () => drawing.coloured(), objects: () => drawing.objects(), kept: () => drawing.kept },
    probe() {
      const box = plot.getBoundingClientRect();
      return {
        layers: scene?.head.layers.map((layer) => layer.id) ?? [],
        shown: scene?.head.layers.filter((layer) => shown(layer.id)).map((layer) => layer.id) ?? [],
        triangles: drawing.triangles(),
        outlined: drawing.outlined(),
        edged: drawing.edged(),
        picked:
          scene?.head.layers
            .filter((layer) => (layer.kind === "lines" || layer.kind === "regions") && layer.role === "picked")
            .map((layer) => layer.id) ?? [],
        range: scene ? Object.values(scene.head.bars).map((bar) => [bar.low, bar.high]) : [],
        bars: Object.fromEntries(
          Object.entries(scene?.head.bars ?? {}).map(([name, bar]) => [
            name,
            {
              scale: bar.scale,
              span: bar.span,
              ticks: bar.ticks,
              low: bar.low,
              high: bar.high,
              low_text: bar.low_text,
              high_text: bar.high_text,
              reversed: bar.reversed,
            },
          ]),
        ),
        coloured: drawing.colouredLayers(),
        linked: isPinned(context.id),
        probes: marks?.probes ?? [],
        hovered,
        ruler: ruler === null ? null : { ends: ruler.ends, texts: ruler.texts },
        readout: line.element.textContent,
        cuts: marks?.cuts.map(({ id, axis, at_nm }) => ({ id, axis, at_nm })) ?? [],
        scene: sceneDraws,
        vertices: marks?.vertices?.points ?? null,
        selected: marks?.vertices?.selected ?? [],
        vertexHalf:
          camera === null || !marks?.vertices
            ? null
            : vertexHalf(marks.vertices.points, marks.vertices.closed !== false, camera),
        box,
        places: scene?.head.places ?? [],
        tools: markTools().map(({ id, held }) => ({ id, held: held ?? null })),
        handles: marks?.handles?.map(({ id, axis, at_nm, span_nm }) => ({ id, axis, at_nm, span_nm })) ?? [],
        chosen,
        pending,
        tool,
        outline: reshaping !== null,
        theme: look.theme,
        camera,
        plot: { left: box.left, top: box.top, width: box.width, height: box.height },
        pixels: drawing.pixels,
        frames: drawing.frames,
        shifted: drawing.shifted,
        frameMs: Math.round(drawing.frameMs * 10) / 10,
        // How many canvases the view made: one, kept while it is moved, hidden and shown again, unless it rested.
        canvasCreated: drawing.canvases,
        contextLost: drawing.contextLost,
      };
    },
    dispose() {
      disposed = true;
      unpin(context.id);
      window.clearTimeout(resting);
      if (frameAsked) cancelAnimationFrame(frameAsked);
      if (dragged?.kind === "cut") moving(dragged.id, null);
      observer.disconnect();
      stopGestures();
      element.removeEventListener("pointerleave", leftView);
      stopTheme();
      for (const stop of marksListening.stop) stop();
      root.removeEventListener("keydown", onKey);
      root.removeEventListener("dblclick", onDouble);
      source.dispose();
      drawing.dispose();
    },
  };
}
