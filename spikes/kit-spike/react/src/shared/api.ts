// The one data layer every candidate uses, unchanged. The measured build talks to shared/server.py
// over HTTP and server-sent events; the demo build (VITE_DEMO=1) computes the same fixture in the page.

import * as fixture from "./fixture";

export interface Quantity { id: string; label: string; unit: string }
export interface Run { id: string; label: string; status: "running" | "solved"; quantities: Quantity[] }
export interface Project { id: string; label: string; runs: Run[] }
export interface Tree { projects: Project[] }
export interface MapData { r: number[]; z: number[]; values: number[][]; unit: string; min: number; max: number }
export interface CutData { r: number[]; values: number[]; z: number; unit: string }

export const DEMO: boolean = Boolean((import.meta as any).env?.VITE_DEMO);

let demoFinished = false;
const demoListeners = new Set<(run: string) => void>();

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
  async probe(run: string, quantity: string, r: number, z: number): Promise<{ value: number; unit: string }> {
    if (!DEMO) return get("/api/probe", { run, quantity, r, z });
    return { value: fixture.field(run, quantity, r, z), unit: fixture.unitOf(quantity) };
  },
  /** Calls back when the server says a run has finished. Returns the function that stops listening. */
  onRunFinished(callback: (run: string) => void): () => void {
    if (DEMO) {
      demoListeners.add(callback);
      return () => demoListeners.delete(callback);
    }
    const source = new EventSource("/api/events");
    source.addEventListener("run-finished", (event) => callback(JSON.parse((event as MessageEvent).data).run));
    return () => source.close();
  },
  /** Demo build only: stands in for the solver finishing, which the server pushes in the measured build. */
  simulateFinish(): void {
    demoFinished = true;
    demoListeners.forEach((callback) => callback(fixture.RUNNING));
  },
};
