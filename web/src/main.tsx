// The workbench's host, started by index.html: draw the frame, attach the dock, read the frame's state
// from the server, load the plugins, restore the workspace, then save it on each change.

import "@lumino/widgets/style/index.css";
import "./host.css";
import "./frame/frame.css";
import "./frame/assistant/assistant.css";
import { createRoot } from "react-dom/client";
import { App } from "./frame/App";
import { keepSeen, startAssistant } from "./frame/assistant/held";
import { keptRoute, registerHostCommands } from "./frame/commands";
import { layOutDefault } from "./frame/layouts";
import { takeKept, takeValues, trackPlaces } from "./frame/places";
import { FRAME_DEFAULTS, type FrameSizes, Stale, store } from "./frame/store";
import { commands } from "./platform/commands";
import type { SavedArea } from "./platform/dock";
import { loadFonts } from "./platform/fonts";
import { keys } from "./platform/keys";
import { load, loaded } from "./platform/loader";
import { notices } from "./platform/notices";
import { server } from "./platform/server";
import { state } from "./platform/state";
import { suitebox } from "./platform/suites";
import { mounts, revs, workspace } from "./platform/workspace";

const SAVE_AFTER_MS = 300;

/** The suite whose first screen is the project's map. */
const MAP_SUITE = "study";

/** The workspace as saved: the frame, the suite shown, and each suite's arrangement by its id (WB-13). */
interface Saved {
  frame: FrameSizes;
  suite: string;
  dock: Record<string, SavedArea>;
}

const current = (): Saved => ({ frame: store.get().frame, suite: store.get().suite, dock: workspace.save() });

// The kept scripts and the tests read the page through this object alone. A wait polls `probe` or `state`, so
// neither holds a costly measure: those `measure` finds only when it is asked.
const nanopnp = {
  ready: false,
  error: null as string | null,
  execute: (id: string, args?: Record<string, unknown>) => commands.execute(id, args),
  probe: (viewId: string) => workspace.probe(viewId),
  measure: (viewId: string, name: string) => workspace.measure(viewId, name),
  state() {
    const frame = store.get();
    return {
      theme: state.theme(),
      selection: state.selection(),
      activeView: workspace.activeView(),
      groups: workspace.groups(),
      boxes: workspace.boxes(),
      workspace: current(),
      shownDock: workspace.saveShown(),
      suite: frame.suite,
      tool: frame.tool,
      study: frame.study,
      trail: frame.trail.length,
      dialog: frame.dialog,
      project: frame.project?.name ?? null,
      laidOut: store.laidOut(),
      problems: frame.problems.length,
      history: frame.history,
      mounts: { ...mounts },
      revs: { ...revs },
      probes: workspace.probes(),
      properties: (workspace.properties()?.sections ?? []).flatMap((section) =>
        section.fields.map(({ id, label, value }) => ({ id, label, value })),
      ),
      commands: commands.list().map((command) => command.id),
      notices: notices.list(),
      plugins: loaded.map(({ name, version, error }) => ({ name, version, error })),
      // The requests in flight, and one while the workspace's save waits on its timer (RUL-8.30-1).
      pending: server.pending() + (saveArmed ? 1 : 0),
    };
  },
};
(window as unknown as { __nanopnp: typeof nanopnp }).__nanopnp = nanopnp;

// The user's look and keys, from the settings, on the root and the commands.
function applySettings(): void {
  const root = document.documentElement;
  const chosen = store.get().theme;
  const accent = chosen?.accent ?? (store.setting("accent") === "amber" ? "amber" : "violet");
  state.setTheme(
    String(store.setting("theme") ?? "system"),
    chosen?.editable ? { base: chosen.base, css: chosen.css } : null,
    accent,
  );
  root.dataset.density = String(store.setting("density") ?? "medium");
  root.dataset.spacing = String(store.setting("spacing") ?? "default");
  const motion = store.setting("reduced_motion");
  if (motion === "on") root.dataset.motion = "reduce";
  else if (motion === "off") root.dataset.motion = "full";
  else delete root.dataset.motion;
  const bound = store.setting("keys");
  keys.set(bound && typeof bound === "object" ? (bound as Record<string, string>) : {});
}

const asSaved = (value: unknown): Saved | null => {
  if (!value || typeof value !== "object") return null;
  const { frame, suite, dock } = value as Partial<Saved>;
  const known = suite !== undefined && suitebox.get(suite) !== undefined;
  return {
    frame: { ...FRAME_DEFAULTS, ...(frame ?? {}) },
    suite: known && suite ? suite : store.get().suite,
    dock: dock && typeof dock === "object" ? dock : {},
  };
};

