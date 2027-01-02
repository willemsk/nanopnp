// The map's drawing in vtk.js (D4): one poly data and mapper per coloured layer through its bar's
// lookup table over the bar's span, its values in the bar's coordinate, or its own cells' colours, a grid as one
// rectangle with a texture of a texel per cell, line actors for lines, contours and regions' rings over their fills,
// and a parallel camera that keeps one nanometre equal on both axes. No interactor of vtk's: the view moves the camera
// itself.

import "@kitware/vtk.js/Rendering/Profiles/Geometry";
import vtkCellArray from "@kitware/vtk.js/Common/Core/CellArray";
import vtkDataArray from "@kitware/vtk.js/Common/Core/DataArray";
import vtkLookupTable from "@kitware/vtk.js/Common/Core/LookupTable";
import vtkPolyData from "@kitware/vtk.js/Common/DataModel/PolyData";
import vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import vtkMapper from "@kitware/vtk.js/Rendering/Core/Mapper";
import vtkTexture from "@kitware/vtk.js/Rendering/Core/Texture";
import { type Asked, type Deletable, type Stage, Staged, same } from "../stage";
import { barOf, type Layer, type MapScene } from "./scene";
import { dashOf, lineOf } from "./words";

/** An RGB colour, each channel in [0, 1]. */
export type Colour = [number, number, number];

/** What the drawing takes from the theme: its tables' side and the tokens' colours. */
export interface Look {
  theme: "light" | "dark";
  background: Colour;
  ink: Colour;
  /** A role's line: its colour and width in CSS pixels. */
  role(role: string): { colour: Colour; width: number };
  /** A colour named in a scene, `#rrggbb`. */
  parse(text: string): Colour;
}

/** Where the camera looks: the point at the plot's centre in nm, and the CSS pixels per nm. */
export interface Camera {
  centre: [number, number];
  scale: number;
}

/** An array a layer was built from: how the scene gives it, and the array it gave. */
interface Taken {
  by: "points" | "triangles" | "values" | "indices";
  name: string;
  array: Float32Array | Uint32Array;
}

/** The scene's arrays as a layer's build reads them. */
type Reader = Pick<MapScene, Taken["by"]>;

/** A rectangle of a grid, its texture's texels one per cell: `across` cells from `i` along r and `up` from `j` along z. */
interface Tile {
  actor: vtkActor;
  texture: vtkTexture;
  i: number;
  j: number;
  across: number;
  up: number;
}

interface Drawn {
  id: string;
  actors: vtkActor[];
  /** The bar whose tables colour it, and the lookup table it maps through. */
  bar: string | null;
  table: vtkLookupTable | null;
  /**
   * Cells coloured each by its own colour, which `restyle` sets: a category's, or a bar's where a
   * picked material or a band recolours the rest.
   */
  direct?: vtkPolyData;
  /** A region's fill, under its rings. */
  fill?: vtkActor;
  /** The values a bar's table colours, as the layer was given them, and the mapper's range over them. */
  values?: Float32Array;
  mapper?: vtkMapper;
  /** A grid's rectangles, whose texels `restyle` colours. */
  tiles?: Tile[];
  /** What it was coloured by last: the same again colours nothing. */
  painted?: unknown[];
  /** A line whose core is dashed: its points, its dash and gap in CSS pixels, and the core's height. */
  dashed?: { points: Float32Array; segments: boolean; dash: [number, number]; height: number };
}

/** A layer drawn, with what it was built from: the same again keeps its objects. */
interface Kept extends Drawn {
  signature: string;
  arrays: Taken[];
}

/** Every object of vtk.js a layer is drawn by. */
function madeOf(drawn: Drawn): Deletable[] {
  const made = drawn.actors.flatMap((actor): (Deletable | null | undefined)[] => {
    const mapper = actor.getMapper();
    return [actor, mapper, mapper?.getInputData() as Deletable | undefined, ...actor.getTextures()];
  });
  return [...made, drawn.table].filter((each) => each !== null && each !== undefined);
}

/** A scene's arrays, each kept in `taken` as it is read. */
function reading(scene: MapScene, taken: Taken[]): Reader {
  const kept = <T extends Taken["array"]>(by: Taken["by"], name: string, array: T): T => {
    taken.push({ by, name, array });
    return array;
  };
  return {
    points: (name) => kept("points", name, scene.points(name)),
    triangles: (name) => kept("triangles", name, scene.triangles(name)),
    values: (name) => kept("values", name, scene.values(name)),
    indices: (name) => kept("indices", name, scene.indices(name)),
  };
}

/** A layer of cells. */
type CellsLayer = Extract<Layer, { kind: "cells" }>;

