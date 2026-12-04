// The page's one state: what a browser tab keeps in sessionStorage, the tree from the server, and the
// honest counters window.__spike reports.

import { useSyncExternalStore } from "react";
import type { SerializedDockview } from "dockview-react";
import type { Tree } from "./shared/api";
import type { Scale } from "./shared/plots";

export type Theme = "light" | "dark";
export interface MapSettings { scale: Scale; contours: boolean }

const KEY = "nanopnp-spike";
const KEPT = ["theme", "selection", "expanded", "cut", "maps", "layout"] as const;

function load(): Record<string, any> {
  try { return JSON.parse(sessionStorage.getItem(KEY) ?? "{}"); } catch { return {}; }
}
const saved = load();

export const store = {
  theme: (saved.theme ?? (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) as Theme,
  selection: (saved.selection ?? null) as string | null,
  expanded: (saved.expanded ?? ["p1", "p2"]) as string[],
  cut: (saved.cut ?? {}) as Record<string, number>,
  maps: (saved.maps ?? {}) as Record<string, MapSettings>,
  layout: (saved.layout ?? null) as SerializedDockview | null,
  tree: null as Tree | null,
  activeView: null as string | null,
};

/** Per view id: times its content was created, and its completed draws. */
export const mounts: Record<string, number> = {};
export const revs: Record<string, number> = {};
export const count = (table: Record<string, number>, id: string) => (table[id] = (table[id] ?? 0) + 1);

let version = 0;
const listeners = new Set<() => void>();

export function update(patch: Partial<typeof store>): void {
  Object.assign(store, patch);
  version++;
  document.documentElement.dataset.theme = store.theme;
  try { sessionStorage.setItem(KEY, JSON.stringify(Object.fromEntries(KEPT.map((k) => [k, store[k]])))); } catch { /* no storage: the state lives only in the page */ }
  listeners.forEach((listener) => listener());
}

const subscribe = (listener: () => void) => (listeners.add(listener), () => void listeners.delete(listener));

export function useStore(): typeof store {
  useSyncExternalStore(subscribe, () => version);
  return store;
}

export const mapSettings = (id: string): MapSettings => store.maps[id] ?? { scale: "Viridis", contours: true };

export function quantityLabel(quantity: string): string {
  const run = store.tree?.projects[0]?.runs[0];
  return run?.quantities.find((q) => q.id === quantity)?.label ?? quantity;
}

export function runLabel(run: string): string {
  const project = store.tree?.projects.find((p) => run.startsWith(`${p.id}-`));
  return `${project?.label ?? ""} · ${project?.runs.find((r) => r.id === run)?.label ?? run}`;
}
