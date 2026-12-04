// The page's state: what a browser tab keeps over a reload (sessionStorage), and the counts the
// measures read through window.__spike.
import { reactive, ref, watch } from "vue";
import type { Scale } from "./shared/plots";

export type Kind = "map" | "cut" | "table";
export interface MapSettings { scale: Scale; contours: boolean }

const KEY = "nanopnp-kit-spike";
const DEFAULT_MAP: MapSettings = { scale: "Viridis", contours: true };

function load(): object {
  try {
    return JSON.parse(sessionStorage.getItem(KEY) ?? "{}");
  } catch {
    return {}; // no storage in this browser: the state lives as long as the page
  }
}

export const saved = reactive({
  theme: (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light") as "light" | "dark",
  selected: null as string | null,
  expanded: [] as string[],
  layout: null as object | null,
  cut: {} as Record<string, number>,
  maps: {} as Record<string, MapSettings>,
  ...load(),
});

watch(saved, () => {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(saved));
  } catch {
    /* as in load() */
  }
}, { deep: true });

export const activeView = ref<string | null>(null);
export const labels: Record<string, string> = {};
export const mounts: Record<string, number> = {};
export const revs: Record<string, number> = {};
export const bump = (counts: Record<string, number>, id: string) => (counts[id] = (counts[id] ?? 0) + 1);

export const zOf = (run: string) => saved.cut[run] ?? 0;
export const mapOf = (view: string) => saved.maps[view] ?? DEFAULT_MAP;
export const parseView = (id: string) => {
  const [kind, run, quantity] = id.split(":");
  return { kind: kind as Kind, run, quantity };
};

export function applyTheme() {
  document.documentElement.dataset.theme = saved.theme;
}