// Each layer is drawn this far above the one before it, in nm, so lines stand over surfaces.
const STEP_Z = 0.01;
const CAMERA_Z = 1000;
// A contour is a line in the ink over a wider casing in the canvas's ground, in CSS pixels: the two hold at least 9:1 in
// either theme, so that one of them holds 3:1 against any fill (WB-24, WB-53; WCAG 2.2 1.4.11). A core of one pixel
// would fall across two and be drawn grey, so each width covers a whole pixel wherever the line falls. vtk.js draws a
// wide line half a device pixel off its middle, the core and the casing alike.
const CONTOUR_WIDTH = 2;
const CASING_WIDTH = 5;
// A cased line's casing is wider than the line by as much as a contour's is.
const CASING_PAST = CASING_WIDTH - CONTOUR_WIDTH;
// A full drawing whose frame takes longer than this, in ms, is too slow to follow a gesture: the
// software renderer's on a large mesh. Two frames at 60 Hz.
const SLOW_FRAME_MS = 34;
const CELL_EDGE_WIDTH = 0.5;
/** What is not picked recedes in a grey that reads on either theme's canvas, as the classic view's. */
export const RECEDING: Record<Look["theme"], Colour> = {
  light: [0xcf / 255, 0xcb / 255, 0xc1 / 255],
  dark: [0x43 / 255, 0x45 / 255, 0x4c / 255],
};
// The share of the canvas's colour that washes the cells outside a band.
const WASH = 0.7;
// A region's fill over the canvas, and a picked one's.
const FILL_SHARE = 0.55;
const PICKED_FILL_SHARE = 0.9;

/** A filled region's colour as the canvas shows it: its fill laid over the canvas's colour. */
export function fillOf(layer: Extract<Layer, { kind: "regions" }>, look: Look): Colour | null {
  if (!layer.fill) return null;
  return over(look.parse(layer.fill), look.background, layer.role === "picked" ? PICKED_FILL_SHARE : FILL_SHARE);
}

/** Points `[n, 2]` (r, z) as vtk's `[n, 3]` at the height `z`. */
function lifted(points: Float32Array, z: number): Float32Array {
  const n = points.length / 2;
  const out = new Float32Array(n * 3);
  for (let k = 0; k < n; k += 1) {
    out[3 * k] = points[2 * k];
    out[3 * k + 1] = points[2 * k + 1];
    out[3 * k + 2] = z;
  }
  return out;
}

/** Cells of a fixed size as vtk's cell array: each cell's size, then its point indices. */
function cellArray(indices: Uint32Array, size: number): vtkCellArray {
  const m = indices.length / size;
  const out = new Uint32Array(m * (size + 1));
  for (let k = 0; k < m; k += 1) {
    out[k * (size + 1)] = size;
    for (let j = 0; j < size; j += 1) out[k * (size + 1) + 1 + j] = indices[k * size + j];
  }
  return vtkCellArray.newInstance({ values: out });
}

/** A polyline through `n` points, or with `segments` each pair of points a line of its own. */
function lineCells(n: number, segments: boolean, closed = false): vtkCellArray {
  if (segments) {
    const pairs = Math.floor(n / 2);
    const out = new Uint32Array(pairs * 3);
    for (let k = 0; k < pairs; k += 1) {
      out[3 * k] = 2;
      out[3 * k + 1] = 2 * k;
      out[3 * k + 2] = 2 * k + 1;
    }
    return vtkCellArray.newInstance({ values: out });
  }
  const count = closed ? n + 1 : n;
  const out = new Uint32Array(count + 1);
  out[0] = count;
  for (let k = 0; k < n; k += 1) out[k + 1] = k;
  if (closed) out[count] = 0;
  return vtkCellArray.newInstance({ values: out });
}

function scalars(values: Float32Array | Uint8Array, components = 1): vtkDataArray {
  return vtkDataArray.newInstance({ name: "values", values, numberOfComponents: components });
}

/** The least and the greatest r, then z, of what is in sight, in nm. */
type Box = [number, number, number, number];

/** The shares of the way from `a` to `b` between which it lies in the box; null where it does not. */
function within(a: [number, number], b: [number, number], box: Box): [number, number] | null {
  let [from, to] = [0, 1];
  for (const k of [0, 1] as const) {
    const [low, high] = [box[2 * k] - a[k], box[2 * k + 1] - a[k]];
    const along = b[k] - a[k];
    if (along === 0) {
      if (low > 0 || high < 0) return null;
      continue;
    }
    const [enters, leaves] = along > 0 ? [low / along, high / along] : [high / along, low / along];
    from = Math.max(from, enters);
    to = Math.min(to, leaves);
  }
  return from < to ? [from, to] : null;
}

/** The dashes of a line that lie in the box, as point pairs: a dash and its gap in nm, counted from the line's start. */
function dashes(
  points: Float32Array,
  segments: boolean,
  [on, off]: [number, number],
  box: Box,
): Float32Array<ArrayBuffer> {
  const out: number[] = [];
  let before = 0;
  for (let k = 0; k + 3 < points.length; k += segments ? 4 : 2) {
    const a: [number, number] = [points[k], points[k + 1]];
    const b: [number, number] = [points[k + 2], points[k + 3]];
    const length = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const seen = within(a, b, box);
    const start = segments ? 0 : before;
    before += length;
    if (seen === null || length === 0) continue;
    const [first, last] = [seen[0] * length, seen[1] * length];
    for (let at = Math.floor((start + first) / (on + off)) * (on + off) - start; at < last; at += on + off) {
      const [from, to] = [Math.max(at, first) / length, Math.min(at + on, last) / length];
      if (from >= to) continue;
      for (const share of [from, to]) out.push(a[0] + share * (b[0] - a[0]), a[1] + share * (b[1] - a[1]));
    }
  }
  return Float32Array.from(out);
}

