// VER-103 (b), (d), (e), (i), (j), (n), (p) to (t) and (x), VER-114 (k), VER-117 (k), VER-125 (d), (i) and (k) and VER-142 (n),
// on the page's side: the shared map over the gallery's recorded scenes. What a map does with the frame about it is
// linked.test.ts's.

import type vtkPolyData from "@kitware/vtk.js/Common/DataModel/PolyData";
import { beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { commands, userEvent } from "vitest/browser";
import { isolines } from "../../plugins/views/map/draw";
import { state } from "../../src/platform/state";
import type { MapHead, Marks } from "../../src/scenes";
import type { Arrays, Field, NamedArray } from "../../src/workbench-api";
import { type Answers, answersOf } from "../answers";
import { drag, frames, middle, press, type Step, saved, scheme } from "../browser";
import { type Mounted, mountView } from "../mount";
import {
  all,
  answering,
  contextOf,
  eventually,
  inked,
  leadsOn,
  makes,
  NEXT,
  one,
  pixels,
  pointerAway,
  probeOf,
  refuseContexts,
  shot,
  still,
  TOPIC,
  takeContext,
  tool,
} from "./helpers";

const HUNDREDTH = 0.01;
/** A point inside the pore's lumen, in nm, where the potential is defined. */
const LUMEN: Point = [1.0, 0.5];
/** A pixel of the map is its table's colour within this of an entry: software WebGL interpolates between entries. */
const NEAR = 12;

type Point = [number, number];

interface Camera {
  centre: Point;
  scale: number;
}

interface BarShown {
  scale: string;
  span: Point;
  ticks: { at: number; text: string }[];
  low: number;
  high: number;
  low_text: string;
  high_text: string;
  reversed: boolean;
}

/** What the map's probe gives of what these tests read. */
interface Probe {
  layers: string[];
  triangles: number;
  picked: string[];
  bars: Record<string, BarShown>;
  coloured: string[];
  linked: boolean;
  hovered: { r_nm: number; z_nm: number; value: number | null; text: string } | null;
  ruler: { ends: Point[]; texts: Record<string, string> | null } | null;
  readout: string;
  cuts: { id: string; axis: string; at_nm: number }[];
  scene: number;
  vertices: Point[] | null;
  selected: number[];
  handles: { id: string; at_nm: number; span_nm: Point }[];
  chosen: Record<string, unknown> | null;
  pending: { at: Point } | null;
  tool: string;
  outline: boolean;
  theme: string;
  camera: Camera;
  plot: { left: number; top: number; width: number; height: number };
  frames: number;
  contextLost: number;
}

let answers: Answers;
beforeEach(async () => {
  await pointerAway();
  answers = await answersOf("gallery/solved");
  // A pointer over the potential's map reads the value under it, wherever it is.
  answers["gallery/value"] = () => answers["gallery/value?quantity=potential&r_nm=1&z_nm=0.5"];
});

const POTENTIAL = "gallery/marks?quantity=potential";
const marksOf = (read: string): Marks => answers[read] as Marks;
const outlined = (): NonNullable<Marks["vertices"]> => marksOf("gallery/marks").vertices as never;
const headOf = (read: string): MapHead => (answers[read] as Arrays).head as unknown as MapHead;

const probe = (view: Mounted): Probe => probeOf<Probe>(view);
/** The map's probe once it is in the window and its camera, plot box and marks stand: a pointer aims by it. */
const settled = async (view: Mounted): Promise<Probe> => {
  one(view, ".np-map").scrollIntoView({ block: "nearest" });
  await still(() => {
    const { camera, plot, vertices, pending, outline } = probe(view);
    return [camera, plot, vertices, pending, outline];
  });
  return probe(view);
};

async function map(source: string, subject: Record<string, string> = {}, size?: Point): Promise<Mounted> {
  const view = await mountView("views:map", { source: `gallery/${source}`, ...subject }, answers, size);
  // The strip holds the marks' tools once the marks are read.
  if (headOf(source === "field" ? `gallery/field?quantity=${subject.quantity}` : `gallery/${source}`).marks)
    await eventually(() => view.element.querySelector("[data-tool='move']")).not.toBeNull();
  return view;
}
const potential = (size?: Point): Promise<Mounted> => map("field", { quantity: "potential" }, size);

const written = (view: Mounted): { name: string; values: Record<string, unknown> }[] =>
  view.writes.map(({ name, values }) => ({ name: name.replace("gallery/", ""), values }));
const round = (value: number, digits = 2): number => Number(value.toFixed(digits));
const hundredths = (value: number): boolean => Math.abs(value / HUNDREDTH - Math.round(value / HUNDREDTH)) < 1e-9;

function near(found: number[], expected: number[], within: number): void {
  expect(found).toHaveLength(expected.length);
  for (const [at, value] of expected.entries())
    expect(Math.abs(found[at] - value), `${found} is not ${expected}`).toBeLessThanOrEqual(within);
}

/** As `near`, of a reading that a draw may still move or have gone for a moment. */
const nears = (read: () => number[], expected: () => number[], within: number): Promise<void> =>
  eventually(() => {
    near(read(), expected(), within);
    return true;
  }).toBe(true) as unknown as Promise<void>;

/** The window's pixel of a point of the plane, from the map's camera and plot box, and the reverse. */
function pixel({ camera, plot }: Probe, [r, z]: Point): { x: number; y: number } {
  return {
    x: plot.left + plot.width / 2 + (r - camera.centre[0]) * camera.scale,
    y: plot.top + plot.height / 2 - (z - camera.centre[1]) * camera.scale,
  };
}
function plane({ camera, plot }: Probe, { x, y }: { x: number; y: number }): Point {
  return [
    camera.centre[0] + (x - plot.left - plot.width / 2) / camera.scale,
    camera.centre[1] - (y - plot.top - plot.height / 2) / camera.scale,
  ];
}
const click = (at: { x: number; y: number }): Promise<void> => commands.mouse([{ do: "click", ...at }]);
const focus = (view: Mounted): void => one(view, ".np-map").focus();
const keys = (typed: string): Promise<void> => userEvent.keyboard(typed);

/** Press the arrows that move a mark from `start` to `end`: 0.1 nm with Shift, else 0.01. */
async function towards(start: number, end: number, more: string, less: string): Promise<void> {
  const steps = Math.round((end - start) / HUNDREDTH);
  const key = steps > 0 ? more : less;
  const tenths = Math.floor(Math.abs(steps) / 10);
  await keys(`{Shift>}${`{${key}}`.repeat(tenths)}{/Shift}${`{${key}}`.repeat(Math.abs(steps) % 10)}`);
}

// -- (b), (i): what is drawn ----------------------------------------------------------------------------------------

test("test_ver103_b_a_field_map_draws_the_scenes_layers_on_one_webgl_canvas_with_every_triangle", async () => {
  const view = await potential();
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  const { layers } = head as unknown as MapHead;
  const [surface] = layers.filter((each) => each.kind === "surface") as unknown as { triangles: string }[];
  await eventually(() => probe(view).frames).toBeGreaterThanOrEqual(1);
  const drawn = probe(view);
  expect(drawn.layers).toEqual(layers.map((each) => each.id));
  expect(drawn.triangles).toBe(arrays[surface.triangles].values.length / 3);
  expect(drawn.contextLost).toBe(0);
  const canvases = all<HTMLCanvasElement>(view, "canvas");
  expect(canvases.map((each) => each.getContext("webgl2") !== null)).toEqual([true]);
  const foreign = performance
    .getEntriesByType("resource")
    .map((each) => each.name)
    .filter((name) => !name.startsWith(`${location.origin}/`) && !/^(blob|data):/.test(name));
  expect(foreign).toEqual([]);
});

test("test_ver124_g_a_scene_read_again_is_sent_none_of_the_arrays_the_map_holds_and_draws_them_all", async () => {
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  head.topics = [TOPIC];
  const view = await potential();
  const { layers } = head as unknown as MapHead;
  const [surface] = layers.filter((each) => each.kind === "surface") as unknown as { values: string }[];
  const drawn = probe(view).triangles;
  expect(view.leftOut).toEqual([[]]);
  // One array changed: it alone is sent.
  arrays[surface.values].values = (arrays[surface.values].values as Float32Array).map((each) => each / 2);
  const before = view.drawn();
  view.changed(TOPIC);
  await eventually(() => view.leftOut.length).toBe(2);
  await eventually(() => view.drawn()).toBeGreaterThan(before);
  expect(view.leftOut[1].sort()).toEqual(
    Object.keys(arrays)
      .filter((each) => each !== surface.values)
      .sort(),
  );
  expect(view.refusal()).toBeNull();
  expect(probe(view).triangles).toBe(drawn);
});

/** Have the topic named, and wait until the map has read its scene again and drawn it. */
async function readAgain(view: Mounted): Promise<void> {
  const { scene } = probe(view);
  const before = view.drawn();
  view.changed(TOPIC);
  await eventually(() => probe(view).scene).toBe(scene + 1);
  await eventually(() => view.drawn()).toBeGreaterThan(before);
}
const measured = <T>(view: Mounted, name: string): T => view.handle.measures?.[name]() as T;

test("test_ver124_g_a_scene_read_again_keeps_the_objects_of_unchanged_layers_and_deletes_the_others", async () => {
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  head.topics = [TOPIC];
  const made = makes();
  const view = await potential();
  const { layers } = head as unknown as MapHead;
  expect(layers.map((each) => each.id)).toEqual(["field", "outline", "mesh"]);
  expect(measured(view, "kept")).toEqual([]);
  const objects = measured<number>(view, "objects");
  // The surface, its contours' casing and core and its table, and each of the two layers of lines.
  expect(objects).toBe(3 + 3 + 3 + 1 + 3 + 3);
  expect(made.all).toHaveLength(objects);

  // Read again as it was: nothing is made and nothing is deleted.
  for (let each = 0; each < 20; each += 1) await readAgain(view);
  expect(measured(view, "kept")).toEqual(["field", "outline", "mesh"]);
  expect(measured(view, "objects")).toBe(objects);
  expect(made.all).toHaveLength(objects);
  expect(made.all.some((each) => each.isDeleted())).toBe(false);

  // The surface's values changed: its ten objects alone are deleted, and as many made.
  const first = [...made.all];
  const [surface] = layers as unknown as { values: string }[];
  arrays[surface.values].values = (arrays[surface.values].values as Float32Array).map((each) => each / 2);
  await readAgain(view);
  expect(measured(view, "kept")).toEqual(["outline", "mesh"]);
  expect(measured(view, "objects")).toBe(objects);
  expect(first.filter((each) => each.isDeleted())).toHaveLength(10);
  expect(made.all.filter((each) => !each.isDeleted())).toHaveLength(objects);

  view.close();
  expect(made.all.filter((each) => !each.isDeleted())).toEqual([]);
});

test("test_ver124_g_a_kept_layer_takes_its_bars_new_range", async () => {
  const { head } = answers["gallery/field?quantity=potential"] as Arrays;
  head.topics = [TOPIC];
  const view = await potential();
  const { bars } = head as unknown as MapHead;
  const [low, high] = bars.field.span;
  Object.assign(bars.field, { low: 2 * low, high: 3 * high, span: [2 * low, 3 * high] });
  await readAgain(view);
  expect(measured(view, "kept")).toContain("field");
  expect(drawnValues(view).field.range).toEqual([2 * low, 3 * high]);
  expect(probe(view).bars.field.span).toEqual([2 * low, 3 * high]);
});

test("test_ver124_g_a_layer_put_before_others_moves_them_and_a_hidden_layer_stays_hidden", async () => {
  const { head } = answers["gallery/field?quantity=potential"] as Arrays;
  head.topics = [TOPIC];
  const made = makes();
  const view = await potential();
  const { layers } = head as unknown as MapHead;
  const outline = made.actors[3];
  await property(view, "layer:outline").set?.(false);
  await readAgain(view);
  expect(measured(view, "kept")).toEqual(["field", "outline", "mesh"]);
  expect(outline.getVisibility()).toBe(false);
  await property(view, "layer:outline").set?.(true);
  await readAgain(view);
  expect(outline.getVisibility()).toBe(true);

  // Each layer stands above the one before it, so the two after the new one are drawn anew, higher.
  const height = (): number =>
    made.actors
      .filter((each) => !each.isDeleted())
      .at(-1)
      ?.getBounds()[4] ?? Number.NaN;
  const before = height();
  layers.splice(1, 0, { ...layers[1], id: "again", title: "Again" });
  await readAgain(view);
  expect(measured(view, "kept")).toEqual(["field"]);
  expect(outline.isDeleted()).toBe(true);
  expect(height()).toBeGreaterThan(before);
});

test("test_ver124_g_the_isolines_of_a_linear_field_stand_at_their_levels_however_many_they_are", () => {
  // f = r on a grid of n by n unit squares, each cut in two: each level strictly between two grid lines crosses all
  // 2n triangles of its column, in segments that together span the grid's height once.
  const n = 40;
  const points = new Float32Array(2 * (n + 1) ** 2);
  const triangles: number[] = [];
  for (let j = 0; j <= n; j += 1) {
    for (let i = 0; i <= n; i += 1) {
      const at = j * (n + 1) + i;
      points.set([i, j], 2 * at);
      if (i < n && j < n) triangles.push(at, at + 1, at + n + 2, at, at + n + 2, at + n + 1);
    }
  }
  const values = Float32Array.from({ length: (n + 1) ** 2 }, (_, at) => points[2 * at]);
  const levels = Array.from({ length: n }, (_, k) => k + 0.5);
  const lines = isolines(points, Uint32Array.from(triangles), values, levels);
  expect(lines).toHaveLength(4 * 2 * n * n);
  const spanned = new Map<number, number>();
  for (let k = 0; k < lines.length; k += 4) {
    expect(lines[k]).toBe(lines[k + 2]);
    spanned.set(lines[k], (spanned.get(lines[k]) ?? 0) + Math.abs(lines[k + 3] - lines[k + 1]));
  }
  expect([...spanned]).toEqual(levels.map((level) => [level, n]));
});

/** How many of the canvas's pixels are near the dark table alone, and near the light one alone. */
async function shares(view: Mounted): Promise<{ dark: number; light: number }> {
  const { arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  const { data, width, height } = await shot(one(view, "canvas"));
  const close = (table: ArrayLike<number>, at: number): boolean => {
    for (let row = 0; row < table.length; row += 4) {
      const away =
        Math.abs(data[at] - table[row]) +
        Math.abs(data[at + 1] - table[row + 1]) +
        Math.abs(data[at + 2] - table[row + 2]);
      if (away <= NEAR) return true;
    }
    return false;
  };
  const found = { dark: 0, light: 0 };
  for (let y = 0; y < height; y += 3) {
    for (let x = 0; x < width; x += 3) {
      const at = 4 * (y * width + x);
      const dark = close(arrays["bar.field.dark"].values as ArrayLike<number>, at);
      const light = close(arrays["bar.field.light"].values as ArrayLike<number>, at);
      if (dark && !light) found.dark += 1;
      if (light && !dark) found.light += 1;
    }
  }
  return found;
}

test("test_ver103_i_in_the_dark_theme_the_map_colours_by_the_scenes_dark_table", { tags: ["ci"] }, async () => {
  const { arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  expect(arrays["bar.field.light"].values).not.toEqual(arrays["bar.field.dark"].values);
  await scheme("dark");
  const dark = await potential();
  expect(probe(dark).theme).toBe("dark");
  const inDark = await shares(dark);
  expect(inDark.dark).toBeGreaterThan(20 * Math.max(inDark.light, 1));
  await scheme("light");
  const light = await potential();
  expect(probe(light).theme).toBe("light");
  const inLight = await shares(light);
  expect(inLight.light).toBeGreaterThan(20 * Math.max(inLight.dark, 1));
});

// -- VER-125 (k): the contours -------------------------------------------------------------------------------------

/** The contrast of two colours, each channel in 0 to 255, as WCAG 2.2 defines it. */
function contrast(a: number[], b: number[]): number {
  const luminance = (colour: number[]): number => {
    const [r, g, blue] = colour.map((channel) => {
      const share = channel / 255;
      return share <= 0.04045 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * blue;
  };
  const [low, high] = [luminance(a), luminance(b)].sort((one, other) => one - other);
  return (high + 0.05) / (low + 0.05);
}

/** A colour's token as the page holds it, `#rrggbb`. */
const token = (name: string): number[] =>
  [1, 3, 5].map((at) =>
    Number.parseInt(
      getComputedStyle(document.documentElement)
        .getPropertyValue(name)
        .trim()
        .slice(at, at + 2),
      16,
    ),
  );

test("test_ver125_k_a_contour_is_the_ink_between_the_canvass_ground_in_each_theme_over_any_fill", async () => {
  const view = await potential();
  for (const id of ["outline", "mesh"]) await property(view, `layer:${id}`).set?.(false);
  for (const theme of ["light", "dark"] as const) {
    await scheme(theme);
    await eventually(() => probe(view).theme).toBe(theme);
    await settled(view);
    const [ink, ground] = [token("--canvas-plot-ink"), token("--canvas-plot")];
    // On any fill, one of the two then holds the root of their contrast: 3:1 (WCAG 2.2 1.4.11).
    expect(Math.sqrt(contrast(ink, ground))).toBeGreaterThanOrEqual(3);
    const { data, width, height } = await shot(one(view, "canvas"));
    const is = (at: number, colour: number[]): boolean =>
      colour.every((channel, k) => Math.abs(data[4 * at + k] - channel) <= 2);
    // A pixel of the line with the casing's beside it, whole or past the one the two share, and beyond that the fill.
    // The plot's own frame, drawn in the same two colours, stands within the inset.
    const inset = 10;
    let crossed = 0;
    for (let y = inset; y < height - inset; y += 1)
      for (let x = inset; x < width - inset; x += 1) {
        const at = y * width + x;
        if (!is(at, ink)) continue;
        for (const step of [1, -1, width, -width])
          if ([1, 2].some((k) => is(at + k * step, ground)) && !is(at + 5 * step, ground)) crossed += 1;
      }
    expect(crossed).toBeGreaterThan(20);
  }
});

// -- VER-124 (h): a grid as an image ---------------------------------------------------------------------------------

/** Have the gallery's map of scales hold one grid of 3 by 2 cells, six different values with one of none, from r = 1 to 4. */
function smallGrid(r: number[]): Arrays {
  const scene = answers["gallery/scales"] as Arrays;
  const { arrays } = scene;
  const head = scene.head as unknown as MapHead;
  const given: Record<string, number[]> = {
    "grid.r": r,
    "grid.z": [-1, 0, 1],
    // A row for each z, from the lowest.
    "grid.values": [0.05, 0.25, 0.45, 0.65, Number.NaN, 0.95],
  };
  for (const [name, values] of Object.entries(given)) arrays[name].values = Float32Array.from(values);
  arrays["grid.r"].shape = [4];
  arrays["grid.z"].shape = [3];
  arrays["grid.values"].shape = [2, 3];
  head.layers = head.layers.filter((each) => each.kind === "grid");
  Object.assign(head.bars.grid, { low: 0, high: 1, span: [0, 1] });
  head.window_nm = [1, 4, -1, 1];
  head.topics = [TOPIC];
  return scene;
}

/** The map as drawn now: the colour of the pixel at a point, `across` pixels to its right. */
async function colours(view: Mounted): Promise<(point: Point, across?: number) => number[]> {
  const { plot } = probe(view);
  const [drawing] = view.handle.drawings?.() ?? [];
  const { data, width } = await pixels(await (await fetch(drawing.image)).blob());
  const scale = width / plot.width;
  return (point, across = 0) => {
    const { x, y } = pixel(probe(view), point);
    const at = 4 * (Math.floor((y - plot.top) * scale) * width + Math.floor((x - plot.left) * scale) + across);
    return [...data.subarray(at, at + 3)];
  };
}

/** Check that the pixel at each cell's centre is its bar's colour for its value, and at a cell of none the canvas's. */
async function cellsDrawn(view: Mounted, { head, arrays }: Arrays): Promise<void> {
  const { grid } = (head as unknown as MapHead).bars;
  const { theme } = probe(view);
  const table = arrays[theme === "dark" ? grid.dark : grid.light].values;
  const [low, high] = grid.span;
  const colourAt = await colours(view);
  const [r, z, values] = ["grid.r", "grid.z", "grid.values"].map((each) => arrays[each].values as Float32Array);
  // Outside the grid the canvas alone is drawn.
  const canvas = colourAt([4 + 2 / probe(view).camera.scale, 0.5]);
  const found: number[][] = [];
  const expected: number[][] = [];
  for (let j = 0; j < z.length - 1; j += 1) {
    for (let i = 0; i < r.length - 1; i += 1) {
      const value = values[j * (r.length - 1) + i];
      const row = Math.min(255, Math.max(0, Math.floor((256 * (value - low)) / (high - low))));
      found.push(colourAt([(r[i] + r[i + 1]) / 2, (z[j] + z[j + 1]) / 2]));
      expected.push(
        Number.isNaN(value) ? canvas : [table[4 * row], table[4 * row + 1], table[4 * row + 2]].map(Number),
      );
    }
  }
  expect(found).toEqual(expected);
  // Six cells of six colours, so that no turn or mirror of the image passes.
  expect(new Set(found.map(String)).size).toBe(6);
}

for (const [cut, largest, r, cells] of [
  ["one_rectangle", null, [1, 2, 3, 4], [1]],
  ["tiles_where_a_texture_holds_two_cells", 2, [1, 2, 3, 4], [1, 1]],
  // A difference's cells are small over the pore and large beyond it. Cut at every edge, its map holds a million
  // rectangles.
  ["one_rectangle_for_each_size_of_cell", null, [1, 1.5, 2, 4], [2]],
  // Stretched evenly, the second cell's centre would show the first's value and the third's the second's.
  ["cells_at_their_own_edges_where_they_differ_in_size", null, [1, 1.2, 1.6, 4], [3]],
] as const) {
  test(`test_ver124_h_a_grid_is_drawn_as_${cut}_with_a_texel_for_each_cell`, async () => {
    await scheme("light");
    const scene = smallGrid([...r]);
    const made = makes();
    if (largest !== null) {
      const real = WebGL2RenderingContext.prototype.getParameter;
      const spy = vi.spyOn(WebGL2RenderingContext.prototype, "getParameter").mockImplementation(function (
        this: WebGL2RenderingContext,
        name,
      ) {
        return name === this.MAX_TEXTURE_SIZE ? largest : real.call(this, name);
      });
      onTestFinished(() => void spy.mockRestore());
    }
    // Wider than the grid, so that the canvas shows beside it.
    const view = await map("scales", {}, [900, 420]);
    await settled(view);
    const rectangles = cells.length;
    const drawn = made.actors.map((actor) =>
      (actor.getMapper()?.getInputData() as vtkPolyData | undefined)?.getNumberOfCells(),
    );
    expect(drawn).toEqual(cells);
    for (const actor of made.actors) expect(actor.getTextures()).toHaveLength(1);
    expect(probe(view).theme).toBe("light");
    await cellsDrawn(view, scene);

    // The bar's range and the theme colour the same texture again.
    Object.assign((scene.head as unknown as MapHead).bars.grid, { high: 2, span: [0, 2] });
    await readAgain(view);
    await cellsDrawn(view, scene);
    await scheme("dark");
    await eventually(() => probe(view).theme).toBe("dark");
    await cellsDrawn(view, scene);
    expect(measured(view, "kept")).toEqual(["grid"]);
    expect(made.actors).toHaveLength(rectangles);
    expect(measured(view, "objects")).toBe(4 * rectangles);
  });
}

test("test_ver114_k_a_grids_contour_is_the_ink_over_its_cells_in_each_theme_and_a_mark_on_its_bar", async () => {
  // Sent and not drawn, a difference's contours are a switch that does nothing.
  await scheme("light");
  const scene = smallGrid([1, 2, 3, 4]);
  const head = scene.head as unknown as MapHead;
  const [layer] = head.layers;
  if (layer.kind !== "grid") throw new Error("the map holds no grid");
  // One line, at r = 2.25 over the grid's whole height.
  const values = Float32Array.from([2.25, -1, 2.25, 1]);
  scene.arrays.lines = { name: "lines", key: "lines", dtype: "float32", shape: [2, 2], values };
  layer.contours = { levels: [0.5], texts: ["0.5"], lines: "lines" };
  const view = await map("scales", {}, [900, 420]);
  await settled(view);
  /** Whether a pixel within 2 of the line's place is the ink. */
  const crossed = async (): Promise<boolean> => {
    const ink = token("--canvas-plot-ink");
    const colourAt = await colours(view);
    return [-2, -1, 0, 1, 2].some((step) =>
      colourAt([2.25, -0.4], step).every((channel, k) => Math.abs(channel - ink[k]) <= 2),
    );
  };
  for (const theme of ["light", "dark"] as const) {
    await scheme(theme);
    await eventually(() => probe(view).theme).toBe(theme);
    await settled(view);
    expect(await crossed(), theme).toBe(true);
  }
  expect(all(view, ".np-map-bar-level")).toHaveLength(1);
  layer.contours = null;
  await readAgain(view);
  await settled(view);
  expect(await crossed()).toBe(false);
  expect(all(view, ".np-map-bar-level")).toHaveLength(0);
});

test("test_ver124_h_cells_of_two_sizes_0_3_percent_apart_are_drawn_as_two_rectangles", async () => {
  // A box that fits at the close-up's spacing rounds each part's cells on its own. Read as one uneven part, the map was
  // cut at every edge: half a million rectangles.
  const scene = smallGrid([1, 2, 3, 4]);
  const { arrays } = scene;
  const edges = Array.from({ length: 401 }, (_, k) => 1 + 0.0075 * (Math.min(k, 200) + 1.003 * Math.max(0, k - 200)));
  arrays["grid.r"].values = Float32Array.from(edges);
  arrays["grid.r"].shape = [401];
  arrays["grid.values"].values = Float32Array.from({ length: 800 }, (_, k) => (k % 7) / 7);
  arrays["grid.values"].shape = [2, 400];
  const made = makes();
  await settled(await map("scales", {}, [900, 420]));
  const [data] = made.actors.map((actor) => actor.getMapper()?.getInputData() as vtkPolyData);
  expect(data.getNumberOfCells()).toBe(2);
  const across = [...data.getPoints().getData()].filter((_, at) => at % 3 === 0);
  expect([...new Set(across)]).toEqual([...Float32Array.of(edges[0], edges[200], edges[400])]);
});

// -- VER-124 (i), (j): the graphics memory given up and taken back ------------------------------------------------------

test("test_ver124_j_a_map_whose_context_the_browser_took_is_drawn_again", async () => {
  const made = makes();
  const view = await potential();
  await press(() => tool(view, "zoom-in"));
  const { camera, triangles } = await settled(view);
  const ink = await inked(view);
  expect(ink).toBeGreaterThan(1000);
  const old = one(view, "canvas");
  const before = view.drawn();
  const asked = view.asked.length;
  takeContext(view);
  await eventually(() => probe(view).contextLost).toBe(1);
  await eventually(() => view.drawn()).toBeGreaterThan(before);
  expect(one(view, "canvas")).not.toBe(old);
  expect(all(view, "canvas")).toHaveLength(1);
  expect(contextOf(view).isContextLost()).toBe(false);
  expect(probe(view).camera).toEqual(camera);
  expect(probe(view).triangles).toBe(triangles);
  expect(await inked(view)).toBe(ink);
  expect(view.asked).toHaveLength(asked);
  expect(made.all.filter((each) => !each.isDeleted())).toHaveLength(measured(view, "objects"));
});

test("test_ver124_i_a_map_that_rests_draws_nothing_and_wakes_to_the_newest_scene_theme_and_camera", async () => {
  await scheme("light");
  const { head } = answers["gallery/field?quantity=potential"] as Arrays;
  head.topics = [TOPIC];
  const made = makes();
  const view = await potential();
  await press(() => tool(view, "zoom-in"));
  const { camera } = await settled(view);
  const context = contextOf(view);
  view.handle.rest?.();
  expect(context.isContextLost()).toBe(true);
  expect(all(view, "canvas")).toHaveLength(0);
  expect(made.all.filter((each) => !each.isDeleted())).toEqual([]);

  // A scene of one layer less, the theme and a layer hidden arrive while it rests: each is held.
  const { frames: drawn, scene } = probe(view);
  const { layers } = head as unknown as MapHead;
  layers.splice(2, 1);
  view.changed(TOPIC);
  await eventually(() => probe(view).scene).toBe(scene + 1);
  await scheme("dark");
  await eventually(() => probe(view).theme).toBe("dark");
  await property(view, "layer:outline").set?.(false);
  await frames(3);
  expect(probe(view).frames).toBe(drawn);
  expect(all(view, "canvas")).toHaveLength(0);
  expect(view.refusal()).toBeNull();

  const asked = view.asked.length;
  view.handle.wake?.();
  view.handle.resize?.();
  await eventually(() => probe(view).frames).toBeGreaterThan(drawn);
  expect(probe(view).camera).toEqual(camera);
  expect(probe(view).contextLost).toBe(0);
  expect(measured(view, "kept")).toEqual([]);
  const live = made.actors.filter((each) => !each.isDeleted());
  expect(live.map((each) => each.getVisibility())).toEqual([true, true, true, false]);
  const { dark, light } = await shares(view);
  expect(dark).toBeGreaterThan(20 * Math.max(light, 1));
  expect(view.asked).toHaveLength(asked);
  // Woken again, as a view moved or resized is, it makes nothing.
  view.handle.wake?.();
  expect(made.all.filter((each) => !each.isDeleted())).toHaveLength(measured(view, "objects"));
});

test("test_ver124_j_a_map_given_no_context_as_it_wakes_is_drawn_when_it_is_next_shown_or_read", async () => {
  const { head } = answers["gallery/field?quantity=potential"] as Arrays;
  head.topics = [TOPIC];
  const view = await potential();
  await settled(view);
  const ink = await inked(view);
  for (const next of [() => view.handle.wake?.(), () => view.changed(TOPIC)]) {
    view.handle.rest?.();
    const given = refuseContexts();
    view.handle.wake?.();
    expect(view.refusal()).toContain("no graphics memory");
    expect(all(view, "canvas")).toHaveLength(0);
    given();
    const { frames: drawn } = probe(view);
    next();
    await eventually(() => probe(view).frames).toBeGreaterThan(drawn);
    expect(view.refusal()).toBeNull();
    expect(await inked(view)).toBe(ink);
  }
});

test("test_ver124_j_contexts_taken_one_after_another_are_made_two_seconds_apart", { tags: ["ci"] }, async () => {
  const view = await potential();
  await settled(view);
  const madeAt: number[] = [];
  const observer = new MutationObserver((changes) => {
    if (changes.some(({ addedNodes }) => [...addedNodes].some((each) => each instanceof HTMLCanvasElement)))
      madeAt.push(performance.now());
  });
  observer.observe(view.element, { childList: true, subtree: true });
  onTestFinished(() => observer.disconnect());
  // The first is given back at once, each later one no sooner than 2 s after the one before it.
  for (let taken = 1; taken <= 3; taken += 1) {
    takeContext(view);
    await expect.poll(() => madeAt.length, { timeout: 5000 }).toBe(taken);
  }
  expect(madeAt).toHaveLength(3);
  // A timer may end a millisecond early by the page's clock.
  for (const each of [1, 2]) expect(madeAt[each] - madeAt[each - 1]).toBeGreaterThan(1990);
});

test("test_ver124_i_a_picture_asked_for_as_a_map_goes_to_rest_ends_and_the_next_is_saved", async () => {
  const view = await potential();
  await settled(view);
  const files = saved();
  // The first picture's words in the readout lay the map out again.
  tool(view, "save-png").click();
  await eventually(() => files.length).toBe(1);
  await settled(view);
  tool(view, "save-png").click();
  view.handle.rest?.();
  await eventually(() => files.length).toBe(2);
  view.handle.wake?.();
  tool(view, "save-png").click();
  await eventually(() => files.length).toBe(3);
  const [asked, next] = await Promise.all(files.slice(1).map(({ blob }) => pixels(blob)));
  expect(asked.data).toHaveLength(next.data.length);
  expect(asked.data.every((each, k) => each === next.data[k])).toBe(true);
});

// -- (d), (e), (j): the marks moved ---------------------------------------------------------------------------------

/** The field `id` of the view's properties. */
function property(view: Mounted, id: string): Field {
  const fields = view.handle.properties?.().sections.flatMap((each) => each.fields ?? []) ?? [];
  const found = fields.find((each) => each.id === id);
  if (found === undefined) throw new Error(`the properties hold no ${id}`);
  return found;
}

test("test_ver125_o_a_range_typed_in_a_unit_the_bar_no_longer_has_is_dropped_and_its_colour_map_kept", async () => {
  const read = "gallery/field?quantity=potential";
  const { head } = answers[read] as Arrays;
  head.topics = [TOPIC];
  const { bars } = head as unknown as MapHead;
  const sent: Record<string, unknown>[] = [];
  answers["gallery/field"] = (parameters: Record<string, unknown>) => {
    sent.push(parameters);
    return answers[read];
  };
  const view = await potential();
  const set = async (id: string, value: string): Promise<Record<string, unknown> | undefined> => {
    const before = sent.length;
    await property(view, `bar:field:${id}`).set?.(value);
    await eventually(() => sent.length).toBeGreaterThan(before);
    return sent.at(-1);
  };
  const { unit, low, high } = bars.field;
  await set("palette", "viridis");
  await set("scale", "symlog");
  await set("width", "0.5");
  expect(await set("high", "7")).toMatchObject({
    "field.palette": "viridis",
    "field.low": low,
    "field.high": 7,
    "field.width": 0.5,
    "field.unit": unit,
  });
  await eventually(() => property(view, "bar:field:high").changed).toBe("value");

  // The bar reads in another unit: a read names the old one, and the boxes hold the bar's own ends.
  Object.assign(bars.field, { unit: "kV", low: low / 1000, high: high / 1000 });
  await readAgain(view);
  for (const id of ["low", "high", "width"]) expect(property(view, `bar:field:${id}`).changed).toBeUndefined();
  expect(property(view, "bar:field:palette").value).toBe("viridis");

  const next = await set("high", "9");
  expect(next).toMatchObject({
    "field.palette": "viridis",
    "field.scale": "symlog",
    "field.low": low / 1000,
    "field.high": 9,
    "field.unit": "kV",
  });
  expect(next).not.toHaveProperty(["field.width"]);
});

test("test_ver125_d_a_bar_centred_on_zero_offers_no_log_and_a_log_chosen_before_is_not_its_scale", async () => {
  const read = "gallery/field?quantity=potential";
  const { head } = answers[read] as Arrays;
  head.topics = [TOPIC];
  const { bars } = head as unknown as MapHead;
  const sent: Record<string, unknown>[] = [];
  answers["gallery/field"] = (parameters: Record<string, unknown>) => {
    sent.push(parameters);
    return answers[read];
  };
  const view = await potential();
  const offered = (): string[] => (property(view, "bar:field:scale").choices ?? []).map((each) => each.value);
  expect(offered()).toEqual(["linear", "log", "symlog"]);
  // The two in one read: the logarithmic scale alone is a recorded answer.
  await property(view, "bar:field:palette").set?.("viridis");
  await eventually(() => sent.length).toBe(1);
  await property(view, "bar:field:scale").set?.("log");
  await eventually(() => sent.at(-1)).toMatchObject({ "field.scale": "log" });
  await eventually(() => property(view, "bar:field:scale").value).toBe("log");

  // The view now draws a difference, whose bar the server gives on a symmetric log.
  Object.assign(bars.field, { scale: "symlog", scales: ["linear", "symlog"] });
  await readAgain(view);
  expect(offered()).toEqual(["linear", "symlog"]);
  expect(property(view, "bar:field:scale").value).toBe("symlog");
  // Its linear width is typed on the scale drawn, and is sent.
  await property(view, "bar:field:width").set?.("0.5");
  await eventually(() => sent.at(-1)).toMatchObject({ "field.width": 0.5, "field.unit": bars.field.unit });
});

test("test_ver103_d_a_cut_moved_by_a_typed_value_an_arrow_and_a_drag_stands_where_it_was_written", async () => {
  const view = await potential();
  answering<{ at_nm: number }>(answers, view, "move-cut", ({ at_nm }) => {
    marksOf(POTENTIAL).cuts[0].at_nm = at_nm;
  });
  const cut = (): number => probe(view).cuts[0].at_nm;
  const sent = (): number[] => {
    expect(view.writes.map(({ name, values: { at_nm: _at, ...rest } }) => ({ name, ...rest }))).toEqual(
      view.writes.map(() => ({ name: "gallery/move-cut", id: "c1", axis: "r" })),
    );
    return view.writes.map(({ values }) => values.at_nm as number);
  };
  await property(view, "cut:c1").set?.("1.23");
  await eventually(cut).toBe(1.23);
  expect(sent()).toEqual([1.23]);

  focus(view);
  await keys("]");
  expect(probe(view).chosen).toEqual({ kind: "cut", id: "c1" });
  await keys("{ArrowRight}{Shift>}{ArrowRight}{/Shift}");
  await eventually(cut).toBe(1.34);
  expect(sent()).toEqual([1.23, 1.24, 1.34]);
  await keys("{Escape}");

  // While it is dragged the line follows the pointer, and nothing is written till the release.
  let start = pixel(await settled(view), [1.34, LUMEN[1]]);
  const to = { x: start.x + 20, y: start.y };
  await commands.mouse([{ do: "move", ...start }, { do: "down" }, { do: "move", ...to, steps: 4 }]);
  const x = (): number =>
    Number(one(view, "[data-cut='c1'] line.np-map-mark").getAttribute("x1")) +
    one(view, ".np-map-plot").getBoundingClientRect().left;
  await nears(
    () => [x()],
    () => [to.x],
    0.5,
  );
  expect(sent()).toHaveLength(3);
  await commands.mouse([{ do: "up" }]);
  await eventually(sent).toHaveLength(4);
  await eventually(cut).toBe(sent()[3]);
  expect(cut()).not.toBe(1.34);

  const before = await settled(view);
  start = pixel(before, [cut(), LUMEN[1]]);
  await drag(start, { x: 57, y: 3 });
  await eventually(sent).toHaveLength(5);
  await eventually(cut).toBe(sent()[4]);
  expect(cut()).not.toBe(before.cuts[0].at_nm);
  expect(sent().every(hundredths)).toBe(true);
  near([cut()], [plane(before, { x: start.x + 57, y: start.y })[0]], HUNDREDTH);
});

/** Open the outline's map, its writes that choose and move a vertex answered. */
async function outline(): Promise<Mounted> {
  const view = await map("outline");
  await eventually(() => probe(view).vertices).not.toBeNull();
  answering<{ index: number | null }>(answers, view, "choose-vertex", ({ index }) => {
    outlined().chosen = index;
    outlined().selected = index === null ? [] : [index];
  });
  answering<{ index: number; r_nm: number; z_nm: number }>(answers, view, "move-vertex", ({ index, r_nm, z_nm }) => {
    outlined().points[index] = [r_nm, z_nm];
  });
  return view;
}

async function chooseFirst(view: Mounted): Promise<void> {
  focus(view);
  await keys("]]");
  await eventually(() => probe(view).chosen).toEqual({ kind: "vertex", index: 0 });
  await eventually(() => outlined().chosen).toBe(0);
}

test("test_ver103_e_an_outlines_vertex_moved_by_an_arrow_and_a_drag_is_written_and_drawn_there", {
  tags: ["ci"],
}, async () => {
  const view = await outline();
  const before = structuredClone(outlined().points);
  const moves = () => written(view).filter(({ name }) => name === "move-vertex");
  const drawn = async (index: number, point: Point): Promise<void> => {
    await eventually(() => probe(view).vertices?.[index]).toEqual(point);
    await nears(
      () => Object.values(middle(one(view, `[data-vertex='${index}']`))),
      () => Object.values(pixel(probe(view), point)),
      0.5,
    );
  };
  const scene = probe(view).scene;
  await chooseFirst(view);
  await keys("{ArrowRight}");
  const moved: Point = [round(before[0][0] + HUNDREDTH), before[0][1]];
  await eventually(() => probe(view).vertices?.[0]).toEqual(moved);
  expect(moves()).toEqual([{ name: "move-vertex", values: { index: 0, r_nm: moved[0], z_nm: moved[1] } }]);
  await settled(view);
  await drawn(0, moved);
  await keys("{Escape}");
  // The corner's write has the scene read again, and a map fitted to its window fits again to the one read back.
  await eventually(() => probe(view).scene).toBeGreaterThan(scene);

  const held = await settled(view);
  const start = pixel(held, before[1]);
  await drag(start, { x: -40, y: 25 });
  await eventually(() => moves()).toHaveLength(2);
  const { index, r_nm, z_nm } = moves()[1].values as { index: number; r_nm: number; z_nm: number };
  expect(index).toBe(1);
  expect([r_nm, z_nm].every(hundredths)).toBe(true);
  near([r_nm, z_nm], plane(held, { x: start.x - 40, y: start.y + 25 }), HUNDREDTH);
  // The marks' outline, drawn while the corner moved, gives way to the scene's once read.
  await eventually(() => probe(view).outline).toBe(false);
  await settled(view);
  await drawn(1, [r_nm, z_nm]);
  await eventually(() => all(view, "[data-outline]")).toHaveLength(0);
});

const handled = (): NonNullable<Marks["handles"]> => marksOf("gallery/handle-marks").handles as never;

/** Open the map of two regions and two handles, its writes answered. */
async function regions(): Promise<Mounted> {
  const view = await mountView("views:map", { source: "gallery/regions" }, answers);
  await eventually(() => probe(view).handles).toHaveLength(2);
  answering<{ id: string; at_nm: number }>(answers, view, "move-handle", ({ id, at_nm }) => {
    for (const each of handled()) if (each.id === id) each.at_nm = at_nm;
  });
  return view;
}

test("test_ver103_j_a_handle_moved_by_an_arrow_a_click_and_a_drag_is_written_along_its_axis", async () => {
  const view = await regions();
  const before = structuredClone(handled());
  const at = (index: number): number => probe(view).handles[index].at_nm;
  const grip = (id: string): { x: number; y: number } => middle(one(view, `[data-handle='${id}'] rect`));
  const last = () => written(view).at(-1);
  focus(view);
  await keys("]");
  expect(probe(view).chosen).toEqual({ kind: "handle", id: "face" });
  await keys("{ArrowUp}{Shift>}{ArrowUp}{/Shift}");
  const moved = round(before[0].at_nm + 0.11);
  await eventually(() => at(0)).toBe(moved);
  expect(last()).toEqual({ name: "move-handle", values: { source: "gallery", id: "face", at_nm: moved } });
  expect(probe(view).handles[0].span_nm).toEqual(before[0].span_nm);
  await nears(
    () => [grip("face").y],
    () => [pixel(probe(view), [0, moved]).y],
    0.5,
  );

  // Under *Move*, by its key, a click moves the chosen handle to it, along its axis alone.
  await keys("m");
  expect(probe(view).tool).toBe("move");
  const aimed = await settled(view);
  const to = pixel(aimed, [1.0, -1.0]);
  await click(to);
  await eventually(() => at(0)).not.toBe(moved);
  await eventually(last).toEqual({ name: "move-handle", values: { source: "gallery", id: "face", at_nm: at(0) } });
  expect(hundredths(at(0))).toBe(true);
  near([at(0)], [plane(aimed, to)[1]], HUNDREDTH);
  await keys("{Escape}");

  const held = await settled(view);
  const start = await still(() => grip("edge"));
  await drag(start, { x: -30, y: 20 });
  await eventually(() => last()?.values.id).toBe("edge");
  await eventually(() => at(1)).toBe(last()?.values.at_nm);
  expect(at(1)).not.toBe(before[1].at_nm);
  expect(last()).toEqual({ name: "move-handle", values: { source: "gallery", id: "edge", at_nm: at(1) } });
  expect(hundredths(at(1))).toBe(true);
  near([at(1)], [plane(held, { x: start.x - 30, y: start.y })[0]], HUNDREDTH);
  expect(probe(view).handles[1].span_nm).toEqual(before[1].span_nm);
  await nears(
    () => [grip("edge").x],
    () => [pixel(probe(view), [at(1), 0]).x],
    0.5,
  );
});

test("test_ver103_j_a_region_chosen_by_keys_is_picked", async () => {
  const view = await regions();
  answering<{ id: string }>(answers, view, "pick-region", ({ id }) => {
    for (const each of headOf("gallery/regions").layers)
      if (each.kind === "regions") each.role = each.pick === id ? "picked" : "domain";
    return id;
  });
  const right = { kind: "pick", id: "right" };
  focus(view);
  for (let each = 0; each < 4 && JSON.stringify(probe(view).chosen) !== JSON.stringify(right); each += 1)
    await keys("]");
  expect(probe(view).chosen).toEqual(right);
  await keys("{Enter}");
  await eventually(() => probe(view).picked).toEqual(["region-right"]);
  expect(written(view)).toEqual([{ name: "pick-region", values: { source: "gallery", id: "right" } }]);
});

// -- (n): an outline's vertices -------------------------------------------------------------------------------------

test("test_ver103_n_a_vertex_chosen_by_keys_is_written", async () => {
  const view = await outline();
  await chooseFirst(view);
  expect(written(view).at(-1)).toEqual({ name: "choose-vertex", values: { index: 0 } });
});

test("test_ver103_n_the_scenes_chosen_vertex_is_drawn_chosen", async () => {
  const view = await outline();
  outlined().chosen = 2;
  view.changed(TOPIC);
  await eventually(() => probe(view).chosen).toEqual({ kind: "vertex", index: 2 });
  expect(view.writes).toEqual([]);
});

const between = (a: Point, b: Point): Point => [round((a[0] + b[0]) / 2), round((a[1] + b[1]) / 2)];

/** Answer an insertion on an edge with a vertex at its middle, chosen, and a removal with none chosen. */
function inserting(view: Mounted): void {
  answering<{ edge: number }>(answers, view, "insert-vertex", ({ edge }) => {
    const { points } = outlined();
    points.splice(edge + 1, 0, between(points[edge], points[(edge + 1) % points.length]));
    outlined().chosen = edge + 1;
  });
  answering<{ index: number }>(answers, view, "remove-vertex", ({ index }) => {
    outlined().points.splice(index, 1);
    outlined().chosen = null;
  });
}

test("test_ver103_n_insert_writes_the_chosen_vertexs_edge_and_delete_the_vertex", async () => {
  const view = await outline();
  inserting(view);
  const before = structuredClone(outlined().points);
  await chooseFirst(view);
  await keys("{Insert}");
  await eventually(() => probe(view).vertices).toEqual([before[0], between(before[0], before[1]), ...before.slice(1)]);
  expect(written(view).at(-1)).toEqual({ name: "insert-vertex", values: { edge: 0 } });
  await eventually(() => probe(view).chosen).toEqual({ kind: "vertex", index: 1 });
  await keys("{Delete}");
  await eventually(() => probe(view).vertices).toEqual(before);
  expect(written(view).at(-1)).toEqual({ name: "remove-vertex", values: { index: 1 } });
});

test("test_ver103_n_a_double_click_on_an_edge_writes_that_edge", async () => {
  const view = await outline();
  inserting(view);
  const before = structuredClone(outlined().points);
  const held = await settled(view);
  const [a, b] = [pixel(held, before[2]), pixel(held, before[3])];
  await commands.mouse([{ do: "double", x: a.x + (b.x - a.x) / 3, y: a.y + (b.y - a.y) / 3 }]);
  const inserted = [...before.slice(0, 3), between(before[2], before[3]), ...before.slice(3)];
  await eventually(() => probe(view).vertices).toEqual(inserted);
  expect(written(view)).toEqual([{ name: "insert-vertex", values: { edge: 2 } }]);
});

test("test_ver103_n_a_scene_of_another_window_is_fitted_again_while_the_view_is_fitted", async () => {
  const view = await outline();
  focus(view);
  await keys("0");
  const { scale } = (await settled(view)).camera;
  const head = headOf("gallery/outline");
  const [r0, r1, z0, z1] = head.window_nm;
  // Grown to twice its size about its middle.
  const [r, z] = [(r1 - r0) / 2, (z1 - z0) / 2];
  head.window_nm = [r0 - r, r1 + r, z0 - z, z1 + z];
  view.changed(TOPIC);
  await eventually(() => probe(view).camera.scale).toBeLessThan(0.9 * scale);
  near([probe(view).camera.scale / (scale / 2)], [1], 1e-9);
  head.window_nm = [r0, r1, z0, z1];
  view.changed(TOPIC);
  await eventually(() => probe(view).camera.scale).toBeGreaterThan(0.9 * scale);
});

// -- (p): a bar's ends ----------------------------------------------------------------------------------------------

/** WCAG 2.2's 1.4.12: the text spacing a reader may set, which no text may lose under. */
function spaced(): void {
  const style = document.createElement("style");
  style.textContent =
    "* { line-height: 1.5 !important; letter-spacing: 0.12em !important; word-spacing: 0.16em !important; } " +
    "p { margin-bottom: 2em !important; }";
  document.head.append(style);
  onTestFinished(() => style.remove());
}

/** Write the deployed charge's ends into the bar, the longest one holds, and check that each stands whole. */
function endsWhole(view: Mounted): void {
  const column = one(view, ".np-map-column");
  const end = (which: "high" | "low"): HTMLElement => one(view, `.np-map-column .np-map-bar-${which}`);
  for (const [which, sign, number] of [
    ["high", "≥", "4.165\u2009×\u200910⁹"],
    ["low", "≤", "−4.165\u2009×\u200910⁹"],
  ] as const) {
    const part = (name: string, text: string): HTMLElement => {
      const made = document.createElement("span");
      made.className = name;
      made.textContent = text;
      return made;
    };
    one(view, `.np-map-column .np-map-bar-${which} .np-map-bar-text`).replaceChildren(
      part("np-map-bar-number", `${sign}\u202f${number}`),
    );
  }
  const around = column.getBoundingClientRect();
  for (const each of [end("high"), end("low")]) {
    const box = each.getBoundingClientRect();
    expect(each.scrollWidth - each.clientWidth).toBeLessThanOrEqual(0);
    expect(box.left).toBeGreaterThanOrEqual(around.left - 0.5);
    expect(box.right).toBeLessThanOrEqual(around.right + 0.5);
    expect(box.top).toBeGreaterThanOrEqual(around.top - 0.5);
    expect(box.bottom).toBeLessThanOrEqual(around.bottom + 0.5);
  }
  const [high, low] = [end("high").getBoundingClientRect(), end("low").getBoundingClientRect()];
  const apart = high.right <= low.left || low.right <= high.left || high.bottom <= low.top || low.bottom <= high.top;
  expect(apart).toBe(true);
}

/** Wait until the bar's column and its ends stand where the style and the box leave them. */
const laidOut = (view: Mounted): Promise<unknown> =>
  still(() =>
    all(view, ".np-map-column, .np-map-column .np-map-bar-high, .np-map-column .np-map-bar-low").map((each) => [
      each.className,
      each.getBoundingClientRect(),
    ]),
  );
const below = (view: Mounted): boolean => one(view, ".np-map-column").classList.contains("np-map-column-below");

test("test_ver103_p_a_bars_long_ends_wrap_whole_within_its_column_under_the_text_spacing", async () => {
  const view = await potential();
  spaced();
  await laidOut(view);
  expect(below(view)).toBe(false);
  endsWhole(view);
});

test("test_ver103_p_a_bars_long_ends_wrap_whole_within_its_row_under_a_narrow_map", async () => {
  const view = await potential([300, 640]);
  await eventually(() => below(view)).toBe(true);
  spaced();
  await laidOut(view);
  expect(below(view)).toBe(true);
  endsWhole(view);
});

// -- (ab): what stands beside the plot -------------------------------------------------------------------------------

const KEY = ".np-map-foot .np-map-key";
/** Whether the key stands under the plot, right of the z axis. */
const under = (view: Mounted): boolean =>
  one(view, KEY).getBoundingClientRect().top >= probe(view).plot.top + probe(view).plot.height;
/** The potential's scene with its window's r stretched, two keyed lines and a level line's height. */
function furnished(across: number): void {
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  const scene = structuredClone(head) as unknown as MapHead;
  const [r0, r1, z0, z1] = scene.window_nm;
  scene.window_nm = [r0, r0 + across * (r1 - r0), z0, z1];
  const line = { kind: "lines", shown: true, segments: false, role: "plane", keyed: true } as const;
  scene.layers.push(
    { ...line, id: "low", title: "Worst plane (lattice)", points: "low.points", label: "Lattice, z = 1.5 nm" },
    { ...line, id: "high", title: "Worst plane (mesh)", points: "high.points", label: "Mesh, z = 1.6 nm" },
  );
  const level = (name: string, z: number): Record<string, NamedArray> => ({
    [name]: { name, key: name, dtype: "float32", shape: [2, 2], values: Float32Array.from([0, z, 100, z]) },
  });
  answers["gallery/field?quantity=potential"] = {
    head: scene as unknown as Arrays["head"],
    arrays: { ...arrays, ...level("low.points", 1.5), ...level("high.points", 1.6) },
  };
}

// -- VER-142 (n): a line over a picture -------------------------------------------------------------------------------

/** Every role that Meso gives a line over a picture. */
const OVER_A_PICTURE = ["contour", "original", "isolevel", "probe", "lumen", "membrane", "plane", "worst"];
/** The length in CSS pixels of a dash of each that is dashed, by which two radii at one contrast are told apart. */
const DASHED: Record<string, number> = { probe: 6, lumen: 2 };

test("test_ver142_n_a_line_over_a_picture_stands_9_to_1_from_its_casing_and_is_keyed_in_its_colour", async () => {
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  const scene = structuredClone(head) as unknown as MapHead;
  const [r0, r1, z0, z1] = scene.window_nm;
  // One line a role, up the window's whole height, over the picture alone.
  const at = (k: number): number => r0 + ((k + 1) / (OVER_A_PICTURE.length + 1)) * (r1 - r0);
  scene.layers = scene.layers.filter((layer) => layer.kind === "surface");
  scene.layers.push(
    ...OVER_A_PICTURE.map((role) => ({
      ...({ kind: "lines", shown: true, segments: false, keyed: true, cased: true } as const),
      ...{ id: role, role, title: role, points: `${role}.points` },
    })),
  );
  const lines = OVER_A_PICTURE.map((role, k): [string, NamedArray] => {
    const name = `${role}.points`;
    return [
      name,
      { name, key: name, dtype: "float32", shape: [2, 2], values: Float32Array.from([at(k), z0, at(k), z1]) },
    ];
  });
  answers["gallery/field?quantity=potential"] = {
    head: scene as unknown as Arrays["head"],
    arrays: { ...arrays, ...Object.fromEntries(lines) },
  };
  const view = await potential([900, 640]);
  for (const theme of ["light", "dark"] as const) {
    await scheme(theme);
    await eventually(() => probe(view).theme).toBe(theme);
    const shown = await settled(view);
    const ground = token("--canvas-plot");
    const { data, width } = await shot(one(view, "canvas"));
    const box = one(view, "canvas").getBoundingClientRect();
    const y = Math.round(pixel(shown, [0, (z0 + z1) / 2]).y - box.top);
    OVER_A_PICTURE.forEach((role, k) => {
      const row = all(view, `${KEY} li`).find((each) => each.textContent === role);
      const swatch = row?.querySelector(".np-map-key-line");
      if (!swatch) throw new Error(`the key names no ${role}`);
      const colour = (getComputedStyle(swatch).borderTopColor.match(/\d+/g) ?? []).map(Number);
      expect(contrast(colour, ground), `${role}, ${theme}`).toBeGreaterThanOrEqual(9);
      // Across the line: its colour whole in one pixel at least, and on both sides within 2 px of it a pixel that is at
      // least two thirds the ground's: a line that falls between two pixels shares its edges with the casing.
      const x = Math.round(pixel(shown, [at(k), 0]).x - box.left);
      const off = (found: number[], wanted: number[]): number =>
        Math.max(...found.map((channel, each) => Math.abs(channel - wanted[each])));
      const strip = (at: number): number[][] =>
        Array.from({ length: 17 }, (_, step) => {
          const from = 4 * (at * width + x - 8 + step);
          return [...data.subarray(from, from + 3)];
        });
      // Down 40 px of the line: whole, or its dashes with the casing between them, as its swatch in the key has them.
      const rows = (within: number, beside: number): boolean[] =>
        Array.from({ length: 40 }, (_, step) =>
          strip(y - 20 + step)
            .slice(8 - beside, 9 + beside)
            .some((found) => off(found, colour) <= within),
        );
      const down = rows(2, 8);
      const dash = DASHED[role];
      // A dash's end that falls within a pixel shares it with the casing, so a dash is measured by the pixels that the
      // line covers by half or more, within its casing, and a solid line by those that hold its colour whole.
      const covered = dash === undefined ? down : rows(off(colour, ground) / 2, 1);
      const runs = covered.map((on) => (on ? "-" : " ")).join("");
      expect(swatch.childElementCount > 1, role).toBe(dash !== undefined);
      if (dash === undefined) expect(runs, `${role}, ${theme}`).toBe("-".repeat(40));
      else {
        const whole = runs.trim().split(/ +/).slice(1, -1);
        expect(whole.length, `${role}, ${theme}: ${runs}`).toBeGreaterThan(1);
        for (const each of whole) expect(Math.abs(each.length - dash), `${role}, ${theme}: ${runs}`).toBeLessThan(2);
      }
      const across = strip(y - 20 + down.indexOf(true, 8));
      const line = across.map((found) => off(found, colour) <= 2);
      const cased = across.map((found) => off(found, ground) <= off(colour, ground) / 3);
      const [first, last] = [line.indexOf(true), line.lastIndexOf(true)];
      expect(first, `${role}, ${theme}: ${across.join(" ")}`).toBeGreaterThanOrEqual(2);
      expect(cased.slice(first - 2, first), `${role}, ${theme}: ${across.join(" ")}`).toContain(true);
      expect(cased.slice(last + 1, last + 3), `${role}, ${theme}: ${across.join(" ")}`).toContain(true);
    });
  }
  // On the canvas made anew after the browser took the first, each line is drawn as before: a dashed one stayed whole.
  const ink = await inked(view);
  const before = view.drawn();
  takeContext(view);
  await eventually(() => view.drawn()).toBeGreaterThan(before);
  await settled(view);
  expect(await inked(view)).toBe(ink);
});

test("test_ver103_ab_a_key_stands_under_a_map_limited_by_its_width_and_beside_one_limited_by_its_height", async () => {
  furnished(2);
  const view = await potential([560, 900]);
  await eventually(() => under(view)).toBe(true);
  await settled(view);
  const tops = all(view, `${KEY} li`).map((each) => each.getBoundingClientRect());
  // Each entry on one line, the two side by side; the map as large as beside a column of the bar alone.
  expect(tops[1].top).toBe(tops[0].top);
  expect(tops[1].left).toBeGreaterThan(tops[0].right);
  const [bar, { plot }] = [one(view, ".np-map-bar").getBoundingClientRect(), probe(view)];
  expect(bar.left).toBeLessThan(plot.left + plot.width + 24);
  expect(one(view, KEY).closest(".np-map-foot")?.getBoundingClientRect().bottom).toBeLessThanOrEqual(
    one(view, ".np-map").getBoundingClientRect().bottom,
  );
  // In a low view the map is limited by its height, which its key takes none of.
  view.element.style.height = "360px";
  await eventually(() => under(view)).toBe(false);
  await settled(view);
  expect(one(view, KEY).closest(".np-map-column")).not.toBeNull();
});

test("test_ver103_ab_under_a_map_half_a_320_px_page_wide_the_keys_names_are_whole_and_the_rest_scrolls", async () => {
  // Beside another view on such a page the map is 134 px wide: its key took the plot's 54 px, cut there with no scroll.
  furnished(2);
  const view = await potential([150, 560]);
  await eventually(() => below(view)).toBe(true);
  await settled(view);
  const column = one(view, ".np-map-column");
  const edge = column.getBoundingClientRect();
  for (const name of all(view, `${KEY} li span:last-child`)) {
    const { left, right } = name.getBoundingClientRect();
    expect(left).toBeGreaterThanOrEqual(edge.left);
    expect(right).toBeLessThanOrEqual(edge.right);
  }
  expect(column.scrollHeight).toBeGreaterThan(column.clientHeight);
  column.scrollTop = column.scrollHeight;
  const last = one(view, ".np-map-foot > :last-child").getBoundingClientRect();
  expect(last.bottom).toBeLessThanOrEqual(edge.bottom + 1);
});

test("test_ver103_ab_a_chooser_of_a_long_name_widens_no_view_past_its_edge", async () => {
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  const label = "Shown: charged-tube, +50 mV, 05:35:24";
  const chooser = { id: "run", label: "Data", value: "a", choices: [{ value: "a", label }], write: "run" };
  const scene = { ...structuredClone(head), choosers: [{ ...chooser, context: {}, key: "run" }] };
  answers["gallery/field?quantity=potential"] = { head: scene as unknown as Arrays["head"], arrays };
  const view = await potential([260, 640]);
  await eventually(() => all(view, ".np-views-chooser select").length).toBeGreaterThan(0);
  await settled(view);
  const strip = one(view, ".np-views-choosers");
  expect(strip.scrollWidth).toBeLessThanOrEqual(strip.clientWidth);
});

test("test_ver103_ab_a_maps_only_bar_hidden_and_shown_again_stands_beside_the_plot_as_before", async () => {
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  const scene = structuredClone(head) as unknown as MapHead;
  scene.layers = scene.layers.filter((layer) => "bar" in layer && layer.bar);
  scene.notes = [];
  answers["gallery/field?quantity=potential"] = { head: scene as unknown as Arrays["head"], arrays };
  const view = await potential();
  const { plot } = await settled(view);
  const layer = (): Field => {
    const found = view.handle.properties?.().sections.flatMap((each) => each.fields);
    const field = found?.find((each) => each.id === `layer:${scene.layers[0].id}`);
    if (field === undefined) throw new Error("the map lists no layer");
    return field;
  };
  await layer().set?.(false);
  await eventually(() => all(view, ".np-map-bar").length).toBe(0);
  await eventually(() => probe(view).plot.width).toBeGreaterThan(plot.width);
  await settled(view);
  await layer().set?.(true);
  await eventually(() => all(view, ".np-map-bar").filter((each) => each.checkVisibility()).length).toBe(1);
  await eventually(() => probe(view).plot).toEqual(plot);
});

test("test_ver103_ab_a_level_lines_height_stands_on_the_plot_and_covers_no_other", async () => {
  furnished(2);
  const view = await potential([560, 900]);
  await eventually(() => all(view, ".np-map-height").map((each) => each.textContent)).toEqual([
    "Lattice, z = 1.5 nm",
    "Mesh, z = 1.6 nm",
  ]);
  const shown = await settled(view);
  const [low, high] = all(view, ".np-map-height").map((each) => each.getBoundingClientRect());
  // One stands on its line, at its right end, and the other clear of it: 0.1 nm apart, the two lines are a few pixels.
  expect(Math.abs(low.bottom - pixel(shown, [0, 1.5]).y)).toBeLessThanOrEqual(1);
  // Each stands 2 px or more inside the plot's frame, a line 1 px wide, and hides no patch of the map behind it.
  const inside = shown.plot.left + shown.plot.width - 1;
  for (const label of all(view, ".np-map-height")) {
    expect(inside - label.getBoundingClientRect().right).toBeGreaterThanOrEqual(2);
    expect(inside - label.getBoundingClientRect().right).toBeLessThan(4);
    const style = getComputedStyle(label);
    expect(style.backgroundColor).toBe("rgba(0, 0, 0, 0)");
    expect(style.webkitTextStrokeColor).toBe(getComputedStyle(one(view, ".np-views-body")).backgroundColor);
    expect([style.webkitTextStrokeWidth, style.paintOrder.split(" ")[0]]).toEqual(["3px", "stroke"]);
  }
  expect(high.bottom <= low.top || high.top >= low.bottom).toBe(true);
  // The key's entries are the planes' names alone.
  expect(all(view, `${KEY} li`).map((each) => each.textContent)).toEqual(
    expect.arrayContaining(["Worst plane (lattice)", "Worst plane (mesh)"]),
  );
});

test("test_ver103_ab_a_saved_picture_holds_the_key_under_the_plot_and_the_bars_turned_title", async () => {
  furnished(2);
  const files = saved();
  const view = await potential([560, 900]);
  await eventually(() => under(view)).toBe(true);
  await settled(view);
  const box = one(view, ".np-map").getBoundingClientRect();
  await press(() => tool(view, "save-png"));
  await eventually(() => files).toHaveLength(1);
  const { data, width } = await pixels(files[0].blob);
  /** The share of a part's pixels that hold ink, where the page lays the part out. */
  const ink = (selector: string): number => {
    const part = one(view, selector).getBoundingClientRect();
    let [dark, count] = [0, 0];
    for (let y = Math.ceil(2 * (part.top - box.y)); y < 2 * (part.bottom - box.y); y += 1)
      for (let x = Math.ceil(2 * (part.left - box.x)); x < 2 * (part.right - box.x); x += 1) {
        const at = 4 * (y * width + x);
        if (data[at] + data[at + 1] + data[at + 2] < 500) dark += 1;
        count += 1;
      }
    return dark / count;
  };
  // Small text fills a twentieth of its box or more, and an unpainted box is blank.
  expect(ink(`${KEY} li span:last-child`)).toBeGreaterThan(0.02);
  // Words painted flat would leave their upright boxes all but blank.
  expect(ink(".np-map-bar-title")).toBeGreaterThan(0.02);
  expect(ink(".np-map-bar-title .np-map-bar-unit")).toBeGreaterThan(0.02);
});

/** The notes of a relative difference with its arrows and its streamlines on, the most that a map holds. */
const FIVE = [
  "First: charged-tube, +50 mV, 05:35:24. Second: charged-tube, −50 mV, 05:36:02.",
  "Colour range: ±212.4 % (98th percentile of |values| near the pore). Values outside it take the end colour.",
  "The difference is divided by the first run's |value|, or by 0.12 mV where that is smaller.",
  "Arrows and streamlines of the first run, only near the pore.",
  "The mesh is mirrored at r = 0.",
];
function noted(): void {
  const { head, arrays } = answers["gallery/field?quantity=potential"] as Arrays;
  answers["gallery/field?quantity=potential"] = {
    head: { ...structuredClone(head), notes: FIVE, topics: [TOPIC] } as unknown as Arrays["head"],
    arrays,
  };
}
const notes = (view: Mounted): HTMLElement[] => all(view, ".np-map-note");
/** The boxes beside or below the plot that the keys reach: the parts that scroll. */
const scrolling = (view: Mounted): HTMLElement[] =>
  all(view, ".np-map-column, .np-map-foot").filter((each) => each.tabIndex === 0);

for (const [name, size, below, box] of [
  ["low", [560, 350], false, "Key and notes"],
  ["narrow_low", [400, 460], false, "Key and notes"],
  // The bar leaves the notes under three lines, so it scrolls with them.
  ["very_low", [560, 250], false, "Colour bars and notes"],
  ["narrower_low", [300, 460], true, "Colour bars and notes"],
] as const)
  test(`test_ver103_ab_the_last_note_of_a_${name}_view_is_cut_with_no_key_that_scrolls_to_it`, async () => {
    noted();
    const view = await potential([...size]);
    await eventually(() => one(view, ".np-map-column").classList.contains("np-map-column-below")).toBe(below);
    await settled(view);
    await eventually(() => scrolling(view).length).toBe(1);
    const [scroller] = scrolling(view);
    expect(scroller.getAttribute("aria-label")).toBe(box);
    const { camera } = probe(view);
    const within = (note: HTMLElement): boolean => {
      const [edge, { top, bottom, left, right }] = [scroller.getBoundingClientRect(), note.getBoundingClientRect()];
      return top >= edge.top - 1 && bottom <= edge.bottom + 1 && left >= edge.left - 1 && right <= edge.right + 1;
    };
    expect(notes(view).map((each) => each.textContent)).toEqual(FIVE);
    expect(within(notes(view)[4])).toBe(false);
    // Three lines or more are seen at once, so each note is read as the box scrolls past it.
    expect(scroller.clientHeight).toBeGreaterThanOrEqual(48);
    scroller.focus();
    await keys("{End}");
    await eventually(() => within(notes(view)[4])).toBe(true);
    await settled(view);
    // The map drawn again keeps the box's place and the keys on it, and the keys moved nothing on the map.
    const [{ frames: drawn }, { scrollTop }] = [probe(view), scroller];
    view.changed(TOPIC);
    await eventually(() => probe(view).frames).toBeGreaterThan(drawn);
    await settled(view);
    expect(scroller.scrollTop).toBe(scrollTop);
    expect(document.activeElement).toBe(scroller);
    expect(probe(view).camera).toEqual(camera);
    await keys("{Home}");
    await eventually(() => scroller.scrollTop).toBe(0);
  });

test("test_ver103_ab_at_full_height_the_notes_stand_whole_and_take_no_key", async () => {
  noted();
  const view = await potential([760, 760]);
  await settled(view);
  const edge = one(view, ".np-map").getBoundingClientRect();
  for (const note of notes(view)) expect(note.getBoundingClientRect().bottom).toBeLessThanOrEqual(edge.bottom);
  expect(scrolling(view)).toEqual([]);
  expect(getComputedStyle(one(view, ".np-map-foot")).overflowY).toBe("visible");
  // Made low, the notes scroll; made high again, they stand as before.
  const before = notes(view).map((each) => each.getBoundingClientRect().toJSON());
  view.element.style.height = "350px";
  await eventually(() => scrolling(view).length).toBe(1);
  view.element.style.height = "760px";
  await eventually(() => scrolling(view).length).toBe(0);
  await eventually(() => notes(view).map((each) => each.getBoundingClientRect().toJSON())).toEqual(before);
});

test("test_ver103_ab_the_focus_on_notes_that_move_under_the_plot_falls_to_the_page", async () => {
  furnished(2);
  noted();
  const view = await potential([560, 300]);
  await settled(view);
  await eventually(() => scrolling(view).length).toBe(1);
  const [box] = scrolling(view);
  expect(box).toBe(one(view, ".np-map-foot"));
  box.focus();
  view.element.style.height = "900px";
  await eventually(() => under(view)).toBe(true);
  await settled(view);
  // Nothing scrolls there, so the map itself takes the keys.
  expect(scrolling(view)).toEqual([]);
  expect(document.activeElement).toBe(one(view, ".np-map"));
});

test("test_ver103_ab_a_saved_picture_of_a_low_map_leaves_out_the_notes_that_scroll", async () => {
  noted();
  const files = saved();
  const view = await potential([300, 350]);
  await settled(view);
  await eventually(() => scrolling(view).length).toBe(1);
  const [box] = scrolling(view);
  box.scrollTop = 20;
  const [map, foot] = [one(view, ".np-map"), one(view, ".np-map-foot")].map((each) => each.getBoundingClientRect());
  await press(() => tool(view, "save-png"));
  await eventually(() => files).toHaveLength(1);
  const { data, width, height } = await pixels(files[0].blob);
  // The picture is as tall as the notes ask, laid out from their first line on.
  const [top, bottom] = [foot.top + 20 - map.top, foot.bottom + 20 - map.top];
  expect(bottom).toBeGreaterThan(map.height);
  expect(height).toBeGreaterThanOrEqual(Math.floor(2 * bottom));
  // Each line of the notes holds ink, the last note's too.
  const inkedRows = (from: number, to: number): number => {
    let count = 0;
    for (let y = Math.ceil(2 * from); y < Math.floor(2 * to); y += 1)
      for (let x = 0; x < width; x += 1) {
        const at = 4 * (y * width + x);
        if (data[at] + data[at + 1] + data[at + 2] < 600) {
          count += 1;
          break;
        }
      }
    return count;
  };
  for (let from = top; from + 24 <= bottom; from += 24) expect(inkedRows(from, from + 24)).toBeGreaterThan(8);
  expect(inkedRows(bottom - 16, bottom)).toBeGreaterThan(4);
  // The page's own box is left where it was scrolled.
  expect(box.scrollTop).toBe(20);
});

// -- (q), (r): what is read under the pointer and between two ends --------------------------------------------------

/** Two moves, so the page reads a pointer that moves onto the point and rests there. */
const hover = (at: { x: number; y: number }): Promise<void> =>
  commands.mouse([
    { do: "move", x: at.x - 3, y: at.y },
    { do: "move", ...at },
  ]);

test("test_ver103_q_the_value_under_the_pointer_is_field_at_the_point_sent_after_r_and_z", async () => {
  // Each point is answered a value of its own, so that an older point's value cannot stand for the last one's.
  const recorded = answers["gallery/value?quantity=potential&r_nm=1&z_nm=0.5"] as { value: number; text: string };
  const valued = (r: number, z: number) => ({ value: recorded.value + r + 10 * z, text: `${r + 10 * z} of its own` });
  answers["gallery/value"] = ({ r_nm, z_nm, quantity }: Record<string, unknown>) => {
    expect(quantity).toBe("potential");
    return valued(Number(r_nm), Number(z_nm));
  };
  const view = await potential();
  const held = await settled(view);
  const at = pixel(held, LUMEN);
  await hover(at);
  // The point sent is the pointer's, within a pixel: the first of the two moves' is answered too.
  await eventually(() => {
    const { hovered, readout } = probe(view);
    if (hovered === null) throw new Error("the map holds no value under the pointer");
    near([hovered.r_nm, hovered.z_nm], plane(held, at), 1 / held.camera.scale);
    return readout.startsWith("r = ") && readout.endsWith(`, ${hovered.text}`);
  }).toBe(true);
  const { hovered, readout } = probe(view);
  if (hovered === null) throw new Error("the map holds no value under the pointer");
  expect(view.asked).toContain(`gallery/value?quantity=potential&r_nm=${hovered.r_nm}&z_nm=${hovered.z_nm}`);
  expect({ value: hovered.value, text: hovered.text }).toEqual(valued(hovered.r_nm, hovered.z_nm));
  const said = `r = ${hovered.r_nm.toFixed(2)} nm, z = ${hovered.z_nm.toFixed(2)} nm, `.replaceAll("-", "−");
  expect(readout).toBe(`${said}${hovered.text}`);
});

/** A point of the outline's map far from its vertices, its edges and the cut at r = 0. */
function emptyPoint(held: Probe): { x: number; y: number } {
  const points = outlined().points;
  const { plot } = held;
  const right = pixel(held, [Math.max(...points.map(([r]) => r)), 0]).x + 40;
  const low = pixel(held, [0, Math.min(...points.map(([, z]) => z))]).y + 40;
  return { x: Math.min(right, plot.left + plot.width - 10), y: Math.min(low, plot.top + plot.height - 10) };
}

test("test_ver103_q_a_map_that_names_no_values_read_says_r_and_z_alone", async () => {
  const view = await outline();
  const at = emptyPoint(await settled(view));
  await hover(at);
  await eventually(() => probe(view).readout).toMatch(/^r = \S+ nm, z = \S+ nm$/);
  await frames(2);
  expect(probe(view).hovered).toBeNull();
  expect(probe(view).readout).toMatch(/^r = \S+ nm, z = \S+ nm$/);
  expect(view.asked.filter((key) => key.startsWith("gallery/value"))).toEqual([]);
});

/** Answer a ruler's read with texts of the ends it was sent. */
function ruling(): void {
  const recorded = answers["views/ruler?r0_nm=0.5&r1_nm=2&z0_nm=-1&z1_nm=1.5"] as Record<string, string>;
  answers["views/ruler"] = ({ r0_nm, z0_nm, r1_nm, z1_nm }: Record<string, unknown>) =>
    Object.fromEntries(Object.keys(recorded).map((name) => [name, `${name} of ${[r0_nm, z0_nm, r1_nm, z1_nm]}`]));
}

async function ruled(view: Mounted): Promise<Point[]> {
  await eventually(() => probe(view).ruler?.texts ?? null).not.toBeNull();
  const { ruler } = probe(view);
  const ends = ruler?.ends ?? [];
  const text = (name: string): string => `${name} of ${ends.flat()}`;
  expect(ruler?.texts).toEqual({ dr: text("dr"), dz: text("dz"), distance: text("distance") });
  await eventually(() => probe(view).readout).toBe(
    `Ruler: Δr = ${text("dr")}, Δz = ${text("dz")}, distance ${text("distance")}.`,
  );
  await eventually(() => all(view, "[data-ruler] text").map((each) => each.textContent)).toEqual([text("distance")]);
  return ends;
}

test("test_ver103_r_a_ruler_set_by_two_clicks_shows_the_servers_texts_for_the_ends_sent", async () => {
  ruling();
  const view = await potential();
  await press(() => tool(view, "ruler"));
  expect(probe(view).tool).toBe("ruler");
  const held = await settled(view);
  const [first, second] = [pixel(held, [0.5, -1.0]), pixel(held, [2.0, 1.5])];
  await click(first);
  await click(second);
  const ends = await ruled(view);
  near(ends[0], plane(held, first), 1 / held.camera.scale);
  near(ends[1], plane(held, second), 1 / held.camera.scale);
});

test("test_ver103_r_a_ruler_set_by_keys_alone_shows_the_servers_texts_for_the_ends_sent", async () => {
  ruling();
  const view = await potential();
  focus(view);
  await keys("r");
  const start = probe(view).pending?.at ?? [Number.NaN, Number.NaN];
  await towards(start[0], 0.5, "ArrowRight", "ArrowLeft");
  await keys("{Enter}");
  await towards(start[1], start[1] + 1.23, "ArrowUp", "ArrowDown");
  await keys("{Enter}");
  const ends = await ruled(view);
  near(ends[0], [0.5, start[1]], 1e-9);
  near(ends[1], [0.5, start[1] + 1.23], 1e-9);
});

// -- (s), VER-117 (k): the modes and the strip ----------------------------------------------------------------------

test("test_ver103_e_a_read_of_the_marks_refused_after_a_newer_one_is_answered_says_nothing", async () => {
  const view = await outline();
  await settled(view);
  const found = answers["gallery/marks"];
  const refusals: ((reason: Error) => void)[] = [];
  const refusedLater = () => new Promise<never>((_, refuse) => refusals.push(refuse));

  // The older of two reads is refused once the newer has been answered and drawn.
  answers["gallery/marks"] = refusedLater;
  view.changed(TOPIC);
  await eventually(() => refusals.length).toBe(1);
  const moved = structuredClone(found) as Marks;
  const points = moved.vertices?.points as Point[];
  points[0] = [round(points[0][0] + HUNDREDTH), points[0][1]];
  answers["gallery/marks"] = moved;
  view.changed(TOPIC);
  await eventually(() => probe(view).vertices?.[0]).toEqual(points[0]);
  const said = probe(view).readout;
  refusals[0](new Error("an older reason"));
  await frames(2);
  expect(probe(view).readout).toBe(said);

  // The newest read's refusal is said.
  answers["gallery/marks"] = refusedLater;
  view.changed(TOPIC);
  await eventually(() => refusals.length).toBe(2);
  refusals[1](new Error("a newer reason"));
  await eventually(() => probe(view).readout).toContain("Could not load the marks. a newer reason");
});

test("test_ver103_s_a_click_on_empty_canvas_lets_a_chosen_vertex_go_and_moves_nothing", async () => {
  const view = await outline();
  await chooseFirst(view);
  const before = structuredClone(outlined().points);
  const held = await settled(view);
  view.writes.length = 0;
  await click(emptyPoint(held));
  await eventually(() => outlined().chosen).toBeNull();
  await eventually(() => probe(view).chosen).toBeNull();
  expect(probe(view).vertices).toEqual(before);
  expect(written(view)).toEqual([{ name: "choose-vertex", values: { index: null } }]);
});

test("test_ver103_s_move_and_the_key_m_move_a_chosen_cut_and_vertex_to_the_next_click", async () => {
  const cuts = await potential([700, 420]);
  answering<{ at_nm: number }>(answers, cuts, "move-cut", ({ at_nm }) => {
    marksOf(POTENTIAL).cuts[0].at_nm = at_nm;
  });
  focus(cuts);
  await keys("]");
  expect(probe(cuts).chosen).toEqual({ kind: "cut", id: "c1" });
  await keys("m");
  expect(probe(cuts).tool).toBe("move");
  let held = await settled(cuts);
  let at = pixel(held, [1.57, LUMEN[1]]);
  await click(at);
  const clicked = round(plane(held, at)[0]);
  await eventually(() => probe(cuts).cuts[0].at_nm).toBe(clicked);
  expect(written(cuts)).toEqual([{ name: "move-cut", values: { id: "c1", axis: "r", at_nm: clicked } }]);

  const view = await outline();
  expect(tool(view, "move").disabled).toBe(true);
  await chooseFirst(view);
  await eventually(() => tool(view, "move").disabled).toBe(false);
  await press(() => tool(view, "move"));
  expect(probe(view).tool).toBe("move");
  held = await settled(view);
  at = emptyPoint(held);
  await click(at);
  const target = plane(held, at).map((value) => round(value)) as Point;
  await eventually(() => probe(view).vertices?.[0]).toEqual(target);
  await eventually(() => probe(view).tool).toBe("select");
  expect(written(view).at(-1)).toEqual({
    name: "move-vertex",
    values: { index: 0, r_nm: target[0], z_nm: target[1] },
  });
});

test("test_ver103_s_clear_marks_writes_the_marks_clear", async () => {
  const view = await potential();
  await press(() => tool(view, "clear"));
  await eventually(() => written(view)).toEqual([{ name: "clear", values: {} }]);
});

test("test_ver117_k_the_marks_tools_are_named_held_with_their_reason_and_pressed_by_enter", async () => {
  // A held tool that acted, or one drawn with no name or reason, would leave the strip's icons unreadable and their
  // refusals unsaid.
  const view = await outline();
  const count = outlined().points.length;
  const [selectAll, smooth] = [tool(view, "marks:select-all"), tool(view, "marks:smooth")];
  answering(answers, view, "vertex-tool", () => {
    outlined().selected = [...outlined().points.keys()];
    for (const each of marksOf("gallery/marks").tools ?? []) each.held = null;
  });
  expect([selectAll, smooth].map((each) => each.getAttribute("aria-label"))).toEqual(["Select all", "Smooth"]);
  expect(smooth.getAttribute("aria-disabled")).toBe("true");
  expect(smooth.getAttribute("aria-description")).toBe("Select more than one vertex.");
  smooth.focus();
  await keys("{Enter}");
  await eventually(() => probe(view).readout).toBe("Smooth: Select more than one vertex.");
  expect(view.writes).toEqual([]);
  selectAll.focus();
  await keys("{Enter}");
  await eventually(() => probe(view).selected).toHaveLength(count);
  expect(written(view)).toEqual([{ name: "vertex-tool", values: { id: "select-all" } }]);
  await eventually(() => smooth.getAttribute("aria-disabled")).not.toBe("true");
  expect(document.activeElement).toBe(selectAll);
});

test("test_ver103_s_a_middle_drag_pans_over_a_vertex_and_in_the_probes_mode_writing_nothing", {
  tags: ["ci"],
}, async () => {
  const panned = async (view: Mounted, from: Point, by: { x: number; y: number }): Promise<void> => {
    const before = await settled(view);
    const start = pixel(before, from);
    const end = { x: start.x + by.x, y: start.y + by.y };
    const steps: Step[] = [
      { do: "move", ...start },
      { do: "down", button: "middle" },
      { do: "move", ...end, steps: 10 },
      { do: "up", button: "middle" },
    ];
    await commands.mouse(steps);
    // The point under the press stands under the release: the map moved with the pointer. The readout may grow as the
    // press focuses the map, so the camera alone does not say it.
    await nears(
      () => Object.values(pixel(probe(view), plane(before, start))),
      () => [end.x, end.y],
      1.5,
    );
    expect(probe(view).camera.scale).toBe(before.camera.scale);
    await frames(2);
    expect(view.writes).toEqual([]);
  };
  const vertices = await outline();
  await panned(vertices, outlined().points[1], { x: -40, y: 25 });
  const field = await potential();
  await press(() => tool(field, "probe"));
  expect(probe(field).tool).toBe("probe");
  await panned(field, LUMEN, { x: 30, y: -20 });
});

// -- (t): a bar's scale ---------------------------------------------------------------------------------------------

type Kind = "log" | "symlog";

/** A value on a bar's scale, as WB-111 defines it, and a value of a coordinate there; `width` a thousandth where unset. */
const linearWidth = (low: number, high: number, width?: number): number =>
  width ?? 1e-3 * Math.max(Math.abs(low), Math.abs(high));
const coordinate = (value: number, kind: Kind, low: number, w: number): number =>
  kind === "log" ? Math.log10(Math.max(value, low)) : Math.sign(value) * Math.log10(1 + Math.abs(value) / w);
const valueAt = (at: number, kind: Kind, w: number): number =>
  kind === "log" ? 10 ** at : Math.sign(at) * w * (10 ** Math.abs(at) - 1);

const drawnValues = (view: Mounted): Record<string, { range: Point; values: (number | null)[] }> =>
  view.handle.measures?.values() as never;

/** A layer's values as the map draws them now, on its bar's linear scale; null where it draws none. */
function linear(view: Mounted, layer: string): (number | null)[] {
  return drawnValues(view)[layer].values;
}

/** Check a bar read again on `kind`: its ends' and its ticks' texts, and the values it draws. */
async function scaled(
  view: Mounted,
  bar: string,
  layer: string,
  kind: Kind,
  plain: (number | null)[],
  asked: string,
  width?: number,
): Promise<void> {
  await eventually(() => view.asked.at(-1)).toBe(asked);
  const recorded = headOf(asked).bars[bar];
  await eventually(() => probe(view).bars[bar]?.span).toEqual(recorded.span);
  await eventually(() => probe(view).coloured).toContain(layer);
  const shown = probe(view).bars[bar];
  expect(shown.scale).toBe(kind);
  const panel = `[data-bar='${bar}']`;
  const ticks = (): (string | null)[] => all(view, `${panel} .np-map-bar-tick-text`).map((each) => each.textContent);
  // The bar's title says the unit once, and the numbers stand without it.
  const unit = recorded.unit ? `\u202f${recorded.unit}` : "";
  const bare = (text: string): string => text.slice(0, text.length - (text.endsWith(unit) ? unit.length : 0));
  await eventually(ticks).toEqual(recorded.ticks.map((tick) => bare(tick.text)));
  expect(one(view, `${panel} .np-map-bar-title`).textContent).toBe(
    recorded.unit ? `${recorded.quantity} (${recorded.unit})` : recorded.quantity,
  );
  expect(ticks().length).toBeGreaterThan(0);
  for (const end of ["low", "high"] as const)
    expect(
      one(view, `${panel} .np-map-bar-${end} .np-map-bar-text`).textContent?.endsWith(bare(recorded[`${end}_text`])),
    ).toBe(true);
  // The table spans the bar's coordinate, and the values drawn are the linear values on its scale.
  const { low, high } = shown;
  const w = linearWidth(low, high, width);
  const spanned = [coordinate(low, kind, low, w), coordinate(high, kind, low, w)];
  const { range, values } = drawnValues(view)[layer];
  for (const [at, end] of shown.span.entries()) {
    near([end], [spanned[at]], 1e-12 * Math.max(Math.abs(spanned[at]), 1));
    near([range[at]], [end], 1e-6 * Math.abs(end));
  }
  const expected = plain.map((value) => (value === null ? null : coordinate(value, kind, low, w)));
  const scale = Math.max(...expected.map((value) => Math.abs(value ?? 0)));
  expect(values.map((value) => value === null)).toEqual(expected.map((value) => value === null));
  const away = values.map((value, at) => Math.abs((value ?? 0) - (expected[at] ?? 0)));
  expect(away.every((each, at) => each <= 1e-5 * Math.abs(expected[at] ?? 0) + 1e-6 * scale)).toBe(true);
  const back = recorded.ticks.map((tick) => coordinate(valueAt(tick.at, kind, w), kind, low, w));
  near(
    back,
    recorded.ticks.map((tick) => tick.at),
    1e-9,
  );
}

const SCALED = "test_ver103_t_a_bar_set_to_log_and_symlog_is_read_with_them_and_draws_the_servers_scale";

for (const bar of ["cells", "grid"]) {
  test(`${SCALED}_of_the_${bar}`, async () => {
    const view = await map("scales");
    await eventually(() => probe(view).coloured).toContain(bar);
    const plain = linear(view, bar);
    for (const kind of ["log", "symlog"] as const) {
      await property(view, `bar:${bar}:scale`).set?.(kind);
      await scaled(view, bar, bar, kind, plain, `gallery/scales?${bar}.scale=${kind}`);
    }
    if (bar !== "grid") return;
    await property(view, "bar:grid:width").set?.("1");
    await scaled(
      view,
      "grid",
      "grid",
      "symlog",
      plain,
      "gallery/scales?grid.scale=symlog&grid.unit=nm²&grid.width=1",
      1,
    );
  });
}

test("test_ver103_t_a_bar_set_to_log_and_symlog_is_read_with_them_and_draws_the_servers_scale", {
  tags: ["ci"],
}, async () => {
  const view = await potential();
  await eventually(() => probe(view).coloured).toHaveLength(1);
  const [surface] = probe(view).coloured;
  const plain = linear(view, surface);
  for (const kind of ["symlog", "log"] as const) {
    await property(view, "bar:field:scale").set?.(kind);
    await scaled(view, "field", surface, kind, plain, `gallery/field?field.scale=${kind}&quantity=potential`);
  }
});

// -- (x): two maps linked, and a picture ----------------------------------------------------------------------------

test("test_ver103_x_two_maps_linked_share_the_camera_moved_in_either", async () => {
  const sodium = await map("field", { quantity: "c_Na+_mol_m3" }, [700, 420]);
  await press(() => tool(sodium, "link"));
  const view = await potential([700, 420]);
  await press(() => tool(view, "link"));
  expect([probe(view).linked, probe(sodium).linked]).toEqual([true, true]);
  const { scale } = probe(view).camera;
  await press(() => tool(view, "zoom-in"));
  await eventually(() => probe(view).camera.scale).toBeGreaterThan(scale);
  const moved = probe(view).camera;
  await eventually(() => probe(sodium).camera).toEqual(moved);

  focus(sodium);
  await keys("{ArrowLeft}-");
  await eventually(() => probe(sodium).camera).not.toEqual(moved);
  await eventually(() => probe(view).camera).toEqual(probe(sodium).camera);
  await press(() => tool(sodium, "link"));
  expect(probe(sodium).linked).toBe(false);
});

test("test_ver103_x_a_maps_save_png_downloads_a_white_picture_at_twice_its_pixels", { tags: ["ci"] }, async () => {
  await scheme("dark");
  const files = saved();
  const view = await potential([640, 640]);
  const { plot } = await settled(view);
  const box = one(view, ".np-map").getBoundingClientRect();
  // One save alone keeps its icon on the strip (VER-125 (i)).
  expect(tool(view, "save-png").matches(".np-views-strip > button[aria-label='Save PNG']")).toBe(true);
  await press(() => tool(view, "save-png"));
  await eventually(() => files).toHaveLength(1);
  expect(files[0].name).toMatch(/\.png$/);
  const { data, width, height } = await pixels(files[0].blob);
  expect([width, height]).toEqual([Math.round(2 * box.width), Math.round(2 * box.height)]);
  const at = (x: number, y: number): number[] => [...data.subarray(4 * (y * width + x), 4 * (y * width + x) + 3)];
  expect(at(1, 1)).toEqual([255, 255, 255]);
  const [left, top] = [Math.round(2 * (plot.left - box.x)), Math.round(2 * (plot.top - box.y))];
  const [right, bottom] = [left + Math.round(2 * plot.width), top + Math.round(2 * plot.height)];
  const within = (x0: number, x1: number, y0: number, y1: number): number[][] => {
    const found = [];
    for (let y = y0; y < y1; y += 1) for (let x = x0; x < x1; x += 1) found.push(at(x, y));
    return found;
  };
  // The field is drawn at the plot's right, beyond the axis, where every point is in it.
  const inside = within(right - 20, right - 4, top + 4, bottom - 4);
  const inked = inside.filter((each) => each.reduce((sum, channel) => sum + (255 - channel), 0) > 30);
  expect(inked.length / inside.length).toBeGreaterThan(0.5);
  // The axes' texts are drawn in the light look's ink.
  const inkedMargin = (found: number[][]): boolean =>
    found.some((each) => each.reduce((sum, channel) => sum + channel, 0) < 200);
  expect(inkedMargin(within(0, Math.max(left - 8, 1), top, bottom))).toBe(true);

  // Under the amber accent, which the page keeps: saved, the map is on white too.
  const root = document.documentElement;
  onTestFinished(() => state.setTheme("system"));
  state.setTheme("system", null, "amber");
  await settled(view);
  await press(() => tool(view, "save-png"));
  await eventually(() => files).toHaveLength(2);
  expect([...(await pixels(files[1].blob)).data.subarray(0, 3)]).toEqual([255, 255, 255]);
  expect(root.dataset.accent).toBe("amber");

  // A theme of the user's own that sets every colour of the dark one: saved, it is still light on white.
  state.setTheme("dark");
  const dark = getComputedStyle(root);
  const css = ["bg", "panel", "sel", "line", "ink", "muted", "accent", "canvas-plot", "canvas-plot-ink"]
    .map((token) => `--${token}:${dark.getPropertyValue(`--${token}`)};`)
    .join("");
  state.setTheme("mine", { base: "dark", css: `:root[data-user-theme="mine"][data-theme]{${css}}` });
  await settled(view);
  await press(() => tool(view, "save-png"));
  await eventually(() => files).toHaveLength(3);
  const own = await pixels(files[2].blob);
  const seen = (x: number, y: number): number[] => [
    ...own.data.subarray(4 * (y * own.width + x), 4 * (y * own.width + x) + 3),
  ];
  expect(seen(1, 1)).toEqual([255, 255, 255]);
  const margin: number[][] = [];
  for (let y = top; y < bottom; y += 1) for (let x = 0; x < Math.max(left - 8, 1); x += 1) margin.push(seen(x, y));
  expect(inkedMargin(margin)).toBe(true);
  expect([root.dataset.userTheme, root.dataset.theme]).toEqual(["mine", "dark"]);
});

// -- VER-126 (m): the button to what is missing -----------------------------------------------------------------------

const FIELD = { source: "gallery/field", quantity: "potential" };

test("test_ver126_m_a_map_that_draws_nothing_leaves_its_reader_no_button_to_what_is_missing", async () => {
  const key = "gallery/field?quantity=potential";
  const { head, arrays } = answers[key] as Arrays;
  answers[key] = {
    head: { ...head, layers: [], bars: {}, notes: ["Nothing is built yet."], next: NEXT, topics: [TOPIC] },
    arrays,
  };
  await leadsOn(await mountView("views:map", FIELD, answers), "Nothing is built yet.");
});

test("test_ver126_m_a_map_of_a_stage_not_built_says_so_beside_its_lines_with_no_button", async () => {
  const key = "gallery/field?quantity=potential";
  const { head, arrays } = answers[key] as Arrays;
  answers[key] = { head: { ...head, notes: ["The region is not built yet."], next: NEXT, topics: [TOPIC] }, arrays };
  await leadsOn(await mountView("views:map", FIELD, answers), "The region is not built yet.");
});
