// A browser tab's state: what a reload of this tab restores, kept in sessionStorage, which a browser
// keeps per tab: the selection, each plugin's values under its name, and the workspace where no project
// is open. The server holds no tab's state. The theme is the user's, from the settings.

export type Theme = "light" | "dark";
export type Topic = "theme" | "selection" | "state";

interface Saved {
  selection: string | null;
  plugins: Record<string, Record<string, unknown>>;
  workspace: unknown;
}

const KEY = "nanopnp/workbench/v0";

// A page opened with storage blocked has no sessionStorage: reading it can throw.
function storage(): Storage | null {
  try {
    return window.sessionStorage;
  } catch {
    return null;
  }
}

function load(): Saved {
  let raw: Record<string, unknown> = {};
  try {
    const parsed: unknown = JSON.parse(storage()?.getItem(KEY) ?? "{}");
    if (parsed && typeof parsed === "object") raw = parsed as Record<string, unknown>;
  } catch {
    /* a value this version cannot read starts the tab afresh */
  }
  const plugins = raw.plugins && typeof raw.plugins === "object" ? (raw.plugins as Saved["plugins"]) : {};
  return {
    selection: typeof raw.selection === "string" ? raw.selection : null,
    plugins,
    workspace: raw.workspace ?? null,
  };
}

const saved = load();
const prefersDark = (): boolean =>
  typeof matchMedia === "function" && matchMedia("(prefers-color-scheme: dark)").matches;
let theme: Theme = prefersDark() ? "dark" : "light";
let chosenTheme = "system";
const listeners = new Map<Topic, Set<() => void>>();

function persist(): void {
  try {
    storage()?.setItem(KEY, JSON.stringify(saved));
  } catch {
    /* storage full or blocked: the tab keeps working, and a reload starts afresh */
  }
}

// A listener is the host's or a plugin's; one that throws must not stop the others.
function emit(...topics: Topic[]): void {
  for (const topic of topics) {
    for (const listener of [...(listeners.get(topic) ?? [])]) {
      try {
        listener();
      } catch (error) {
        console.error(`a listener of ${topic} failed`, error);
      }
    }
  }
}

export const state = {
  /** The theme the page shows: the user's, or the system's where the user follows it. */
  theme: (): Theme => theme,
  /** Show the user's theme, `system` following the system's light or dark. */
  setTheme(chosen: string): void {
    chosenTheme = chosen;
    const root = document.documentElement;
    if (chosen === "light" || chosen === "dark") root.dataset.theme = chosen;
    else delete root.dataset.theme;
    const now: Theme = chosen === "light" || chosen === "dark" ? chosen : prefersDark() ? "dark" : "light";
    if (now === theme) return;
    theme = now;
    emit("theme");
  },
  /** The workspace this tab keeps where no project is open. */
  workspace: (): unknown => (saved.workspace === null ? null : structuredClone(saved.workspace)),
  setWorkspace(value: unknown): void {
    saved.workspace = structuredClone(value);
    persist();
  },
  selection: (): string | null => saved.selection,
  select(id: string | null): void {
    if (saved.selection === id) return;
    saved.selection = id;
    persist();
    emit("selection", "state");
  },
  /** A plugin's own value; a copy, so a plugin changes it only by `set`. */
  get(plugin: string, key: string): unknown {
    const value = saved.plugins[plugin]?.[key];
    return value === undefined ? undefined : structuredClone(value);
  },
  set(plugin: string, key: string, value: unknown): void {
    saved.plugins[plugin] = { ...saved.plugins[plugin], [key]: structuredClone(value) };
    persist();
    emit("state");
  },
  on(topic: Topic, listener: () => void): () => void {
    const each = listeners.get(topic) ?? new Set<() => void>();
    listeners.set(topic, each);
    each.add(listener);
    return () => void listeners.get(topic)?.delete(listener);
  },
};

// A theme that follows the system's follows it when it changes, the views' colours with the frame's.
if (typeof matchMedia === "function") {
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => state.setTheme(chosenTheme));
}