/** The isolines of nodal values on linear triangles, at each level: segments as point pairs. */
export function isolines(
  points: Float32Array,
  triangles: Uint32Array,
  values: Float32Array,
  levels: number[],
): Float32Array {
  // Doubled when full, so that a field of many triangles makes no array for each.
  let out = new Float32Array(1024);
  let used = 0;
  // Where a level crosses the edge from `a` to `b`, written after the points before it; nothing where it does not.
  const cross = (a: number, b: number, level: number): void => {
    const va = values[a];
    const vb = values[b];
    if (!((va <= level && vb > level) || (vb <= level && va > level))) return;
    const t = (level - va) / (vb - va);
    out[used] = points[2 * a] + t * (points[2 * b] - points[2 * a]);
    out[used + 1] = points[2 * a + 1] + t * (points[2 * b + 1] - points[2 * a + 1]);
    used += 2;
  };
  for (let k = 0; k < triangles.length; k += 3) {
    const a = triangles[k];
    const b = triangles[k + 1];
    const c = triangles[k + 2];
    const va = values[a];
    const vb = values[b];
    const vc = values[c];
    if (!(Number.isFinite(va) && Number.isFinite(vb) && Number.isFinite(vc))) continue;
    const low = Math.min(va, vb, vc);
    const high = Math.max(va, vb, vc);
    for (let at = 0; at < levels.length; at += 1) {
      const level = levels[at];
      if (level < low || level >= high) continue;
      // Three edges give six numbers at most.
      if (used + 6 > out.length) {
        const wider = new Float32Array(2 * out.length);
        wider.set(out);
        out = wider;
      }
      const before = used;
      cross(a, b, level);
      cross(b, c, level);
      cross(c, a, level);
      // A level through a vertex can cross one edge alone; such a point draws no segment.
      if (used - before !== 4) used = before;
    }
  }
  return out.slice(0, used);
}

/** The drawing of one map: the actors of its scene on a canvas, or what it holds of them while it rests. */
export class Drawing extends Staged {
  /** How long the last full drawing's frame took, from its start to the next frame, in ms. */
  frameMs = 0;
  /** The frames a gesture showed by moving the last drawing, not drawing again. */
  shifted = 0;
  /** The layers whose objects the last scene kept, by id. */
  kept: string[] = [];
  private drawn: Kept[] = [];
  private scene: MapScene | null = null;
  private styled: Look | null = null;
  private shownBy: (id: string) => boolean = () => true;
  /** The layers shown or hidden since the scene was given. */
  private readonly turned = new Map<string, boolean>();
  private pointed: Camera | null = null;
  private drawnWith: Camera | null = null;
  /** Where the camera looked when the dashes were last cut. */
  private dashedAt = "";

  constructor(container: HTMLElement, asked: Asked) {
    super(container, asked);
    this.camera.setParallelProjection(true);
    this.camera.setViewUp(0, 1, 0);
  }

  protected build(): void {
    if (this.styled === null) return;
    this.lay();
    this.restyle(this.styled);
  }

  protected clear(): void {
    for (const each of this.drawn) this.stage?.drop(each.actors, madeOf(each));
    this.drawn = [];
    this.drawnWith = null;
  }

  /**
   * Draw a scene's layers, each shown or not as `shown` says. A layer whose description, height and arrays are those
   * drawn already keeps its objects; the objects of every other are deleted.
   */
  setScene(scene: MapScene, look: Look, shown: (id: string) => boolean): void {
    this.scene = scene;
    this.shownBy = shown;
    this.turned.clear();
    this.lay();
    this.restyle(look);
    this.retry();
  }

  // Lay the scene held on the stage; nothing while the drawing rests.
  private lay(): void {
    const { scene, stage } = this;
    if (scene === null || stage === null) return;
    const before = this.drawn;
    this.drawn = [];
    this.kept = [];
    // A line made anew, as on the canvas of a drawing that wakes, is whole until its dashes are cut.
    this.dashedAt = "";
    // Taken out and put back in the scene's order, in which an edge's blended pixels lie over what is drawn before it.
    for (const each of before) for (const actor of each.actors) stage.renderer.removeActor(actor);
    try {
      scene.head.layers.forEach((layer, index) => {
        const z = (index + 1) * STEP_Z;
        // Cells whose bar the scene no longer holds are drawn as categories.
        const signature = JSON.stringify([z, barOf(scene, layer) !== null, layer]);
        const held = before.findIndex(
          (each) =>
            each.signature === signature && each.arrays.every(({ by, name, array }) => scene[by](name) === array),
        );
        let each: Kept;
        if (held >= 0) {
          [each] = before.splice(held, 1);
          this.kept.push(layer.id);
        } else {
          const arrays: Taken[] = [];
          const made = layerOf(scene, reading(scene, arrays), layer, z, stage);
          if (made === null) return;
          each = { ...made, signature, arrays };
        }
        this.drawn.push(each);
        for (const actor of each.actors) {
          actor.setVisibility(this.turned.get(layer.id) ?? this.shownBy(layer.id));
          stage.renderer.addActor(actor);
        }
      });
    } finally {
      for (const each of before) stage.drop(each.actors, madeOf(each));
    }
  }

