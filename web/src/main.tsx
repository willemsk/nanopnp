// The workbench's host, started by index.html: draw the frame, attach the dock, read the frame's state
// from the server, load the plugins, restore the workspace, then save it on each change.

import "@lumino/widgets/style/index.css";
import "./host.css";
import "./frame/frame.css";
import { createRoot } from "react-dom/client";
import { App } from "./frame/App";
import { registerHostCommands } from "./frame/commands";
import { FRAME_DEFAULTS, type FrameSizes, type Layout, store } from "./frame/store";
import { commands } from "./platform/commands";
import type { SavedArea } from "./platform/dock";
import { keys } from "./platform/keys";
import { load, loaded } from "./platform/loader";
import { notices } from "./platform/notices";
import { server } from "./platform/server";
import { state } from "./platform/state";
import { mounts, revs, workspace } from "./platform/workspace";

const FIRST_VIEW = "about:open";
const SAVE_AFTER_MS = 300;

interface Saved {
  frame: FrameSizes;
  dock: SavedArea | null;
}

// The kept scripts and the tests read the page through this object alone.
const nanopnp = {
  ready: false,
  error: null as string | null,
  execute: (id: string, args?: Record<string, unknown>) => commands.execute(id, args),
  state() {
    const frame = store.get();
    return {
      theme: state.theme(),
      selection: state.selection(),
      activeView: workspace.activeView(),
      groups: workspace.groups(),
      boxes: workspace.boxes(),
      workspace: { frame: frame.frame, dock: workspace.save() },
      suite: frame.suite,
      layout: frame.layout,
      project: frame.project?.name ?? null,
      problems: frame.problems.length,
      mounts: { ...mounts },
      revs: { ...revs },
      probes: workspace.probes(),
      properties: (workspace.properties()?.sections ?? []).flatMap((section) =>
        section.fields.map(({ id, label, value }) => ({ id, label, value })),
      ),
      commands: commands.list().map((command) => command.id),
      notices: notices.list(),
      plugins: loaded.map(({ name, version, error }) => ({ name, version, error })),
    };
  },
};
(window as unknown as { __nanopnp: typeof nanopnp }).__nanopnp = nanopnp;

// The user's look and keys, from the settings, on the root and the commands.
function applySettings(): void {
  const root = document.documentElement;
  state.setTheme(String(store.setting("theme") ?? "system"));
  root.dataset.density = String(store.setting("density") ?? "medium");
  root.dataset.spacing = String(store.setting("spacing") ?? "default");
  const motion = store.setting("reduced_motion");
  if (motion === "on") root.dataset.motion = "reduce";
  else if (motion === "off") root.dataset.motion = "full";
  else delete root.dataset.motion;
  const chosen = store.setting("keys");
  keys.set(chosen && typeof chosen === "object" ? (chosen as Record<string, string>) : {});
}

const asSaved = (value: unknown): Saved | null => {
  if (!value || typeof value !== "object") return null;
  const { frame, dock } = value as Partial<Saved>;
  return { frame: { ...FRAME_DEFAULTS, ...(frame ?? {}) }, dock: dock ?? null };
};

let saving: number | undefined;
let lastSaved = "";

// Save the workspace: in the project's file where one is open, else in this tab.
function save(): void {
  window.clearTimeout(saving);
  saving = window.setTimeout(() => {
    const saved: Saved = { frame: store.get().frame, dock: workspace.save() };
    const text = JSON.stringify(saved);
    if (text === lastSaved) return;
    lastSaved = text;
    if (store.get().project?.name != null) {
      void store.write("workspace", { workspace: saved }).catch((error: unknown) => console.error(error));
    } else state.setWorkspace(saved);
  }, SAVE_AFTER_MS);
}

// The design round's layout, from the page's address; `b` without one.
function chosenLayout(): Layout {
  const asked = new URLSearchParams(window.location.search).get("layout");
  return asked === "a" || asked === "c" ? asked : "b";
}

async function start(): Promise<void> {
  store.set({ layout: chosenLayout() });
  registerHostCommands();
  commands.listen();
  const root = document.getElementById("workbench");
  if (root === null) throw new Error("the page has no #workbench");
  const host = await new Promise<HTMLElement>((resolve) => createRoot(root).render(<App onWorkspace={resolve} />));
  workspace.attach(host);
  await store.start();
  applySettings();
  store.subscribe(applySettings);

  const listing = await server.listing();
  await load(listing.plugins);

  const opened = store.get().project?.root ?? null;
  const restored = asSaved(opened === null ? state.workspace() : await server.read("frame", "workspace"));
  if (restored) {
    store.set({ frame: restored.frame });
    if (restored.dock) workspace.restore(restored.dock);
  }
  if (workspace.empty() && commands.has(FIRST_VIEW)) await commands.execute(FIRST_VIEW);
  lastSaved = JSON.stringify({ frame: store.get().frame, dock: workspace.save() });

  workspace.onLayout(save);
  let frame = store.get().frame;
  store.subscribe(() => {
    const now = store.get();
    if (now.frame !== frame) {
      frame = now.frame;
      save();
    }
    // Another project opened: the page starts again on its workspace.
    if ((now.project?.root ?? null) !== opened) window.location.reload();
  });

  nanopnp.ready = true;
  document.body.dataset.ready = "true";
}

start().catch((error: unknown) => {
  const text = error instanceof Error ? error.message : String(error);
  console.error("the workbench failed to start", error);
  nanopnp.error = text;
  document.body.dataset.ready = "failed";
});
