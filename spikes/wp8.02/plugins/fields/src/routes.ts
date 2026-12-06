// The map's routes (D4; WP8.02's D1). Each draws the same four layers, surface, contours, outline and
// mesh, from the server's arrays. Plotly's three are here, behind PlotlyRenderer: `heatmap` the raster,
// `contour` the raster filled between levels, `mesh3d` the corner triangles seen from above, one
// triangle a cell. `canvas` and `vtk` draw the corner triangles themselves (renderer.ts). A route
// computes geometry alone (edges, isolines); every value a reader is shown is the server's (D5).

import Plotly from "plotly.js-dist-min";
import type { MapRenderer } from "./renderer";
import type { MeshData, Outline, RasterData } from "./shared/api";
import { purgePlot, resizePlot, type Scale } from "./shared/plots";

export type PlotlyRoute = "heatmap" | "contour" | "mesh3d";
export type Route = PlotlyRoute | "canvas" | "vtk";
export const ROUTES: Route[] = ["heatmap", "contour", "mesh3d", "canvas", "vtk"];
export type Layer = "surface" | "contours" | "outline" | "mesh";
export const LAYERS: Layer[] = ["surface", "contours", "outline", "mesh"];
export interface Range { r: [number, number]; z: [number, number] }
export interface Point { r: number; z: number }

export interface MapData { mesh: MeshData; raster: RasterData; outline: Outline }
export interface MapLook { route: Route; layers: Layer[]; scale: Scale; label: string; unit: string }
export interface Marks { cutZ: number; probes: Point[]; crosshair: Point | null }

const LEVELS = 12;
const CONFIG = { responsive: false, displaylogo: false, displayModeBar: false, scrollZoom: true };

function tokens() {
  const style = getComputedStyle(document.documentElement);
  const read = (name: string, fallback: string) => style.getPropertyValue(name).trim() || fallback;
  return {
    paper: read("--canvas-plot", "#ffffff"),
    ink: read("--canvas-plot-ink", "#16181d"),
    line: read("--line", "#d9dce3"),
    accent: read("--accent", "#5b3fd6"),
    muted: read("--muted", "#4f5563"),
  };
}

/** Polylines as one array per axis, NaN between pieces, as Plotly's line traces take them. */
export interface Lines { x: Float32Array; y: Float32Array }

function lines(count: number, fill: (k: number, out: [number, number, number, number]) => void): Lines {
  const x = new Float32Array(3 * count), y = new Float32Array(3 * count), seg: [number, number, number, number] = [0, 0, 0, 0];
  for (let k = 0; k < count; k++) {
    fill(k, seg);
    x[3 * k] = seg[0]; y[3 * k] = seg[1]; x[3 * k + 1] = seg[2]; y[3 * k + 1] = seg[3]; x[3 * k + 2] = NaN; y[3 * k + 2] = NaN;
  }
  return { x, y };
}

/** Each triangle edge once. */
function edges(mesh: MeshData): Lines {
  const { triangles: t, vertices: v } = mesh, n = v.length / 2, seen = new Set<number>(), kept: number[] = [];
  for (let k = 0; k < t.length; k += 3) {
    for (const [a, b] of [[t[k], t[k + 1]], [t[k + 1], t[k + 2]], [t[k + 2], t[k]]]) {
      const key = a < b ? a * n + b : b * n + a;
      if (!seen.has(key)) { seen.add(key); kept.push(a, b); }
    }
  }
  return lines(kept.length / 2, (k, s) => { const a = kept[2 * k], b = kept[2 * k + 1]; s[0] = v[2 * a]; s[1] = v[2 * a + 1]; s[2] = v[2 * b]; s[3] = v[2 * b + 1]; });
}

