// The one data layer of the host and the plugins. The measured build talks to server/server.py over
// HTTP and server-sent events. The static build (STATIC defined at build time) reads the files the
// server's --freeze wrote under ./frozen/, named by frozenName, and its plugin list from ./plugins.json.
//
// Every physical value a view shows comes from here as the server computed it: JSON numbers are the
// float64 the solved fields give; the binary routes' float32 arrays are for drawing (D5).

export interface Quantity { id: string; label: string; unit: string }
export interface Run { id: string; label: string; status: "running" | "solved"; quantities: Quantity[] }
export interface Project { id: string; label: string; runs: Run[] }
/** `window` is the region the views open on, in nm. */
export interface Tree { projects: Project[]; window: { r: [number, number]; z: [number, number] } }
export interface MapData { r: number[]; z: number[]; values: number[][]; unit: string; min: number; max: number }
/** A value is NaN where the point lies outside the quantity's domain. */
export interface CutData { r: number[]; values: number[]; z: number; unit: string }
/** The quantity's corner triangles: `vertices` (r, z) pairs in nm, `triangles` vertex triples. */
export interface MeshData { vertices: Float32Array; triangles: Uint32Array; values: Float32Array; min: number; max: number; unit: string }
/** The quantity on a grid of cell centres over the window, `values[iz * r.length + ir]`, NaN outside. */
export interface RasterData { r: Float32Array; z: Float32Array; values: Float32Array; min: number; max: number; unit: string }
/** The fluid's boundary off the axis: segments `[r0, z0, r1, z1]` in nm. */
export interface Outline { segments: [number, number, number, number][] }
/** One value at one point, as the basis of its cell reads it; null outside the quantity's domain. */
export interface Probe { run: string; quantity: string; r: number; z: number; value: number | null; unit: string }
/** The protein's conditioned contour: points `[r, z]` in nm. */
export interface Contour { points: [number, number][] }
/** The field turned about the axis: n cubed values over -10..10 nm, x fastest, then y, then z. */
export interface Field3D { n: number; values: Float32Array; min: number; max: number; iso: number; unit: string; frames: number; extentNm: number }
/** What the server knows of an installed plugin; every other key is the plugin's own manifest. */
export interface PluginInfo { name: string; version: string; base: string; [key: string]: unknown }

declare const __STATIC__: boolean | undefined;
export const STATIC: boolean = typeof __STATIC__ !== "undefined" && Boolean(__STATIC__);
export const FRAMES = 8;

type Params = Record<string, string | number>;

let staticFinished = false;
const staticFinish = new Set<(run: string) => void>();
let source: EventSource | null = null;
const events = () => (source ??= new EventSource("/api/events"));

/** What an answer is, which names its frozen file's ending. */
type Kind = "json" | "binary" | "text";
const ENDINGS: Record<Kind, string> = { json: ".json", binary: ".b64.txt", text: ".txt" };

/**
 * The file the server's --freeze wrote for a GET: the route, then the sorted query with every
 * character outside [A-Za-z0-9._-] made `_`, ending by the answer's kind. The artifact host refuses
 * `%` in a path and serves only listed extensions (REV-8.01-1); a binary answer is base64 text.
 */
export function frozenName(path: string, params: Params, kind: Kind): string {
  const query = Object.entries(params)
    .map(([k, v]) => [k, String(v)])
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .map(([k, v]) => `${k}=${v}`)
    .join("&")
    .replace(/[^A-Za-z0-9._-]/g, "_");
  return `${path.replace(/^\/+|\/+$/g, "")}/${query || "_"}${ENDINGS[kind]}`;
}

async function fetched(path: string, params: Params, kind: Kind): Promise<Response> {
  const url = STATIC
    ? `./frozen/${frozenName(path, params, kind)}`
    : `${path}?${new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)]))}`;
  const response = await fetch(url);
  if (!response.ok) throw new Error(STATIC ? `${path}: not in this static build` : `${path}: ${response.status}`);
  return response;
}

const get = async <T>(path: string, params: Params = {}): Promise<T> => (await fetched(path, params, "json")).json() as Promise<T>;

/** A binary answer's bytes; the static build's file holds them as base64 text. */
async function bytes(path: string, params: Params): Promise<ArrayBuffer> {
  const response = await fetched(path, params, "binary");
  if (!STATIC) return response.arrayBuffer();
  const text = atob((await response.text()).trim());
  const out = new Uint8Array(text.length);
  for (let i = 0; i < text.length; i++) out[i] = text.charCodeAt(i);
  return out.buffer;
}