  /** How many objects of vtk.js the layers are drawn by. */
  objects(): number {
    return this.drawn.reduce((total, each) => total + madeOf(each).length, 0);
  }

  /**
   * Colour the drawing by the theme and the scene's bars: its tables' side and range, its background and its lines.
   * A table or cells coloured by the same already are left, so that their buffers are not made again.
   */
  restyle(look: Look): void {
    this.styled = look;
    if (this.stage === null) return;
    const [r, g, b] = look.background;
    this.stage.renderer.setBackground(r, g, b, 1);
    const scene = this.scene;
    if (scene === null) return;
    for (const each of this.drawn) {
      if (each.table === null || each.bar === null) continue;
      const bar = scene.head.bars[each.bar];
      if (bar === undefined) continue;
      each.mapper?.setScalarRange(...spanOf(bar));
      const rows = scene.table(look.theme === "dark" ? bar.dark : bar.light);
      const painted = [rows, ...look.background];
      if (each.painted !== undefined && same(each.painted, painted)) continue;
      fillTable(each.table, rows, look.background);
      each.painted = painted;
    }
    for (const layer of scene.head.layers) {
      const each = this.drawn.find((drawn) => drawn.id === layer.id);
      if (each === undefined) continue;
      if (layer.kind === "lines") {
        const { colour, width } = lineOf(layer, look);
        const core = each.actors[each.actors.length - 1];
        ink(core, colour, width);
        if (layer.cased) ink(each.actors[0], look.background, width + CASING_PAST);
      } else if (layer.kind === "regions") {
        const { colour, width } = look.role(layer.role);
        for (const actor of each.actors) if (actor !== each.fill) ink(actor, colour, width);
        const fill = fillOf(layer, look);
        if (fill !== null) each.fill?.getProperty().setColor(...fill);
      } else if (layer.kind === "surface") {
        inkContours(each.actors.slice(1), look);
      } else if (layer.kind === "grid" && each.tiles !== undefined) {
        inkContours(each.actors.slice(each.tiles.length), look);
        const bar = barOf(scene, layer);
        if (bar === null) continue;
        const rows = scene.table(look.theme === "dark" ? bar.dark : bar.light);
        const painted = [rows, ...spanOf(bar), ...look.background];
        if (each.painted !== undefined && same(each.painted, painted)) continue;
        const texels = mapped(scene.values(layer.values), rows, ...spanOf(bar), look.background);
        const across = scene.values(layer.r).length - 1;
        for (const tile of each.tiles) tile.texture.setJsImageData(imageOf(texels, across, tile));
        each.painted = painted;
      } else if (layer.kind === "cells") {
        each.actors[0]?.getProperty().setEdgeColor(...look.role("mesh").colour);
        each.actors[1]?.getProperty().setColor(...look.role("mesh").colour);
        for (const actor of each.actors) actor.getProperty().setLineWidth(CELL_EDGE_WIDTH * devicePixelRatio);
        if (each.direct !== undefined) {
          const bar = barOf(scene, layer);
          const painted = [
            look.theme,
            ...look.background,
            layer.focus ? scene.indices(layer.focus) : null,
            ...(bar ? [scene.table(look.theme === "dark" ? bar.dark : bar.light), ...spanOf(bar)] : []),
          ];
          if (each.painted !== undefined && same(each.painted, painted)) continue;
          each.direct.getCellData().setScalars(scalars(cellColours(scene, layer, look), 4));
          each.direct.modified();
          each.painted = painted;
        }
      }
    }
  }

  /** Show or hide a layer. */
  show(id: string, shown: boolean): void {
    this.turned.set(id, shown);
    for (const actor of this.drawn.find((each) => each.id === id)?.actors ?? []) actor.setVisibility(shown);
  }

  /** Point the camera: `centre` at the canvas's centre, `scale` CSS pixels per nm. */
  look(camera: Camera): void {
    this.pointed = camera;
    const [r, z] = camera.centre;
    const view = this.camera;
    view.setFocalPoint(r, z, 0);
    view.setPosition(r, z, CAMERA_Z);
    view.setViewUp(0, 1, 0);
    view.setParallelScale(this.size[1] / 2 / camera.scale);
    view.setClippingRange(1, 2 * CAMERA_Z);
  }

  /** Draw, and time the frame; nothing where the canvas has no area or the drawing rests. */
  render(): boolean {
    const began = performance.now();
    if (this.canvas !== null) this.canvas.style.transform = "";
    this.dash();
    if (!super.render()) return false;
    this.drawnWith = this.pointed;
    requestAnimationFrame(() => {
      this.frameMs = performance.now() - began;
    });
    return true;
  }