/** Isolines over the corner triangles by linear interpolation along each edge: every route's contours. */
function isolines(mesh: MeshData, levels: number[]): Lines {
  const { triangles: t, vertices: v, values: f } = mesh, out: number[] = [];
  for (let k = 0; k < t.length; k += 3) {
    const ids = [t[k], t[k + 1], t[k + 2]], vals = ids.map((i) => f[i]);
    const lo = Math.min(...vals), hi = Math.max(...vals);
    for (const level of levels) {
      if (level <= lo || level > hi) continue;
      const cross: number[] = [];
      for (let e = 0; e < 3; e++) {
        const a = ids[e], b = ids[(e + 1) % 3], fa = vals[e], fb = vals[(e + 1) % 3];
        if ((fa < level) !== (fb < level)) {
          const s = (level - fa) / (fb - fa);
          cross.push(v[2 * a] + s * (v[2 * b] - v[2 * a]), v[2 * a + 1] + s * (v[2 * b + 1] - v[2 * a + 1]));
        }
      }
      if (cross.length === 4) out.push(...cross);
    }
  }
  return lines(out.length / 4, (k, s) => { s[0] = out[4 * k]; s[1] = out[4 * k + 1]; s[2] = out[4 * k + 2]; s[3] = out[4 * k + 3]; });
}

const levelsOf = (min: number, max: number) => Array.from({ length: LEVELS }, (_, i) => min + ((i + 0.5) * (max - min)) / LEVELS);

/** The geometry each route draws, computed once per data. */
export interface Prepared { data: MapData; edges: Lines; outline: Lines; isolines: Lines; rows: Float32Array[]; min: number; max: number }

export function prepare(data: MapData): Prepared {
  const { raster, mesh, outline } = data, nr = raster.r.length;
  const rows = Array.from(raster.z, (_, iz) => raster.values.subarray(iz * nr, (iz + 1) * nr));
  return {
    data,
    edges: edges(mesh),
    outline: lines(outline.segments.length, (k, s) => { [s[0], s[1], s[2], s[3]] = outline.segments[k]; }),
    isolines: isolines(mesh, levelsOf(raster.min, raster.max)),
    rows,
    min: raster.min,
    max: raster.max,
  };
}

const flat = (n: number, value: number) => new Float32Array(n).fill(value);

