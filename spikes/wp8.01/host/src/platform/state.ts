// The per-tab state. What a reload restores lives in sessionStorage, which a browser keeps per tab;
// the live values (run status, the last event) are rebuilt from the server. The frame renders the
// snapshot; plugins listen by topic through WorkbenchApi.state.on.

import type { Tree } from "../shared/api";
import type { Outcome } from "./loader";

export type Theme = "light" | "dark";
export type Density = "comfortable" | "compact";
export type Topic = "cut" | "theme" | "density" | "selection" | "runs" | "active" | "views" | "status" | "properties";

export interface Snapshot {
  theme: Theme;
  density: Density;
  selection: string | null;
  cuts: Record<string, number>;
  runs: Record<string, "running" | "solved">;
  active: string | null;
  expanded: string[];
  status: string;
  tree: Tree | null;
  plugins: Outcome[];
  tick: number;
}

const KEY = "nanopnp-trial/state/v1";

// A page opened from a file or with storage blocked has no sessionStorage: reading it can throw.
function storage(): Storage | null {
  try {
    return window.sessionStorage;
  } catch {
    return null;
  }
}

function read(): Record<string, any> {
  try {
    return JSON.parse(storage()?.getItem(KEY) ?? "{}") ?? {};
  } catch {
    return {};
  }
}

const saved = read();
const prefersDark = typeof matchMedia === "function" && matchMedia("(prefers-color-scheme: dark)").matches;

let snap: Snapshot = {
  theme: saved.theme === "dark" || saved.theme === "light" ? saved.theme : prefersDark ? "dark" : "light",
  density: saved.density === "compact" ? "compact" : "comfortable",
  selection: typeof saved.selection === "string" ? saved.selection : null,
  cuts: saved.cuts && typeof saved.cuts === "object" ? saved.cuts : {},
  runs: {},
  active: typeof saved.active === "string" ? saved.active : null,
  expanded: Array.isArray(saved.expanded) ? saved.expanded : ["clya", "trial"],
  status: "",
  tree: null,
  plugins: [],
  tick: 0,
};

/** The dock's layout as the last page of this tab left it, view ids in place of widgets. */
export const savedLayout: unknown = saved.layout ?? null;
let layout: unknown = savedLayout;

const topics = new Map<Topic, Set<() => void>>();
const everyone = new Set<() => void>();

function persist(): void {
  const { theme, density, selection, cuts, active, expanded } = snap;
  try {
    storage()?.setItem(KEY, JSON.stringify({ theme, density, selection, cuts, active, expanded, layout }));
  } catch {
    /* storage full or blocked: the tab keeps working, a reload starts fresh */
  }
}

// A listener belongs to the host or to a plugin; one that throws must not stop the others.
function call(listener: () => void): void {
  try {
    listener();
  } catch (error) {
    console.error("state listener failed", error);
  }
}

export const store = {
  get: (): Snapshot => snap,
  set(patch: Partial<Snapshot>, ...changed: Topic[]): void {
    snap = { ...snap, ...patch, tick: snap.tick + 1 };
    persist();
    for (const topic of changed) topics.get(topic)?.forEach(call);
    everyone.forEach(call);
  },
  on(topic: Topic, listener: () => void): () => void {
    if (!topics.has(topic)) topics.set(topic, new Set());
    topics.get(topic)!.add(listener);
    return () => void topics.get(topic)!.delete(listener);
  },
  /** For React's useSyncExternalStore. */
  subscribe(listener: () => void): () => void {
    everyone.add(listener);
    return () => void everyone.delete(listener);
  },
  saveLayout(config: unknown): void {
    layout = config;
    persist();
  },
};