/** Read a binary answer: a uint32 head length, a JSON head naming the arrays, then the arrays. */
async function unpack(path: string, params: Params): Promise<{ meta: Record<string, any>; arrays: Record<string, Float32Array | Uint32Array> }> {
  const buffer = await bytes(path, params);
  const length = new DataView(buffer).getUint32(0, true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, length)));
  const arrays: Record<string, Float32Array | Uint32Array> = {};
  let offset = 4 + length;
  for (const [name, dtype, size] of meta.arrays as [string, string, number][]) {
    arrays[name] = dtype === "u4" ? new Uint32Array(buffer, offset, size) : new Float32Array(buffer, offset, size);
    offset += 4 * size;
  }
  return { meta, arrays };
}

const nan = (values: (number | null)[]) => values.map((v) => v ?? NaN);

export const api = {
  async tree(): Promise<Tree> {
    const tree = await get<Tree>("/api/tree");
    if (!STATIC || !staticFinished) return tree;
    return { ...tree, projects: tree.projects.map((p) => ({ ...p, runs: p.runs.map((r) => ({ ...r, status: "solved" as const })) })) };
  },
  async mesh(run: string, quantity: string): Promise<MeshData> {
    const { meta, arrays } = await unpack("/api/mesh", { run, quantity });
    return { vertices: arrays.vertices as Float32Array, triangles: arrays.triangles as Uint32Array, values: arrays.values as Float32Array, min: meta.min, max: meta.max, unit: meta.unit };
  },
  async raster(run: string, quantity: string, cells = 250_000): Promise<RasterData> {
    const { meta, arrays } = await unpack("/api/raster", { run, quantity, cells });
    return { r: arrays.r as Float32Array, z: arrays.z as Float32Array, values: arrays.values as Float32Array, min: meta.min, max: meta.max, unit: meta.unit };
  },
  /** The raster as nested rows, for a heatmap trace; NaN outside the domain. */
  async map(run: string, quantity: string): Promise<MapData> {
    const { r, z, values, min, max, unit } = await api.raster(run, quantity);
    const rows = Array.from(z, (_, iz) => Array.from(values.subarray(iz * r.length, (iz + 1) * r.length)));
    return { r: Array.from(r), z: Array.from(z), values: rows, unit, min, max };
  },
  async cut(run: string, quantity: string, z: number): Promise<CutData> {
    const data = await get<{ r: number[]; values: (number | null)[]; z: number; unit: string }>("/api/cut", { run, quantity, z });
    return { ...data, values: nan(data.values) };
  },
  probe: (run: string, quantity: string, r: number, z: number): Promise<Probe> => get<Probe>("/api/probe", { run, quantity, r, z }),
  outline: (run: string): Promise<Outline> => get<Outline>("/api/outline", { run }),
  contour: (run: string): Promise<Contour> => get<Contour>("/api/contour", { run }),
  /** The prepared structure, as PDB text. */
  async structure(run: string): Promise<string> {
    return (await fetched("/api/structure", { run }, "text")).text();
  },
  /** A 3D grid as binary. `frame` runs 0 to frames-1 and scales the field, for playback. */
  async field3d(run: string, quantity: string, frame = FRAMES - 1, n = 64): Promise<Field3D> {
    const { meta, arrays } = await unpack("/api/field3d", { run, quantity, n, frame });
    return { n, values: arrays.values as Float32Array, min: meta.min, max: meta.max, iso: meta.iso, unit: meta.unit, frames: meta.frames, extentNm: 10 };
  },
  /** The installed plugins. The static build reads the list a build step wrote beside the page. */
  async plugins(): Promise<PluginInfo[]> {
    const response = await fetch(STATIC ? "./plugins.json" : "/api/plugins");
    if (!response.ok) throw new Error(`plugins: ${response.status}`);
    return response.json() as Promise<PluginInfo[]>;
  },
  /** Calls back when the server says a run has finished. Returns the function that stops listening. */
  onRunFinished(callback: (run: string) => void): () => void {
    if (STATIC) { staticFinish.add(callback); return () => staticFinish.delete(callback); }
    const listener = (event: Event) => callback(JSON.parse((event as MessageEvent).data).run);
    events().addEventListener("run-finished", listener);
    return () => events().removeEventListener("run-finished", listener);
  },
  /** Calls back when the server asks the page to run a named command (a script or an assistant). */
  onCommand(callback: (id: string, args: Record<string, unknown>) => void): () => void {
    if (STATIC) return () => undefined;
    const listener = (event: Event) => { const { id, args } = JSON.parse((event as MessageEvent).data); callback(id, args); };
    events().addEventListener("command", listener);
    return () => events().removeEventListener("command", listener);
  },
  /** Static build only: stands in for the solver finishing the running run. */
  async simulateFinish(): Promise<void> {
    staticFinished = true;
    const running = (await get<Tree>("/api/tree")).projects.flatMap((p) => p.runs).filter((r) => r.status === "running");
    running.forEach((run) => staticFinish.forEach((callback) => callback(run.id)));
  },
};