/** The traces of one route, in a fixed order: the marks' trace is always last. */
function traces(p: Prepared, look: MapLook, marks: Marks): any[] {
  const t = tokens(), on = (layer: Layer) => look.layers.includes(layer);
  const colorbar = { title: { text: `${look.label} (${look.unit})`, side: "right" }, outlinecolor: t.ink, outlinewidth: 1, tickfont: { color: t.ink } };
  const { raster, mesh } = p.data;
  const out: any[] = [];
  if (look.route === "mesh3d") {
    const n = mesh.vertices.length / 2, x = new Float32Array(n), y = new Float32Array(n);
    for (let i = 0; i < n; i++) { x[i] = mesh.vertices[2 * i]; y[i] = mesh.vertices[2 * i + 1]; }
    const nt = mesh.triangles.length / 3, i3 = new Uint32Array(nt), j3 = new Uint32Array(nt), k3 = new Uint32Array(nt);
    for (let k = 0; k < nt; k++) { i3[k] = mesh.triangles[3 * k]; j3[k] = mesh.triangles[3 * k + 1]; k3[k] = mesh.triangles[3 * k + 2]; }
    const line3d = (l: Lines, color: string, width: number, z: number, opacity = 1) => ({ type: "scatter3d", mode: "lines", x: l.x, y: l.y, z: flat(l.x.length, z), line: { color, width }, opacity, hoverinfo: "skip" });
    if (on("surface")) out.push({
      type: "mesh3d", x, y, z: flat(n, 0), i: i3, j: j3, k: k3, intensity: mesh.values, intensitymode: "vertex",
      colorscale: look.scale, cmin: p.min, cmax: p.max, flatshading: true, colorbar,
      lighting: { ambient: 1, diffuse: 0, specular: 0, roughness: 1, fresnel: 0 }, hoverinfo: "skip",
    });
    if (on("mesh")) out.push(line3d(p.edges, t.muted, 1, 0.01, 0.35));
    if (on("contours")) out.push(line3d(p.isolines, t.ink, 1.5, 0.02));
    if (on("outline")) out.push(line3d(p.outline, t.ink, 3, 0.03));
    const cut = { type: "scatter3d", mode: "lines", x: [-1e3, 1e3], y: [marks.cutZ, marks.cutZ], z: [0.04, 0.04], line: { color: t.accent, width: 3, dash: "dash" }, hoverinfo: "skip" };
    out.push(cut, markTrace3d(marks, t.accent));
    return out;
  }
  const x = raster.r, y = raster.z, z = p.rows.slice(); // a fresh outer array: Plotly 4.3.1's contour redraw throws on the same one
  if (on("surface")) {
    out.push(look.route === "heatmap"
      ? { type: "heatmap", x, y, z, colorscale: look.scale, zmin: p.min, zmax: p.max, zsmooth: "fast", colorbar, hoverinfo: "skip" }
      : { type: "contour", x, y, z, colorscale: look.scale, zmin: p.min, zmax: p.max, colorbar, hoverinfo: "skip",
          contours: { coloring: "fill", start: p.min, end: p.max, size: (p.max - p.min) / 24, showlines: false } });
  }
  // The contours and the mesh are LineOverlay's, a canvas over the plot area. As a scattergl trace
  // the mesh's 165,000 edges were drawn again at each step of a drag or a wheel, about 540 ms a step
  // in software GL, and a WebGL canvas the size of the plot cost about 100 ms a step for the outline
  // alone; as a `contour` trace the contours were traced again over the 250,000 cells at each
  // relayout, about 180 ms. The overlay draws the isolines of the corner triangles, as the mesh3d
  // route does. The outline is an SVG line, 161 vertices.
  if (on("outline")) out.push({ type: "scatter", mode: "lines", x: p.outline.x, y: p.outline.y, line: { color: t.ink, width: 2 }, hoverinfo: "skip", connectgaps: false });
  out.push(markTrace2d(marks, t.accent));
  return out;
}

function markPoints(marks: Marks) {
  const points = [...marks.probes, ...(marks.crosshair ? [marks.crosshair] : [])];
  const symbols = [...marks.probes.map(() => "circle-open"), ...(marks.crosshair ? ["cross-thin-open"] : [])];
  return { x: points.map((p) => p.r), y: points.map((p) => p.z), symbols };
}

function markTrace2d(marks: Marks, color: string) {
  const { x, y, symbols } = markPoints(marks);
  return { type: "scatter", mode: "markers", x, y, marker: { symbol: symbols, size: 14, color, line: { color, width: 2 } }, hoverinfo: "skip" };
}

function markTrace3d(marks: Marks, color: string) {
  const { x, y, symbols } = markPoints(marks);
  return { type: "scatter3d", mode: "markers", x, y, z: x.map(() => 0.05), marker: { symbol: symbols.map((s) => (s === "circle-open" ? "circle-open" : "cross")), size: 6, color }, hoverinfo: "skip" };
}

function layout(look: MapLook, range: Range): any {
  const t = tokens();
  const axis = { color: t.ink, gridcolor: t.line, zerolinecolor: t.line, linecolor: t.ink };
  const base = { paper_bgcolor: t.paper, plot_bgcolor: t.paper, font: { color: t.ink, family: "inherit", size: 12 }, showlegend: false, uirevision: "keep" };
  if (look.route === "mesh3d") {
    const rs = range.r[1] - range.r[0], zs = range.z[1] - range.z[0];
    return {
      ...base, margin: { l: 0, r: 0, t: 0, b: 0 }, dragmode: "pan",
      scene: {
        xaxis: { ...axis, title: { text: "r (nm)" }, range: range.r }, yaxis: { ...axis, title: { text: "z (nm)" }, range: range.z },
        zaxis: { visible: false, range: [-1, 1] }, aspectmode: "manual", aspectratio: { x: (1.8 * rs) / zs, y: 1.8, z: 0.1 },
        camera: { eye: { x: 0, y: 0, z: 2 }, up: { x: 0, y: 1, z: 0 }, center: { x: 0, y: 0, z: 0 }, projection: { type: "orthographic" } },
        dragmode: "pan",
      },
    };
  }
  return {
    ...base, margin: { l: 64, r: 16, t: 12, b: 48 }, dragmode: "pan",
    // One nm is as long on both axes; the plot area shrinks to keep the ranges asked for.
    xaxis: { ...axis, title: { text: "r (nm)" }, range: range.r, constrain: "domain" },
    yaxis: { ...axis, title: { text: "z (nm)" }, range: range.z, scaleanchor: "x", scaleratio: 1, constrain: "domain" },
    // The cut's line is LineOverlay's: as a layout shape, each move of it was a relayout of about 130 ms.
  };
}