// Show a suite's own arrangement; a suite shown the first time lays out its default views (WB-71).
function showSuite(suite: string, trees?: Record<string, SavedArea>): void {
  const first = trees === undefined ? workspace.show(suite) : workspace.restore(trees, suite);
  if (first) layOutDefault(suite);
}

let saving: number | undefined;
/** Whether the workspace's save waits on its timer. */
let saveArmed = false;
let lastSaved = "";
/** Whether the page starts again on another project: a save would write this one's arrangement into it. */
let leaving = false;

// Save the workspace: in the project's file where one is open, else in this tab.
function save(): void {
  if (leaving) return;
  window.clearTimeout(saving);
  saveArmed = true;
  saving = window.setTimeout(() => {
    saveArmed = false;
    const saved = current();
    const text = JSON.stringify(saved);
    if (text === lastSaved) return;
    lastSaved = text;
    if (store.get().project?.name != null) {
      // A save refused for another project's is told in a notice.
      void store.write("workspace", { workspace: saved }).catch((error: unknown) => {
        if (!(error instanceof Stale)) console.error(error);
      });
    } else state.setWorkspace(saved);
  }, SAVE_AFTER_MS);
}

async function start(): Promise<void> {
  registerHostCommands();
  commands.listen();
  const root = document.getElementById("workbench");
  if (root === null) throw new Error("the page has no #workbench");
  const host = await new Promise<HTMLElement>((resolve) => createRoot(root).render(<App onWorkspace={resolve} />));
  workspace.attach(host);
  // The fonts come with the state, so that no view is drawn before its faces are there.
  await Promise.all([store.start(), startAssistant(), loadFonts()]);
  applySettings();
  // The look and the keys are set again only as the settings change, not at every change of the frame's state.
  let applied = [store.get().settings, store.get().theme];
  store.subscribe(() => {
    const { settings, theme } = store.get();
    if (settings === applied[0] && theme === applied[1]) return;
    applied = [settings, theme];
    applySettings();
  });

  takeValues();
  keepSeen();
  const listing = await server.listing();
  // The bar's suites and the tree's kinds are the listing's, a refused plugin's among them.
  suitebox.set(listing);
  await load(listing.plugins);

  // The project this page laid out: the store names it in each write that acts on the project.
  const opened = store.laidOut();
  const restored = asSaved(opened === null ? state.workspace() : await server.read("frame", "workspace"));
  if (restored) store.set({ frame: restored.frame, suite: restored.suite });
  // The tab's own place goes before the project's saved suite, which another tab may have moved.
  const kept = takeKept();
  const place = state.selection();
  // A tab that kept no place of the project opens on its map, whatever suite and views the project saved (WB-138).
  const fresh = !kept && opened !== null && suitebox.get(MAP_SUITE) !== undefined;
  if (fresh) store.set({ suite: MAP_SUITE });
  // A suite with no saved arrangement opens on its default views; the plugins' table is never first.
  workspace.keepingSelection(() => showSuite(store.get().suite, restored?.dock ?? {}));
  if (kept && place === null) state.select(null);
  if (fresh) {
    await commands
      .execute("study:project-map")
      .catch((error: unknown) => console.warn("the project map did not open", error));
    // A layout restored with no view of an item selects none: the study the tree unfolds is then the one shown.
    const { study } = store.get();
    if (state.selection() === null && study !== null) state.select(`study/${study}`);
  }
  lastSaved = JSON.stringify(current());
  trackPlaces();

  workspace.onLayout(save);
  let { frame, suite } = store.get();
  store.subscribe(() => {
    const now = store.get();
    if (now.suite !== suite) {
      suite = now.suite;
      showSuite(suite);
      save();
    }
    if (now.frame !== frame) {
      frame = now.frame;
      save();
    }
    // Another project opened, or made in this one's folder: the page starts again on its workspace, and saves nothing
    // of this one into it.
    if (store.replaced()) {
      leaving = true;
      window.clearTimeout(saving);
      window.location.reload();
    }
  });

  keptRoute();

  nanopnp.ready = true;
  document.body.dataset.ready = "true";
}

start().catch((error: unknown) => {
  const text = error instanceof Error ? error.message : String(error);
  console.error("the workbench failed to start", error);
  nanopnp.error = text;
  document.body.dataset.ready = "failed";
});