  // Cut each dashed line's core for where the camera looks: a dash is as long on the screen at any scale, and only
  // those in sight are made, whatever the scale.
  private dash(): void {
    if (this.pointed === null) return;
    const { centre, scale } = this.pointed;
    const at = JSON.stringify([centre, scale, this.size]);
    if (at === this.dashedAt) return;
    this.dashedAt = at;
    const [across, up] = this.size.map((pixels) => pixels / 2 / scale);
    const box: Box = [centre[0] - across, centre[0] + across, centre[1] - up, centre[1] + up];
    for (const each of this.drawn) {
      if (each.dashed === undefined) continue;
      const { points, segments, dash, height } = each.dashed;
      const cut = dashes(points, segments, [dash[0] / scale, dash[1] / scale], box);
      const core = each.actors[each.actors.length - 1];
      const data = core.getMapper()?.getInputData() as vtkPolyData | undefined;
      data?.getPoints().setData(lifted(cut, height), 3);
      data?.setLines(lineCells(cut.length / 2, true));
      data?.modified();
    }
  }

  /** Whether a full drawing takes longer than a gesture's frame may: a gesture then moves the last one. */
  slow(): boolean {
    return this.frameMs > SLOW_FRAME_MS;
  }

  /**
   * Show the last drawing as `camera` sees it, moved and scaled by CSS, without drawing again;
   * false where nothing is drawn yet. The page's compositor moves it in a fraction of a frame.
   */
  shift(camera: Camera): boolean {
    const { drawnWith: from, canvas } = this;
    if (from === null || canvas === null || this.size[0] <= 0) return false;
    const k = camera.scale / from.scale;
    const dx = (from.centre[0] - camera.centre[0]) * camera.scale;
    const dy = (camera.centre[1] - from.centre[1]) * camera.scale;
    canvas.style.transformOrigin = "50% 50%";
    canvas.style.transform = `translate(${dx}px, ${dy}px) scale(${k})`;
    this.shifted += 1;
    return true;
  }

  /** The number of triangles the coloured layers draw. */
  triangles(): number {
    const scene = this.scene;
    if (scene === null) return 0;
    let total = 0;
    for (const layer of scene.head.layers) {
      if (layer.kind === "surface" || layer.kind === "cells") total += scene.triangles(layer.triangles).length / 3;
    }
    return total;
  }

  /** The ids of the layers drawn coloured by a bar's table. */
  colouredLayers(): string[] {
    return this.drawn.filter((each) => each.values !== undefined && each.bar !== null).map((each) => each.id);
  }

  /** Each coloured layer's values as drawn and the range its table spans, by the layer's id. */
  coloured(): Record<string, { values: number[]; range: [number, number] }> {
    const found: Record<string, { values: number[]; range: [number, number] }> = {};
    for (const each of this.drawn) {
      if (each.values === undefined || each.bar === null) continue;
      const bar = this.scene?.head.bars[each.bar];
      const range = each.mapper?.getScalarRange() ?? (bar ? spanOf(bar) : [0, 1]);
      found[each.id] = { values: Array.from(each.values), range: [range[0], range[1]] };
    }
    return found;
  }

  /** The number of cells a band outlines, each drawn edged over the wash. */
  outlined(): number {
    const scene = this.scene;
    if (scene === null) return 0;
    let total = 0;
    for (const layer of scene.head.layers) {
      if (layer.kind !== "cells" || !layer.outlined) continue;
      const cells = scene.triangles(layer.triangles).length / 3;
      for (const index of scene.indices(layer.outlined)) if (index < cells) total += 1;
    }
    return total;
  }

  /** The ids of the cells layers drawn with every cell's edges. */
  edged(): string[] {
    const scene = this.scene;
    if (scene === null) return [];
    const cells = new Set(scene.head.layers.filter((layer) => layer.kind === "cells").map((layer) => layer.id));
    return this.drawn
      .filter((each) => cells.has(each.id) && each.actors[0]?.getProperty().getEdgeVisibility())
      .map((each) => each.id);
  }
}