/** Draw the whole map. Resolves once Plotly has drawn. */
async function drawMap(element: HTMLElement, p: Prepared, look: MapLook, range: Range, marks: Marks): Promise<void> {
  await Plotly.react(element, traces(p, look, marks), layout(look, range), CONFIG);
}

/** Move the view to a range without redrawing the traces. */
async function moveMap(element: HTMLElement, route: Route, range: Range): Promise<void> {
  if (route === "mesh3d") await Plotly.relayout(element, { "scene.xaxis.range": range.r, "scene.yaxis.range": range.z });
  else await Plotly.relayout(element, { "xaxis.range": range.r, "yaxis.range": range.z });
}

/** Redraw the marks alone: the probes and the crosshair. */
async function markMap(element: HTMLElement, route: Route, marks: Marks): Promise<void> {
  const last = (element as any).data.length - 1, t = tokens();
  const mark: any = route === "mesh3d" ? markTrace3d(marks, t.accent) : markTrace2d(marks, t.accent);
  await Plotly.restyle(element, { x: [mark.x], y: [mark.y], ...(mark.z ? { z: [mark.z] } : {}), "marker.symbol": [mark.marker.symbol] }, [last]);
}

/** Move the cut's line alone, on the mesh3d route: the 2D routes draw it on LineOverlay. */
async function cutMap(element: HTMLElement, cutZ: number): Promise<void> {
  const last = (element as any).data.length - 1;
  await Plotly.restyle(element, { y: [[cutZ, cutZ]] }, [last - 1]);
}

/** The contours and mesh layers and the cut's line of the 2D routes, drawn by this plugin on a canvas
 *  laid over Plotly's plot area, above its traces: the isolines in ink, the triangle edges at a third
 *  of their weight, the cut dashed in the accent. A crisp bitmap of the lines of the range shown and
 *  the range around it is drawn once; a step of a drag or a wheel only scales and moves that bitmap
 *  to the axes' new ranges (Plotly's `plotly_relayouting`), and the crisp one is drawn again once the
 *  gesture rests. It computes geometry alone, no value (D5). */
class LineOverlay {
  readonly canvas = document.createElement("canvas");
  private cache: { bitmap: HTMLCanvasElement; r: [number, number]; z: [number, number] } | null = null;
  private lines: { mesh: Lines | null; contours: Lines | null } = { mesh: null, contours: null };
  private colours = { mesh: "#4f5563", contours: "#16181d", cut: "#5b3fd6" };
  private cutZ: number | null = null;
  private timer = 0;
  private hooked = false;
  private drawnAt = "";

  constructor(private readonly element: HTMLElement) {
    Object.assign(this.canvas.style, { position: "absolute", pointerEvents: "none", left: "0", top: "0", width: "0", height: "0" });
    this.canvas.setAttribute("aria-hidden", "true");
    this.canvas.className = "fields-lines";
  }

