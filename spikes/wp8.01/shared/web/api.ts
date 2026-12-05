// The one data layer both candidates use, unchanged. The measured build talks to shared/server.py
// over HTTP and server-sent events; the demo build (VITE_DEMO or DEMO defined at build time) computes
// the same fixture in the page and reads its plugin list from ./plugins.json.

import * as fixture from "./fixture";

export interface Quantity { id: string; label: string; unit: string }
export interface Run { id: string; label: string; status: "running" | "solved"; quantities: Quantity[] }
export interface Project { id: string; label: string; runs: Run[] }
export interface Tree { projects: Project[] }
export interface MapData { r: number[]; z: number[]; values: number[][]; unit: string; min: number; max: number }
export interface CutData { r: number[]; values: number[]; z: number; unit: string }
/** The field turned about the axis: n cubed values over -10..10 nm, x fastest, then y, then z. */
export interface Field3D { n: number; values: Float32Array; min: number; max: number; unit: string; frames: number; extentNm: number }
/** What the server knows of an installed plugin; every other key is the plugin's own manifest. */
export interface PluginInfo { name: string; version: string; base: string; [key: string]: unknown }

declare const __DEMO__: boolean | undefined;
export const DEMO: boolean =
  (typeof __DEMO__ !== "undefined" && Boolean(__DEMO__)) || Boolean((import.meta as any).env?.VITE_DEMO);

let demoFinished = false;
const demoFinish = new Set<(run: string) => void>();
const demoCommand = new Set<(id: string, args: Record<string, unknown>) => void>();
let source: EventSource | null = null;
const events = () => (source ??= new EventSource("/api/events"));

async function get<T>(path: string, params: Record<string, string | number> = {}): Promise<T> {
  const query = new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)]));
  const response = await fetch(`${path}?${query}`);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json() as Promise<T>;
}

const line = (n: number, lo: number, hi: number) => Array.from({ length: n }, (_, i) => lo + ((hi - lo) * i) / (n - 1));

export const api = {
  async tree(): Promise<Tree> {
    return DEMO ? (fixture.tree(demoFinished) as Tree) : get<Tree>("/api/tree");
  },
  async map(run: string, quantity: string): Promise<MapData> {
    if (!DEMO) return get<MapData>("/api/map", { run, quantity });
    const r = line(250, 0, fixture.R_MAX_NM), z = line(400, -fixture.Z_MAX_NM, fixture.Z_MAX_NM);
    const values = z.map((zj) => r.map((ri) => fixture.field(run, quantity, ri, zj)));
    const flat = values.flat();
    return { r, z, values, unit: fixture.unitOf(quantity), min: Math.min(...flat), max: Math.max(...flat) };
  },
  async cut(run: string, quantity: string, z: number): Promise<CutData> {
    if (!DEMO) return get<CutData>("/api/cut", { run, quantity, z });
    const r = line(400, 0, fixture.R_MAX_NM);
    return { r, values: r.map((ri) => fixture.field(run, quantity, ri, z)), z, unit: fixture.unitOf(quantity) };
  },
  /** A 3D grid as binary. `frame` runs 0 to frames-1 and scales the bias, for playback. */
  async field3d(run: string, quantity: string, frame = fixture.FRAMES - 1, n = 64): Promise<Field3D> {
    const extentNm = fixture.R_MAX_NM;
    if (!DEMO) {
      const response = await fetch(`/api/field3d?${new URLSearchParams({ run, quantity, n: String(n), frame: String(frame) })}`);
      if (!response.ok) throw new Error(`/api/field3d: ${response.status}`);
      const head = (name: string) => response.headers.get(name)!;
      return {
        n, values: new Float32Array(await response.arrayBuffer()), min: Number(head("X-Min")), max: Number(head("X-Max")),
        unit: head("X-Unit"), frames: Number(head("X-Frames")), extentNm,
      };
    }
    const axis = line(n, -extentNm, extentNm), values = new Float32Array(n * n * n), scale = (frame + 1) / fixture.FRAMES;
    let min = Infinity, max = -Infinity, at = 0;
    for (const z of axis) for (const y of axis) for (const x of axis) {
      const v = fixture.field(run, quantity, Math.hypot(x, y), z, scale);
      values[at++] = v; if (v < min) min = v; if (v > max) max = v;
    }
    return { n, values, min, max, unit: fixture.unitOf(quantity), frames: fixture.FRAMES, extentNm };
  },
  /** The installed plugins. The demo reads the list a build step wrote beside the page. */
  async plugins(): Promise<PluginInfo[]> {
    const response = await fetch(DEMO ? "./plugins.json" : "/api/plugins");
    if (!response.ok) throw new Error(`plugins: ${response.status}`);
    return response.json() as Promise<PluginInfo[]>;
  },
  /** Calls back when the server says a run has finished. Returns the function that stops listening. */
  onRunFinished(callback: (run: string) => void): () => void {
    if (DEMO) { demoFinish.add(callback); return () => demoFinish.delete(callback); }
    const listener = (event: Event) => callback(JSON.parse((event as MessageEvent).data).run);
    events().addEventListener("run-finished", listener);
    return () => events().removeEventListener("run-finished", listener);
  },
  /** Calls back when the server asks the page to run a named command (a script or an assistant). */
  onCommand(callback: (id: string, args: Record<string, unknown>) => void): () => void {
    if (DEMO) { demoCommand.add(callback); return () => demoCommand.delete(callback); }
    const listener = (event: Event) => { const { id, args } = JSON.parse((event as MessageEvent).data); callback(id, args); };
    events().addEventListener("command", listener);
    return () => events().removeEventListener("command", listener);
  },
  /** Demo build only: stands in for the solver finishing. */
  simulateFinish(): void {
    demoFinished = true;
    demoFinish.forEach((callback) => callback(fixture.RUNNING));
  },
};