// The arrays a layer is built from are read through `from`, so that the next scene is held to them; what `restyle`
// reads anew at every scene is not.
function layerOf(scene: MapScene, from: Reader, layer: Layer, z: number, stage: Stage): Drawn | null {
  switch (layer.kind) {
    case "surface": {
      const points = from.points(layer.points);
      const triangles = from.triangles(layer.triangles);
      const values = from.values(layer.values);
      const data = vtkPolyData.newInstance();
      data.getPoints().setData(lifted(points, z), 3);
      data.setPolys(cellArray(triangles, 3));
      data.getPointData().setScalars(scalars(values));
      const { mapper, table } = coloured(data, scene, layer.bar);
      mapper.setInterpolateScalarsBeforeMapping(true);
      const surface = actorOf(mapper);
      const lines = isolines(points, triangles, values, layer.contours.levels);
      return { id: layer.id, actors: [surface, ...casedActors(lines, z, true)], bar: layer.bar, table, values, mapper };
    }
    case "cells": {
      const points = from.points(layer.points);
      const data = vtkPolyData.newInstance();
      data.getPoints().setData(lifted(points, z), 3);
      data.setPolys(cellArray(from.triangles(layer.triangles), 3));
      const values = from.values(layer.values);
      let mapper: vtkMapper;
      let table: vtkLookupTable | null = null;
      const category = !(layer.bar && barOf(scene, layer));
      const direct = category || Boolean(layer.focus) || Boolean(layer.outlined);
      let mapped: vtkMapper | undefined;
      if (layer.bar && !direct) {
        data.getCellData().setScalars(scalars(values));
        ({ mapper, table } = coloured(data, scene, layer.bar));
        mapped = mapper;
      } else {
        // The cells' colours are set by `restyle`, which follows the theme.
        mapper = vtkMapper.newInstance();
        mapper.setInputData(data);
        mapper.setColorModeToDirectScalars();
      }
      mapper.setScalarModeToUseCellData();
      const actor = actorOf(mapper);
      // A band's own outline stands in place of every cell's edges; the scene may hide the edges (`edges` false).
      actor.getProperty().setEdgeVisibility(!layer.outlined && layer.edges !== false);
      const actors = [actor];
      if (layer.outlined) {
        // A band's cells alone are edged, over the wash, as the classic view strokes the band.
        const all = from.triangles(layer.triangles);
        const band = from.indices(layer.outlined);
        const corners = new Uint32Array(3 * band.length);
        let used = 0;
        for (let k = 0; k < band.length; k += 1) {
          const at = 3 * band[k];
          if (at >= all.length) continue;
          corners[used] = all[at];
          corners[used + 1] = all[at + 1];
          corners[used + 2] = all[at + 2];
          used += 3;
        }
        const edged = vtkPolyData.newInstance();
        edged.getPoints().setData(lifted(points, z + STEP_Z / 2), 3);
        edged.setPolys(cellArray(corners.subarray(0, used), 3));
        const edges = vtkMapper.newInstance();
        edges.setInputData(edged);
        edges.setScalarVisibility(false);
        const outline = actorOf(edges);
        outline.getProperty().setRepresentationToWireframe();
        actors.push(outline);
      }
      return {
        id: layer.id,
        actors,
        bar: layer.bar ?? null,
        table,
        ...(category ? {} : { values }),
        ...(mapped ? { mapper: mapped } : {}),
        ...(direct ? { direct: data } : {}),
      };
    }
    case "grid": {
      const r = from.values(layer.r);
      const zs = from.values(layer.z);
      const values = from.values(layer.values);
      const nr = r.length - 1;
      const nz = zs.length - 1;
      if (nr < 1 || nz < 1 || values.length !== nr * nz) {
        throw new Error(`The map's grid ${layer.id} holds ${values.length} values for ${nr} by ${nz} quads.`);
      }
      const tiles: Tile[] = [];
      const most = stage.largest();
      for (let j = 0; j < nz; j += most) {
        for (let i = 0; i < nr; i += most) {
          const across = Math.min(most, nr - i);
          const up = Math.min(most, nz - j);
          const tile = tileOf(r.subarray(i, i + across + 1), zs.subarray(j, j + up + 1), z);
          tiles.push({ ...tile, i, j, across, up });
        }
      }
      const actors = tiles.map((tile) => tile.actor);
      if (layer.contours) actors.push(...casedActors(from.points(layer.contours.lines), z, true));
      return { id: layer.id, actors, bar: layer.bar, table: null, values, tiles };
    }
    case "lines": {
      const points = from.points(layer.points);
      const actors = layer.cased
        ? casedActors(points, z, layer.segments)
        : [linesActor(lifted(points, z), lineCells(points.length / 2, layer.segments))];
      const dash = dashOf(layer);
      const dashed = dash === null ? undefined : { points, segments: layer.segments, dash, height: coreAt(z) };
      return { id: layer.id, actors, bar: null, table: null, dashed };
    }
    case "regions": {
      const actors = layer.rings.map((ring) => {
        const points = from.points(ring);
        return linesActor(lifted(points, z), lineCells(points.length / 2, false, true));
      });
      if (!(layer.fill && layer.points && layer.triangles)) return { id: layer.id, actors, bar: null, table: null };
      const data = vtkPolyData.newInstance();
      data.getPoints().setData(lifted(from.points(layer.points), z - STEP_Z / 2), 3);
      data.setPolys(cellArray(from.triangles(layer.triangles), 3));
      const mapper = vtkMapper.newInstance();
      mapper.setInputData(data);
      mapper.setScalarVisibility(false);
      const fill = actorOf(mapper);
      return { id: layer.id, actors: [fill, ...actors], bar: null, table: null, fill };
    }
    default:
      // Points and labels are the furniture's.
      return null;
  }
}

/** The height of a line over a picture, above its casing. */
const coreAt = (z: number): number => z + STEP_Z / 2;

