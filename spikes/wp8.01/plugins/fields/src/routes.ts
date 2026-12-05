// The map's three routes (D4). Each draws the same four layers, surface, contours, outline and mesh,
// from the server's arrays: `heatmap` the raster, `contour` the raster filled between levels, `mesh3d`
// the corner triangles seen from above, one triangle a cell. A route computes geometry alone (edges,
// isolines); every value a reader is shown is the server's (D5).

import Plotly from "plotly.js-dist-min";
import type { MeshData, Outline, RasterData } from "./shared/api";
import type { Scale } from "./shared/plots";

export type Route = "heatmap" | "contour" | "mesh3d";
export const ROUTES: Route[] = ["heatmap", "contour", "mesh3d"];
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
interface Lines { x: Float32Array; y: Float32Array }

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

/** Isolines over the corner triangles by linear interpolation along each edge: the mesh3d route's contours. */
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
  if (on("contours")) out.push({
    type: "contour", x, y, z, showscale: false, hoverinfo: "skip", contours: { coloring: "none", start: levelsOf(p.min, p.max)[0], end: p.max, size: (p.max - p.min) / LEVELS },
    line: { color: t.ink, width: 0.8 },
  });
  const line2d = (l: Lines, color: string, width: number, opacity = 1) => ({ type: "scattergl", mode: "lines", x: l.x, y: l.y, line: { color, width }, opacity, hoverinfo: "skip", connectgaps: false });
  if (on("mesh")) out.push(line2d(p.edges, t.muted, 0.5, 0.35));
  if (on("outline")) out.push(line2d(p.outline, t.ink, 2));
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

function layout(look: MapLook, range: Range, cutZ: number): any {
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
    shapes: [{ type: "line", xref: "x", x0: -1e3, x1: 1e3, y0: cutZ, y1: cutZ, line: { color: t.accent, width: 2, dash: "dash" } }],
  };
}

/** Draw the whole map. Resolves once Plotly has drawn. */
export async function drawMap(element: HTMLElement, p: Prepared, look: MapLook, range: Range, marks: Marks): Promise<void> {
  await Plotly.react(element, traces(p, look, marks), layout(look, range, marks.cutZ), CONFIG);
}

/** Move the view to a range without redrawing the traces. */
export async function moveMap(element: HTMLElement, route: Route, range: Range): Promise<void> {
  if (route === "mesh3d") await Plotly.relayout(element, { "scene.xaxis.range": range.r, "scene.yaxis.range": range.z });
  else await Plotly.relayout(element, { "xaxis.range": range.r, "yaxis.range": range.z });
}

/** Redraw the marks alone: the probes, the crosshair and the cut. */
export async function markMap(element: HTMLElement, route: Route, marks: Marks): Promise<void> {
  const last = (element as any).data.length - 1, t = tokens();
  const mark: any = route === "mesh3d" ? markTrace3d(marks, t.accent) : markTrace2d(marks, t.accent);
  await Plotly.restyle(element, { x: [mark.x], y: [mark.y], ...(mark.z ? { z: [mark.z] } : {}), "marker.symbol": [mark.marker.symbol] }, [last]);
  if (route === "mesh3d") await Plotly.restyle(element, { y: [[marks.cutZ, marks.cutZ]] }, [last - 1]);
  else await Plotly.relayout(element, { "shapes[0].y0": marks.cutZ, "shapes[0].y1": marks.cutZ });
}

/** The range the reader sees now, after a drag or a wheel too. */
export function shownRange(element: HTMLElement, route: Route): Range & { camera?: unknown } {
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