  /** After a full draw: the lines of each layer shown, or none; the canvas put back above Plotly's first SVG. */
  set(mesh: Lines | null, contours: Lines | null, cutZ: number | null): void {
    this.lines = { mesh, contours };
    this.cutZ = cutZ;
    const t = tokens();
    this.colours = { mesh: t.muted, contours: t.ink, cut: t.accent };
    const gd = this.element as any, container = this.element.querySelector(".svg-container");
    if (container && this.canvas.parentElement !== container) container.querySelector(".main-svg")?.after(this.canvas);
    if (!this.hooked && typeof gd.on === "function") {
      this.hooked = true;
      gd.on("plotly_relayouting", () => (window.clearTimeout(this.timer), this.paint()));
      gd.on("plotly_relayout", () => this.later());
      gd.on("plotly_afterplot", () => this.later());
    }
    this.render();
  }

  private axes() {
    const full = (this.element as any)._fullLayout;
    return full?.xaxis && full?.yaxis ? { x: full.xaxis, y: full.yaxis } : null;
  }

  /** The axes' ranges and lengths, which a crisp bitmap is drawn for. */
  private key(): string {
    const axes = this.axes();
    return axes ? JSON.stringify([axes.x.range, axes.y.range, axes.x._length, axes.y._length]) : "";
  }

  /** Once a gesture rests: the crisp bitmap again, where the ranges or the plot area moved. */
  private later(): void {
    window.clearTimeout(this.timer);
    this.timer = window.setTimeout(() => this.key() !== this.drawnAt && this.render(), 120);
  }

  /** Move the cut's line: one paint, no bitmap drawn again. */
  setCut(cutZ: number | null): void {
    this.cutZ = cutZ;
    this.paint();
  }

  /** Draw the crisp bitmap of three times the range shown each way, then show it. */
  render(): void {
    window.clearTimeout(this.timer);
    const axes = this.axes();
    if (!this.any()) this.cache = null;
    if (!this.any() || !axes) return this.paint();
    const dpr = window.devicePixelRatio || 1;
    const w = Math.round(axes.x._length * 3 * dpr), h = Math.round(axes.y._length * 3 * dpr);
    if (w <= 0 || h <= 0) return this.clear();
    const [r0, r1] = axes.x.range as [number, number], [z0, z1] = axes.y.range as [number, number];
    const r: [number, number] = [r0 - (r1 - r0), r1 + (r1 - r0)], z: [number, number] = [z0 - (z1 - z0), z1 + (z1 - z0)];
    const bitmap = this.cache?.bitmap ?? document.createElement("canvas");
    bitmap.width = w;
    bitmap.height = h;
    const ctx = bitmap.getContext("2d")!;
    ctx.clearRect(0, 0, w, h);
    const sx = w / (r[1] - r[0]), sz = h / (z[1] - z[0]);
    const stroke = (lines: Lines | null, colour: string, width: number, alpha: number) => {
      if (!lines) return;
      const { x, y } = lines;
      ctx.beginPath();
      for (let k = 0; k < x.length; k += 3) {
        const a = x[k], b = x[k + 1], c = y[k], d = y[k + 1];
        if ((a < r[0] && b < r[0]) || (a > r[1] && b > r[1]) || (c < z[0] && d < z[0]) || (c > z[1] && d > z[1])) continue;
        ctx.moveTo((a - r[0]) * sx, (z[1] - c) * sz);
        ctx.lineTo((b - r[0]) * sx, (z[1] - d) * sz);
      }
      Object.assign(ctx, { strokeStyle: colour, lineWidth: width * dpr, globalAlpha: alpha });
      ctx.stroke();
    };
    stroke(this.lines.mesh, this.colours.mesh, 0.5, 0.35);
    stroke(this.lines.contours, this.colours.contours, 0.8, 1);
    ctx.globalAlpha = 1;
    this.cache = { bitmap, r, z };
    this.drawnAt = this.key();
    this.paint();
  }