/** A line over a picture: its casing, then its core. */
function casedActors(points: Float32Array, z: number, segments: boolean): vtkActor[] {
  return [z + STEP_Z / 4, coreAt(z)].map((height) =>
    linesActor(lifted(points, height), lineCells(points.length / 2, segments)),
  );
}

function inkContours([casing, core]: vtkActor[], look: Look): void {
  if (casing !== undefined) ink(casing, look.background, CASING_WIDTH);
  if (core !== undefined) ink(core, look.ink, CONTOUR_WIDTH);
}

/** Give a line's actor its colour and its width in CSS pixels. */
function ink(actor: vtkActor, colour: Colour, width: number): void {
  actor.getProperty().setColor(...colour);
  actor.getProperty().setLineWidth(width * devicePixelRatio);
}

function actorOf(mapper: vtkMapper): vtkActor {
  const actor = vtkActor.newInstance();
  actor.setMapper(mapper);
  actor.getProperty().setLighting(false);
  actor.setForceOpaque(true);
  return actor;
}

/**
 * The cells' edges a rectangle with a texture is cut at, by index: its two ends and each edge where the cells' size
 * changes, as between a difference's small cells over the pore and its large ones beyond. Between two cuts the cells
 * are of one size, as a texture's texels are: no edge lies more than a hundredth of a cell from its place among even
 * cells. A part that is not even is cut at the edge furthest from its place, which is where two sizes meet, however
 * little they differ: over hundreds of cells, sizes 0.3 % apart move an edge by a whole cell.
 */
function cutsOf(edges: Float32Array): number[] {
  const n = edges.length - 1;
  const cuts = [0, n];
  const parts: [number, number][] = [[0, n]];
  for (let part = parts.pop(); part !== undefined; part = parts.pop()) {
    const [from, to] = part;
    const step = (edges[to] - edges[from]) / (to - from);
    let furthest = 0.01 * Math.abs(step);
    let turn = from;
    for (let k = from + 1; k < to; k += 1) {
      const off = Math.abs(edges[k] - (edges[from] + (k - from) * step));
      if (off > furthest) [furthest, turn] = [off, k];
    }
    if (turn === from) continue;
    cuts.push(turn);
    parts.push([from, turn], [turn, to]);
  }
  return cuts.sort((one, other) => one - other);
}

/**
 * A rectangle over the cells between the edges `r` and `z` with a texture sampled nearest, so that each texel is a crisp
 * cell. vtk.js turns an image over as it uploads it: the image's first row, the cells at the first z, stands at t = 1.
 */
function tileOf(r: Float32Array, z: Float32Array, height: number): Pick<Tile, "actor" | "texture"> {
  const across = cutsOf(r);
  const up = cutsOf(z);
  const wide = across.length;
  const points = new Float32Array(2 * wide * up.length);
  const at = new Float32Array(points.length);
  const quads = new Uint32Array(4 * (wide - 1) * (up.length - 1));
  let used = 0;
  for (let j = 0; j < up.length; j += 1) {
    for (let i = 0; i < wide; i += 1) {
      const k = j * wide + i;
      points[2 * k] = r[across[i]];
      points[2 * k + 1] = z[up[j]];
      at[2 * k] = across[i] / (r.length - 1);
      at[2 * k + 1] = 1 - up[j] / (z.length - 1);
      if (i === 0 || j === 0) continue;
      quads[used] = k - wide - 1;
      quads[used + 1] = k - wide;
      quads[used + 2] = k;
      quads[used + 3] = k - 1;
      used += 4;
    }
  }
  const data = vtkPolyData.newInstance();
  data.getPoints().setData(lifted(points, height), 3);
  data.setPolys(cellArray(quads, 4));
  data.getPointData().setTCoords(vtkDataArray.newInstance({ name: "TCoords", values: at, numberOfComponents: 2 }));
  const mapper = vtkMapper.newInstance();
  mapper.setInputData(data);
  mapper.setScalarVisibility(false);
  // Resizable, or vtk.js could not give the texture other texels when the theme or the bar changes.
  const texture = vtkTexture.newInstance({ resizable: true });
  texture.setInterpolate(false);
  texture.setEdgeClamp(true);
  const actor = actorOf(mapper);
  actor.addTexture(texture);
  return { actor, texture };
}

/** A tile's image out of a grid's RGBA, `width` cells a row. */
function imageOf(texels: Uint8Array<ArrayBuffer>, width: number, { i, j, across, up }: Tile): ImageData {
  if (across === width) {
    return new ImageData(new Uint8ClampedArray(texels.buffer, 4 * j * width, 4 * up * width), across, up);
  }
  const out = new Uint8ClampedArray(4 * across * up);
  for (let row = 0; row < up; row += 1) {
    const from = 4 * ((j + row) * width + i);
    out.set(texels.subarray(from, from + 4 * across), 4 * row * across);
  }
  return new ImageData(out, across, up);
}

function linesActor(points: Float32Array, cells: vtkCellArray): vtkActor {
  const data = vtkPolyData.newInstance();
  data.getPoints().setData(points, 3);
  data.setLines(cells);
  const mapper = vtkMapper.newInstance();
  mapper.setInputData(data);
  mapper.setScalarVisibility(false);
  return actorOf(mapper);
}

