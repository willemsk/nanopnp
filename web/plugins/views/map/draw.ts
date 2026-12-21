// The map's drawing in vtk.js (D4): one poly data and mapper per coloured layer through its bar's
// lookup table over the bar's span, its values in the bar's coordinate, or its own cells' colours, line actors for lines, contours and regions' rings over
// their fills, and a parallel camera that keeps one nanometre equal on both axes. No interactor of
// vtk's: the view moves the camera itself.

import "@kitware/vtk.js/Rendering/Profiles/Geometry";
import vtkCellArray from "@kitware/vtk.js/Common/Core/CellArray";
import vtkDataArray from "@kitware/vtk.js/Common/Core/DataArray";
import vtkLookupTable from "@kitware/vtk.js/Common/Core/LookupTable";
import vtkPolyData from "@kitware/vtk.js/Common/DataModel/PolyData";
import vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import vtkMapper from "@kitware/vtk.js/Rendering/Core/Mapper";
import vtkRenderer from "@kitware/vtk.js/Rendering/Core/Renderer";
import vtkRenderWindow from "@kitware/vtk.js/Rendering/Core/RenderWindow";
import vtkOpenGLRenderWindow from "@kitware/vtk.js/Rendering/OpenGL/RenderWindow";
import { barOf, type Layer, type MapScene } from "./scene";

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
}

/** A layer of cells. */
type CellsLayer = Extract<Layer, { kind: "cells" }>;

