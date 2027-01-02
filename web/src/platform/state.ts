// A browser tab's state: what a reload of this tab restores, kept in sessionStorage, which a browser
// keeps per tab: the selection, each plugin's values under its name by the project's folder, its values for every
// project, the frame's among them, and the workspace where no project is open. The server holds no tab's state. The
// theme is the user's, from the settings.

export type Theme = "light" | "dark";
/** The accent of the shipped themes. */
export type Accent = "violet" | "amber";
/** A user's own theme: its base, light or dark, and the rule that sets its colours on the root. */
export interface UserTheme {
  base: Theme;
  css: string;
}
export type Topic = "theme" | "selection" | "state";

/** Values by the plugin that keeps them, and by its own key. */
type Values = Record<string, Record<string, unknown>>;

interface Saved {
  selection: string | null;
  /** What each plugin keeps of a project, by the project's folder, `` for none open. */
  projects: Record<string, Values>;
  /** What each plugin keeps for every project. */
  shared: Values;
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
  const held = <T extends object>(value: unknown): T => (value && typeof value === "object" ? value : {}) as T;
  return {
    selection: typeof raw.selection === "string" ? raw.selection : null,
    projects: held(raw.projects),
    shared: held(raw.shared),
    workspace: raw.workspace ?? null,
  };
}

const saved = load();
let folder = "";
const prefersDark = (): boolean =>
  typeof matchMedia === "function" && matchMedia("(prefers-color-scheme: dark)").matches;
let theme: Theme = prefersDark() ? "dark" : "light";
let userCss = "";
let userAccent: Accent = "violet";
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

const valueAt = (values: Values | undefined, plugin: string, key: string): unknown => {
  const value = values?.[plugin]?.[key];
  return value === undefined ? undefined : structuredClone(value);
};
const withValue = (values: Values | undefined, plugin: string, key: string, value: unknown): Values => ({
  ...values,
  [plugin]: { ...values?.[plugin], [key]: structuredClone(value) },
});

export const state = {
  /** The theme the page shows: the user's, or the system's where the user follows it. */
  theme: (): Theme => theme,
  /**
   * Show the theme chosen: light or dark; a user's own, `user` its base and colours; or, for `system` and a theme
   * that does not load, the system's light or dark. `accent` is the shipped themes' accent, drawn under a user's
   * own too where that sets none. Emits `theme` when the colours drawn change.
   */
  setTheme(chosen: string, user: UserTheme | null = null, accent: Accent = "violet"): void {
    const root = document.documentElement;
    const base: Theme | null = user !== null ? user.base : chosen === "light" || chosen === "dark" ? chosen : null;
    if (base !== null) root.dataset.theme = base;
    else delete root.dataset.theme;
    if (accent === "violet") delete root.dataset.accent;
    else root.dataset.accent = accent;
    const css = user?.css ?? "";
    let style = document.getElementById("np-user-theme");
    if (user !== null) {
      root.dataset.userTheme = chosen;
      if (style === null) {
        style = document.createElement("style");
        style.id = "np-user-theme";
        document.head.append(style);
      }
      style.textContent = css;
    } else {
      delete root.dataset.userTheme;
      style?.remove();
    }
    const now: Theme = base ?? (prefersDark() ? "dark" : "light");
    if (now === theme && css === userCss && accent === userAccent) return;
    theme = now;
    userCss = css;
    userAccent = accent;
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
  /** The folder of the project the page laid out, null for none, whose values `get` and `set` then hold. */
  openIn(root: string | null): void {
    folder = root ?? "";
  },
  /** A plugin's own value in the project open; a copy, so a plugin changes it only by `set`. */
  get: (plugin: string, key: string): unknown => valueAt(saved.projects[folder], plugin, key),
  set(plugin: string, key: string, value: unknown): void {
    saved.projects[folder] = withValue(saved.projects[folder], plugin, key, value);
    persist();
    emit("state");
  },
  /** Drop what every plugin keeps of the project open. */
  forget(): void {
    delete saved.projects[folder];
    persist();
    emit("state");
  },
  /** A plugin's own values for every project, as a preference. */
  shared: {
    get: (plugin: string, key: string): unknown => valueAt(saved.shared, plugin, key),
    set(plugin: string, key: string, value: unknown): void {
      saved.shared = withValue(saved.shared, plugin, key, value);
      persist();
      emit("state");
    },
  },
  on(topic: Topic, listener: () => void): () => void {
    const each = listeners.get(topic) ?? new Set<() => void>();
    listeners.set(topic, each);
    each.add(listener);
    return () => void listeners.get(topic)?.delete(listener);
  },
};

// A theme that follows the system's follows it when it changes, the views' colours with the frame's; a theme
// chosen, shipped or the user's, stays.
if (typeof matchMedia === "function") {
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (document.documentElement.dataset.theme !== undefined) return;
    const now: Theme = prefersDark() ? "dark" : "light";
    if (now === theme) return;
    theme = now;
    emit("theme");
  });
}