/** The range a bar's table spans, in its coordinate: its span, one wide where its ends meet. */
function spanOf(bar: MapScene["head"]["bars"][string]): [number, number] {
  const [low, high] = bar.span;
  return [low, high === low ? low + 1 : high];
}

/** A mapper through its bar's lookup table, over the bar's span: the layer's values are in its coordinate. */
function coloured(data: vtkPolyData, scene: MapScene, barName: string): { mapper: vtkMapper; table: vtkLookupTable } {
  const bar = scene.head.bars[barName];
  if (bar === undefined) throw new Error(`The map's layer names a bar it does not hold: ${barName}.`);
  const table = vtkLookupTable.newInstance();
  const mapper = vtkMapper.newInstance();
  mapper.setInputData(data);
  mapper.setLookupTable(table);
  mapper.setUseLookupTableScalarRange(false);
  mapper.setScalarRange(...spanOf(bar));
  mapper.setColorModeToMapScalars();
  return { mapper, table };
}

/** Load a colour table into a lookup table; a value that is not finite takes the canvas's colour. */
function fillTable(table: vtkLookupTable, rows: Uint8Array, background: Colour): void {
  table.setNanColor([...background, 1]);
  table.setTable(vtkDataArray.newInstance({ values: Uint8Array.from(rows), numberOfComponents: 4 }));
  table.modified();
}

/** A colour laid at `share` over another, as the canvas blends a translucent fill. */
function over(colour: Colour, under: Colour, share: number): Colour {
  return colour.map((channel, k) => share * channel + (1 - share) * under[k]) as Colour;
}

/** A colour's channels as bytes. */
function bytesOf(colour: Colour): Uint8Array {
  return Uint8Array.from([...colour.map((channel) => Math.round(channel * 255)), 255]);
}

/** Give entry `k` of an RGBA list the opaque colour of entry `row` of another. */
function paint(out: Uint8Array, k: number, colours: Uint8Array, row: number): void {
  out[4 * k] = colours[4 * row];
  out[4 * k + 1] = colours[4 * row + 1];
  out[4 * k + 2] = colours[4 * row + 2];
  out[4 * k + 3] = 255;
}

/** Each cell's RGBA through a bar's table over its span `[low, high]`; a value that is not finite takes `blank`. */
function mapped(
  values: Float32Array,
  table: Uint8Array,
  low: number,
  high: number,
  blank: Colour,
): Uint8Array<ArrayBuffer> {
  const rows = table.length / 4;
  const span = high === low ? 1 : high - low;
  const empty = bytesOf(blank);
  const out = new Uint8Array(values.length * 4);
  for (let k = 0; k < values.length; k += 1) {
    if (!Number.isFinite(values[k]) || rows < 1) {
      paint(out, k, empty, 0);
      continue;
    }
    paint(out, k, table, Math.min(rows - 1, Math.max(0, Math.floor(((values[k] - low) / span) * rows))));
  }
  return out;
}

/**
 * Each cell's RGBA, by its category or its bar: where the layer has a focus, the cells outside it
 * recede in grey; where it has a band, the cells outside it are washed by the canvas's colour and
 * those inside it keep their own colours.
 */
function cellColours(scene: MapScene, layer: CellsLayer, look: Look): Uint8Array {
  const values = scene.values(layer.values);
  const bar = barOf(scene, layer);
  const out = bar
    ? mapped(values, scene.table(look.theme === "dark" ? bar.dark : bar.light), ...spanOf(bar), look.background)
    : categories(values, layer.palette ?? [], look);
  // A band's cells keep their own colours over a focus, as the classic view fills them again.
  const own = out.slice();
  const cells = values.length;
  if (layer.focus) {
    const kept = new Uint8Array(cells);
    for (const index of scene.indices(layer.focus)) if (index < cells) kept[index] = 1;
    const grey = bytesOf(RECEDING[look.theme]);
    for (let k = 0; k < cells; k += 1) if (!kept[k]) paint(out, k, grey, 0);
  }
  if (layer.outlined) {
    const band = new Uint8Array(cells);
    for (const index of scene.indices(layer.outlined)) if (index < cells) band[index] = 1;
    const canvas = look.background.map((channel) => channel * 255);
    for (let k = 0; k < cells; k += 1) {
      if (band[k]) {
        paint(out, k, own, k);
        continue;
      }
      for (let c = 0; c < 3; c += 1) out[4 * k + c] = Math.round(WASH * canvas[c] + (1 - WASH) * out[4 * k + c]);
    }
  }
  return out;
}

/** Each cell's RGBA by its category's colour; a value outside the palette takes the canvas's colour. */
function categories(values: Float32Array, palette: string[], look: Look): Uint8Array {
  const colours = palette.map((text) => bytesOf(look.parse(text)));
  const blank = bytesOf(look.background);
  const out = new Uint8Array(values.length * 4);
  for (let k = 0; k < values.length; k += 1) {
    paint(out, k, colours[Math.round(values[k])] ?? blank, 0);
  }
  return out;
}