  /** Show the bitmap at the axes' ranges now, one drawImage scaled and moved, and the cut's line. */
  paint(): void {
    const axes = this.axes();
    if (!axes || (!this.cache && this.cutZ === null)) return this.clear();
    const dpr = window.devicePixelRatio || 1, cw = axes.x._length, ch = axes.y._length;
    Object.assign(this.canvas.style, { left: `${axes.x._offset}px`, top: `${axes.y._offset}px`, width: `${cw}px`, height: `${ch}px` });
    const w = Math.round(cw * dpr), h = Math.round(ch * dpr);
    if (this.canvas.width !== w || this.canvas.height !== h) Object.assign(this.canvas, { width: w, height: h });
    const ctx = this.canvas.getContext("2d")!;
    ctx.clearRect(0, 0, w, h);
    const [r0, r1] = axes.x.range as [number, number], [z0, z1] = axes.y.range as [number, number];
    const sx = w / (r1 - r0), sz = h / (z1 - z0);
    if (this.cache) {
      const { bitmap, r, z } = this.cache;
      ctx.drawImage(bitmap, (r[0] - r0) * sx, (z1 - z[1]) * sz, (r[1] - r[0]) * sx, (z[1] - z[0]) * sz);
    }
    if (this.cutZ !== null && this.cutZ >= Math.min(z0, z1) && this.cutZ <= Math.max(z0, z1)) {
      const y = (z1 - this.cutZ) * sz;
      Object.assign(ctx, { strokeStyle: this.colours.cut, lineWidth: 2 * dpr });
      ctx.setLineDash([6 * dpr, 4 * dpr]);
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(w, y);
      ctx.stroke();
      ctx.setLineDash([]);
    }
  }

  private any(): boolean {
    return Boolean(this.lines.mesh || this.lines.contours);
  }

  clear(): void {
    const ctx = this.canvas.getContext("2d");
    ctx?.clearRect(0, 0, this.canvas.width, this.canvas.height);
  }

  dispose(): void {
    window.clearTimeout(this.timer);
    this.canvas.remove();
  }
}

/** The range the reader sees now, after a drag or a wheel too. */
function shownRange(element: HTMLElement, route: Route): Range & { camera?: unknown } {
  const full = (element as any)._fullLayout;
  if (!full) return { r: [NaN, NaN], z: [NaN, NaN] };
  if (route === "mesh3d") {
    // A drag moves the scene's live camera and a wheel its aspect ratio; the layout holds them only after the gesture.
    const scene = full.scene._scene;
    const camera = scene?.getCamera?.() ?? full.scene.camera, aspect = scene?.glplot?.getAspectratio?.() ?? full.scene.aspectratio;
    return { r: [...full.scene.xaxis.range] as [number, number], z: [...full.scene.yaxis.range] as [number, number], camera: { ...camera, aspect } };
  }
  return { r: [...full.xaxis.range] as [number, number], z: [...full.yaxis.range] as [number, number] };
}

/** Plotly's three routes behind the seam. The cut's line, the contours and the mesh of the 2D routes
 *  are LineOverlay's; `mesh3d` draws them as traces. */
export class PlotlyRenderer implements MapRenderer {
  private readonly lines: LineOverlay;

  constructor(private readonly element: HTMLElement, private readonly route: PlotlyRoute) {
    this.lines = new LineOverlay(element);
  }

  async draw(p: Prepared, look: MapLook, range: Range, marks: Marks): Promise<void> {
    await drawMap(this.element, p, look, range, marks);
    const flat = this.route !== "mesh3d", on = (layer: Layer) => flat && look.layers.includes(layer);
    this.lines.set(on("mesh") ? p.edges : null, on("contours") ? p.isolines : null, flat ? marks.cutZ : null);
  }

  async move(range: Range): Promise<void> {
    await moveMap(this.element, this.route, range);
    this.lines.render();
  }

  async mark(marks: Marks): Promise<void> {
    await markMap(this.element, this.route, marks);
  }

  async cut(z: number): Promise<void> {
    if (this.route === "mesh3d") await cutMap(this.element, z);
    else this.lines.setCut(z);
  }

  range(): Range {
    return shownRange(this.element, this.route);
  }

  resize(): void {
    resizePlot(this.element);
  }

  dispose(): void {
    this.lines.dispose();
    purgePlot(this.element);
  }
}
