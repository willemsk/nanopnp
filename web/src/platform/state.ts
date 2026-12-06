// A browser tab's state: what a reload of this tab restores, kept in sessionStorage, which a browser
// keeps per tab. The server holds no tab's state. Plugins keep their own values here under their name.

export type Theme = "light" | "dark";
export type Topic = "theme" | "selection" | "state";

interface Saved {
  theme: Theme;
  selection: string | null;
  plugins: Record<string, Record<string, unknown>>;
  layout: unknown;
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
  const prefersDark = typeof matchMedia === "function" && matchMedia("(prefers-color-scheme: dark)").matches;
  const plugins = raw.plugins && typeof raw.plugins === "object" ? (raw.plugins as Saved["plugins"]) : {};
  return {
    theme: raw.theme === "dark" || raw.theme === "light" ? raw.theme : prefersDark ? "dark" : "light",
    selection: typeof raw.selection === "string" ? raw.selection : null,
    plugins,
    layout: raw.layout ?? null,
  };
}

const saved = load();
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
  theme: (): Theme => saved.theme,
  setTheme(theme: Theme): void {
    if (saved.theme === theme) return;
    saved.theme = theme;
    document.documentElement.dataset.theme = theme;
    persist();
    emit("theme", "state");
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