// Each layer is drawn this far above the one before it, in nm, so lines stand over surfaces.
const STEP_Z = 0.01;
const CAMERA_Z = 1000;
const CONTOUR_OPACITY = 0.6;
// A full drawing whose frame takes longer than this, in ms, is too slow to follow a gesture: the
// software renderer's on a large mesh. Two frames at 60 Hz.
const SLOW_FRAME_MS = 34;
const CELL_EDGE_WIDTH = 0.5;
/** What is not picked recedes in a grey that reads on either theme's canvas, as the classic view's. */
export const RECEDING: Record<Look["theme"], Colour> = {
  light: [0xd8 / 255, 0xd8 / 255, 0xd8 / 255],
  dark: [0x4a / 255, 0x4d / 255, 0x55 / 255],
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
    for (let k = 0; k < pairs; k += 1) out.set([2, 2 * k, 2 * k + 1], 3 * k);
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

/** The isolines of nodal values on linear triangles, at each level: segments as point pairs. */
export function isolines(
  points: Float32Array,
  triangles: Uint32Array,
  values: Float32Array,
  levels: number[],
): Float32Array {
  const out: number[] = [];
  const cross = (a: number, b: number, level: number): void => {
    const t = (level - values[a]) / (values[b] - values[a]);
    out.push(
      points[2 * a] + t * (points[2 * b] - points[2 * a]),
      points[2 * a + 1] + t * (points[2 * b + 1] - points[2 * a + 1]),
    );
  };
  for (let k = 0; k < triangles.length; k += 3) {
    const [a, b, c] = [triangles[k], triangles[k + 1], triangles[k + 2]];
    const va = values[a];
    const vb = values[b];
    const vc = values[c];
    if (!(Number.isFinite(va) && Number.isFinite(vb) && Number.isFinite(vc))) continue;
    const low = Math.min(va, vb, vc);
    const high = Math.max(va, vb, vc);
    for (const level of levels) {
      if (level < low || level >= high) continue;
      const before = out.length;
      for (const [p, q] of [
        [a, b],
        [b, c],
        [c, a],
      ]) {
        const vp = values[p];
        const vq = values[q];
        if ((vp <= level && vq > level) || (vq <= level && vp > level)) cross(p, q, level);
      }
      // A level through a vertex can cross one edge alone; such a point draws no segment.
      if (out.length - before !== 4) out.length = before;
    }
  }
  return new Float32Array(out);
}

/** The drawing of one map: its canvas, held for the view's life, and the actors of its scene. */
export class Drawing {
  readonly window = vtkRenderWindow.newInstance();
  readonly renderer = vtkRenderer.newInstance();
  readonly gl = vtkOpenGLRenderWindow.newInstance();
  readonly canvas: HTMLCanvasElement;
  frames = 0;
  contextLost = 0;
  /** How long the last full drawing's frame took, from its start to the next frame, in ms. */
  frameMs = 0;
  /** The frames a gesture showed by moving the last drawing, not drawing again. */
  shifted = 0;
  private drawn: Drawn[] = [];
  private scene: MapScene | null = null;
  private size: [number, number] = [0, 0];
  private pointed: Camera | null = null;
  private drawnWith: Camera | null = null;

  constructor(container: HTMLElement) {
    this.window.addRenderer(this.renderer);
    this.window.addView(this.gl);
    this.gl.setContainer(container);
    const canvas = this.gl.getCanvas();
    if (canvas === null) throw new Error("vtk.js made no canvas for the map.");
    this.canvas = canvas;
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.display = "block";
    canvas.addEventListener("webglcontextlost", () => {
      this.contextLost += 1;
    });
    const camera = this.renderer.getActiveCamera();
    camera.setParallelProjection(true);
    camera.setViewUp(0, 1, 0);
  }

  /** Build the actors of a scene, each layer shown or not as `shown` says. */
  setScene(scene: MapScene, look: Look, shown: (id: string) => boolean): void {
    for (const each of this.drawn) for (const actor of each.actors) this.renderer.removeActor(actor);
    this.drawn = [];
    this.scene = scene;
    scene.head.layers.forEach((layer, index) => {
      const made = this.layer(scene, layer, (index + 1) * STEP_Z);
      if (made === null) return;
      for (const actor of made.actors) {
        actor.setVisibility(shown(layer.id));
        this.renderer.addActor(actor);
      }
      this.drawn.push(made);
    });
    this.restyle(look);
  }

  /** Colour the drawing by the theme: its tables' side, its background and its lines. */
  restyle(look: Look): void {
    const [r, g, b] = look.background;
    this.renderer.setBackground(r, g, b, 1);
    const scene = this.scene;
    if (scene === null) return;
    for (const each of this.drawn) {
      if (each.table === null || each.bar === null) continue;
      const bar = scene.head.bars[each.bar];
      if (bar === undefined) continue;
      fillTable(each.table, scene.table(look.theme === "dark" ? bar.dark : bar.light), look.background);
    }
    for (const layer of scene.head.layers) {
      const each = this.drawn.find((drawn) => drawn.id === layer.id);
      if (each === undefined) continue;
      if (layer.kind === "lines" || layer.kind === "regions") {
        const { colour: roleColour, width } = look.role(layer.role);
        const colour = layer.kind === "lines" && layer.colour ? look.parse(layer.colour) : roleColour;
        for (const actor of each.actors) {
          if (actor === each.fill) continue;
          actor.getProperty().setColor(...colour);
          actor.getProperty().setLineWidth(width * devicePixelRatio);
        }
        const fill = layer.kind === "regions" ? fillOf(layer, look) : null;
        if (fill !== null) each.fill?.getProperty().setColor(...fill);
      } else if (layer.kind === "surface") {
        const contours = each.actors[1];
        contours?.getProperty().setColor(...look.ink);
      } else if (layer.kind === "cells") {
        each.actors[0]?.getProperty().setEdgeColor(...look.role("mesh").colour);
        each.actors[1]?.getProperty().setColor(...look.role("mesh").colour);
        if (each.direct !== undefined) {
          each.direct.getCellData().setScalars(scalars(cellColours(scene, layer, look), 4));
          each.direct.modified();
        }
      }
    }
  }

  /** Show or hide a layer. */
  show(id: string, shown: boolean): void {
    for (const actor of this.drawn.find((each) => each.id === id)?.actors ?? []) actor.setVisibility(shown);
  }

  /** The canvas's size in CSS pixels; the camera keeps its scale. */
  resize(width: number, height: number): void {
    this.size = [width, height];
    this.gl.setSize(
      Math.max(1, Math.floor(width * devicePixelRatio)),
      Math.max(1, Math.floor(height * devicePixelRatio)),
    );
  }

  /** Point the camera: `centre` at the canvas's centre, `scale` CSS pixels per nm. */
  look(camera: Camera): void {
    this.pointed = camera;
    const [r, z] = camera.centre;
    const view = this.renderer.getActiveCamera();
    view.setFocalPoint(r, z, 0);
    view.setPosition(r, z, CAMERA_Z);
    view.setViewUp(0, 1, 0);
    view.setParallelScale(this.size[1] / 2 / camera.scale);
    view.setClippingRange(1, 2 * CAMERA_Z);
  }

  /** Draw; nothing where the canvas has no area. */
  render(): boolean {
    if (this.size[0] <= 0 || this.size[1] <= 0) return false;
    const began = performance.now();
    this.canvas.style.transform = "";
    this.window.render();
    this.drawnWith = this.pointed;
    this.frames += 1;
    requestAnimationFrame(() => {
      this.frameMs = performance.now() - began;
    });
    return true;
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
    const from = this.drawnWith;
    if (from === null || this.size[0] <= 0) return false;
    const k = camera.scale / from.scale;
    const dx = (from.centre[0] - camera.centre[0]) * camera.scale;
    const dy = (camera.centre[1] - from.centre[1]) * camera.scale;
    this.canvas.style.transformOrigin = "50% 50%";
    this.canvas.style.transform = `translate(${dx}px, ${dy}px) scale(${k})`;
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

  /** Draw now and read the canvas in the same task, before the browser clears it; null where it has no area. */
  read(): string | null {
    return this.render() ? this.canvas.toDataURL("image/png") : null;
  }

  /**
   * Draw once at `scale` times the canvas's CSS size and return the picture as a PNG's data address, the canvas
   * given back its size after.
   */
  async capture(scale: number): Promise<string> {
    const [width, height] = this.size;
    this.gl.setSize(Math.max(1, Math.round(width * scale)), Math.max(1, Math.round(height * scale)));
    try {
      const [image] = this.window.captureImages("image/png");
      if (image === undefined) throw new Error("The map's canvas gave no picture.");
      return await image;
    } finally {
      this.resize(width, height);
    }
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

  dispose(): void {
    this.gl.setContainer(null);
    this.window.delete();
    this.renderer.delete();
    this.gl.delete();
  }

  private layer(scene: MapScene, layer: Layer, z: number): Drawn | null {
    switch (layer.kind) {
      case "surface": {
        const points = scene.points(layer.points);
        const triangles = scene.triangles(layer.triangles);
        const values = scene.values(layer.values);
        const data = vtkPolyData.newInstance();
        data.getPoints().setData(lifted(points, z), 3);
        data.setPolys(cellArray(triangles, 3));
        data.getPointData().setScalars(scalars(values));
        const { mapper, table } = coloured(data, scene, layer.bar);
        mapper.setInterpolateScalarsBeforeMapping(true);
        const surface = actorOf(mapper);
        const lines = isolines(points, triangles, values, layer.contours.levels);
        const contour = linesActor(lifted(lines, z + STEP_Z / 2), lineCells(lines.length / 2, true));
        contour.getProperty().setOpacity(CONTOUR_OPACITY);
        contour.getProperty().setLineWidth(devicePixelRatio);
        return { id: layer.id, actors: [surface, contour], bar: layer.bar, table, values, mapper };
      }
      case "cells": {
        const points = scene.points(layer.points);
        const data = vtkPolyData.newInstance();
        data.getPoints().setData(lifted(points, z), 3);
        data.setPolys(cellArray(scene.triangles(layer.triangles), 3));
        const values = scene.values(layer.values);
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
        actor.getProperty().setLineWidth(CELL_EDGE_WIDTH * devicePixelRatio);
        const actors = [actor];
        if (layer.outlined) {
          // A band's cells alone are edged, over the wash, as the classic view strokes the band.
          const all = scene.triangles(layer.triangles);
          const band = Array.from(scene.indices(layer.outlined)).filter((index) => 3 * index < all.length);
          const edged = vtkPolyData.newInstance();
          edged.getPoints().setData(lifted(points, z + STEP_Z / 2), 3);
          edged.setPolys(
            cellArray(Uint32Array.from(band.flatMap((index) => [...all.subarray(3 * index, 3 * index + 3)])), 3),
          );
          const edges = vtkMapper.newInstance();
          edges.setInputData(edged);
          edges.setScalarVisibility(false);
          const outline = actorOf(edges);
          outline.getProperty().setRepresentationToWireframe();
          outline.getProperty().setLineWidth(CELL_EDGE_WIDTH * devicePixelRatio);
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
        const r = scene.values(layer.r);
        const zs = scene.values(layer.z);
        const values = scene.values(layer.values);
        const nr = r.length - 1;
        const nz = zs.length - 1;
        if (nr < 1 || nz < 1 || values.length !== nr * nz) {
          throw new Error(`The map's grid ${layer.id} holds ${values.length} values for ${nr} by ${nz} quads.`);
        }
        const corners = new Float32Array((nr + 1) * (nz + 1) * 2);
        for (let j = 0; j <= nz; j += 1) {
          for (let i = 0; i <= nr; i += 1) corners.set([r[i], zs[j]], 2 * (j * (nr + 1) + i));
        }
        const quads = new Uint32Array(nr * nz * 4);
        for (let j = 0; j < nz; j += 1) {
          for (let i = 0; i < nr; i += 1) {
            const at = j * (nr + 1) + i;
            quads.set([at, at + 1, at + nr + 2, at + nr + 1], 4 * (j * nr + i));
          }
        }
        const data = vtkPolyData.newInstance();
        data.getPoints().setData(lifted(corners, z), 3);
        data.setPolys(cellArray(quads, 4));
        data.getCellData().setScalars(scalars(values));
        const { mapper, table } = coloured(data, scene, layer.bar);
        mapper.setScalarModeToUseCellData();
        return { id: layer.id, actors: [actorOf(mapper)], bar: layer.bar, table, values, mapper };
      }
      case "lines": {
        const points = scene.points(layer.points);
        const actor = linesActor(lifted(points, z), lineCells(points.length / 2, layer.segments));
        return { id: layer.id, actors: [actor], bar: null, table: null };
      }
      case "regions": {
        const actors = layer.rings.map((ring) => {
          const points = scene.points(ring);
          return linesActor(lifted(points, z), lineCells(points.length / 2, false, true));
        });
        if (!(layer.fill && layer.points && layer.triangles)) return { id: layer.id, actors, bar: null, table: null };
        const data = vtkPolyData.newInstance();
        data.getPoints().setData(lifted(scene.points(layer.points), z - STEP_Z / 2), 3);
        data.setPolys(cellArray(scene.triangles(layer.triangles), 3));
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
}

function actorOf(mapper: vtkMapper): vtkActor {
  const actor = vtkActor.newInstance();
  actor.setMapper(mapper);
  actor.getProperty().setLighting(false);
  actor.setForceOpaque(true);
  return actor;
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

/** Each cell's RGBA through a bar's table over its span `[low, high]`; a value that is not finite takes `blank`. */
function mapped(values: Float32Array, table: Uint8Array, low: number, high: number, blank: Colour): Uint8Array {
  const rows = table.length / 4;
  const span = high === low ? 1 : high - low;
  const out = new Uint8Array(values.length * 4);
  for (let k = 0; k < values.length; k += 1) {
    if (!Number.isFinite(values[k]) || rows < 1) {
      out.set([...blank.map((channel) => Math.round(channel * 255)), 255], 4 * k);
      continue;
    }
    const row = Math.min(rows - 1, Math.max(0, Math.floor(((values[k] - low) / span) * rows)));
    out.set([table[4 * row], table[4 * row + 1], table[4 * row + 2], 255], 4 * k);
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
    const grey = RECEDING[look.theme].map((channel) => Math.round(channel * 255));
    for (let k = 0; k < cells; k += 1) if (!kept[k]) out.set([grey[0], grey[1], grey[2], 255], 4 * k);
  }
  if (layer.outlined) {
    const band = new Uint8Array(cells);
    for (const index of scene.indices(layer.outlined)) if (index < cells) band[index] = 1;
    const canvas = look.background.map((channel) => channel * 255);
    for (let k = 0; k < cells; k += 1) {
      if (band[k]) {
        out.set(own.subarray(4 * k, 4 * k + 4), 4 * k);
        continue;
      }
      for (let c = 0; c < 3; c += 1) out[4 * k + c] = Math.round(WASH * canvas[c] + (1 - WASH) * out[4 * k + c]);
    }
  }
  return out;
}

/** Each cell's RGBA by its category's colour; a value outside the palette takes the canvas's colour. */
function categories(values: Float32Array, palette: string[], look: Look): Uint8Array {
  const colours = palette.map((text) => look.parse(text).map((channel) => Math.round(channel * 255)));
  const blank = look.background.map((channel) => Math.round(channel * 255));
  const out = new Uint8Array(values.length * 4);
  for (let k = 0; k < values.length; k += 1) {
    const colour = colours[Math.round(values[k])] ?? blank;
    out.set([colour[0], colour[1], colour[2], 255], 4 * k);
  }
  return out;
}
