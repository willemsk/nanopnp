// The host's own commands, owned by `app` and `workspace`: the dialogs, the panels, the suites and the
// dock's moves. Each is in the palette, and a chord the user may rebind in the settings.

import { bottombox } from "../platform/bottom";
import { commands } from "../platform/commands";
import { notices } from "../platform/notices";
import { state } from "../platform/state";
import { suitebox } from "../platform/suites";
import { isNode, treebox } from "../platform/trees";
import { reasonOf } from "../platform/words";
import { workspace } from "../platform/workspace";
import type { Command } from "../workbench-api";
import { setUp, showAssistant } from "./assistant/open";
import { setChangedOnly } from "./ChangedOnly";
import { layOutDefault, syncLayoutCommands } from "./layouts";
import { LIMITS } from "./PaneHead";
import { goBack } from "./places";
import {
  focusAction,
  focusField,
  frame,
  hasProject,
  selectItem,
  showField,
  showItem,
  showProperties,
  showTool,
} from "./selecting";
import { type Dialog, FRAME_DEFAULTS, type FrameSizes, folds, Stale, store, unstarted } from "./store";
import { openGlossary } from "./Term";

// The project's items as the last read listed them. An item a read no longer lists was renamed or deleted, here or in
// another tab: its views close, as its own tab closed them (WB-110). An item new to a read closes nothing, so a view
// opened before the read that lists its item stays.
let listed: Set<string> = new Set();
let read: unknown = null;
store.subscribe(() => {
  const { project } = store.get();
  if (project === read) return;
  read = project;
  const now = new Set(
    Object.entries(project?.items ?? {}).flatMap(([kind, items]) => items.map((item) => `${kind}/${item.name}`)),
  );
  for (const item of listed) if (!now.has(item)) forgetItem(item);
  listed = now;
});

/**
 * Close the views of an item that has gone. Where a study took the last view of the shown suite Study with it, the
 * project map opens in their place, so that no blank area is left (WB-138).
 */
function forgetItem(item: string): void {
  workspace.forget(item);
  const { suite, project } = store.get();
  if (!item.startsWith("study/") || suite !== "study" || !workspace.empty() || unstarted(project)) return;
  void commands
    .execute("study:project-map")
    .catch((error: unknown) => console.warn("the project map did not open", error));
}

/** How far a command moves a panel's or an area's separator, in pixels: as far as a side pane's *Wider*. */
const SIZE_STEP = 64;

const open = (dialog: Dialog, opening = ""): void => store.set({ dialog, opening });
/**
 * The suites that show a project's own models and studies, in whose place an empty project shows how its first study
 * starts. The Library lists other sources too, and a plugin's suite its own items.
 */
export const STARTS_A_STUDY: ReadonlySet<string> = new Set([
  "molecular",
  "meso",
  "continuum",
  "physics",
  "study",
  "analysis",
]);
/** The key of the tab's own values that holds the project whose route this tab shows. */
const ROUTE = "route";

/** Show the guided route in this tab; with no project open, once the new project it asks for is. */
function openRoute(): void {
  const root = store.laidOut();
  state.shared.set("frame", ROUTE, { root, mark: store.mark() });
  if (root === null) {
    open("new-project");
    return;
  }
  store.set({ route: true });
}

export function leaveRoute(): void {
  state.shared.set("frame", ROUTE, null);
  store.set({ route: false });
}

/** Give up a route that waits for a new project, where that project is not made. */
export function dropAskedRoute(): void {
  const kept = state.shared.get("frame", ROUTE) as { root: string | null } | null | undefined;
  if (kept != null && kept.root === null) state.shared.set("frame", ROUTE, null);
}

/**
 * Show the route again where this tab showed it before the page loaded, in the project open. One asked for before
 * there was a project goes on in the empty project made for it, and in no other.
 */
export function keptRoute(): void {
  const kept = state.shared.get("frame", ROUTE) as { root: string | null; mark?: string | null } | null | undefined;
  const root = store.laidOut();
  if (kept == null || root === null) return;
  if ((kept.root === root && !store.outlived(kept.mark)) || (kept.root === null && unstarted(store.get().project)))
    openRoute();
  else leaveRoute();
}

/**
 * A side pane's fold toggled, or as `{folded, px}` sets it: `folded` folds or unfolds the pane, and `px` sizes it
 * within its limits, as a suite's own layout does.
 */
function paneFrame(pane: "rail" | "properties", args?: Record<string, unknown>): Partial<FrameSizes> {
  const size = pane === "rail" ? "rail_px" : "properties_px";
  const folded = typeof args?.folded === "boolean" ? args.folded : !folds(store.get().frame)[pane];
  const patch: Partial<FrameSizes> = pane === "rail" ? { rail_folded: folded } : { properties_folded: folded };
  if (typeof args?.px === "number" && Number.isFinite(args.px)) {
    const [low, high] = LIMITS[size];
    patch[size] = Math.min(high, Math.max(low, args.px));
  }
  return patch;
}

function refuse(done: boolean, why: string): void {
  if (!done) throw new Error(why);
}

/** What the frame's `undo` and `redo` answer: the step's label, and the item and field *Show* opens. */
interface Stepped {
  label: string;
  item: string | null;
  path: string | null;
  /** The tool whose form holds the field, where its path alone does not say so. */
  tool: string | null;
  /** What a step of one value went from and to, in the look's number format; null for a step of more. */
  values: [string, string] | null;
}

/** The notice of the last undo or redo. */
let stepped: number | null = null;

/**
 * Undo the project's last edit, or redo the last undone, and say it in a notice whose *Show* opens its item, and its
 * field where the step names one; nothing moves by itself (WB-107). A refusal is said in a notice.
 */
async function step(back: boolean): Promise<void> {
  let done: Stepped;
  try {
    done = await store.write<Stepped>(back ? "undo" : "redo");
  } catch (error) {
    if (!(error instanceof Stale)) notices.notify("app", reasonOf(error));
    return;
  }
  const { item, path, tool } = done;
  const link =
    item === null
      ? undefined
      : path
        ? { label: "Show", command: "app:show-field", args: { item, path, ...(tool && { tool }) } }
        : { label: "Show", command: "app:show-item", args: { item } };
  // One notice stands for the last undo or redo: the next takes its place, and the log keeps each.
  if (stepped !== null) notices.withdraw(stepped);
  const values = done.values ? `, from ${done.values[0]} to ${done.values[1]}` : "";
  stepped = notices.notify("app", `${back ? "Undone" : "Redone"}: ${done.label}${values}`, link).id;
}

const APP: Command[] = [
  { id: "app:palette", label: "Command palette", keys: ["Accel K"], run: () => open("palette") },
  {
    id: "app:settings",
    label: "Settings",
    keys: ["Accel Alt S"],
    // A link to one setting opens the settings on it alone.
    run: (args) => open("settings", typeof args?.search === "string" ? args.search : ""),
  },
  { id: "app:assistant-settings", label: "Assistant settings", enabled: hasProject, run: () => setUp() },
  { id: "app:route", label: "Step-by-step guide", run: openRoute },
  { id: "app:help", label: "Help", keys: ["F1"], run: () => open("help") },
  {
    id: "app:glossary",
    label: "Glossary",
    run: (args) => openGlossary(typeof args?.term === "string" ? args.term : ""),
  },
  {
    id: "app:show-field",
    label: "Show a field in its form",
    hidden: true,
    run: (args) => {
      const item = typeof args?.item === "string" ? args.item : "";
      const path = typeof args?.path === "string" ? args.path : "";
      if (!item.includes("/") || path === "") throw new Error("app:show-field takes an item and a case path");
      showField(item, path, typeof args?.tool === "string" ? args.tool : undefined);
    },
  },
  {
    id: "app:show-item",
    label: "Show an item in its suite",
    hidden: true,
    run: (args) => {
      const item = typeof args?.item === "string" ? args.item : "";
      if (!item.includes("/")) throw new Error("app:show-item takes an item");
      showItem(item);
    },
  },
  {
    id: "app:show-property",
    label: "Show a view's setting in the properties",
    hidden: true,
    run: (args) => {
      const field = typeof args?.field === "string" ? args.field : "";
      if (field === "") throw new Error("app:show-property takes a field");
      // A view's own settings stand in the properties pane: it unfolds before its box is focused.
      showProperties();
      void focusField(field);
    },
  },
  {
    id: "app:show-tool",
    label: "Show a tool under an item",
    hidden: true,
    run: (args) => {
      const item = typeof args?.item === "string" ? args.item : "";
      const tool = typeof args?.tool === "string" ? args.tool : "";
      const entry = typeof args?.entry === "number" ? args.entry : undefined;
      if (!item.includes("/") || tool === "") throw new Error("app:show-tool takes an item and a tool");
      showTool(item, tool, entry);
      if (args?.focus !== "action") return;
      showProperties();
      void focusAction(tool);
    },
  },
  {
    id: "app:reopen-views",
    label: "Show a selected node's views again",
    hidden: true,
    run: (args) => {
      // A node selected and listed by the shown suite's tree is selected again: its tool's views open, and those it
      // no longer names close. Anything else is left as it is.
      const item = typeof args?.item === "string" ? args.item : "";
      if (isNode(item) && state.selection() === item && treebox.node(item) !== undefined) selectItem(item);
    },
  },
  {
    id: "app:ask",
    label: "Ask a question first",
    hidden: true,
    run: (args) => {
      const question = typeof args?.question === "string" ? args.question : "";
      const label = typeof args?.label === "string" && args.label !== "" ? args.label : "Continue";
      if (question === "") throw new Error("app:ask takes a question");
      return new Promise<boolean>((answer) =>
        store.askFirst({
          title: `${label}?`,
          text: question,
          action: label,
          run: () => answer(true),
          cancel: () => answer(false),
        }),
      );
    },
  },
  {
    id: "app:dialog",
    label: "Show a view in a dialog",
    hidden: true,
    run: (args) => {
      const kind = typeof args?.kind === "string" ? args.kind : "";
      const title = typeof args?.title === "string" ? args.title : "";
      if (!workspace.hasKind(kind) || title === "")
        throw new Error("app:dialog takes a registered view kind and a title");
      const given = typeof args?.subject === "object" && args.subject !== null ? Object.entries(args.subject) : [];
      const subject = Object.fromEntries(given.map(([key, value]) => [key, String(value)]));
      const icon = typeof args?.icon === "string" ? args.icon : "";
      store.set({ dialog: "view", viewing: { kind, subject, title, icon } });
    },
  },
  {
    id: "app:dialog-close",
    label: "Close the dialog of a view",
    hidden: true,
    run: () => {
      if (store.get().dialog === "view") store.set({ dialog: null, viewing: null });
    },
  },
  // The browser's own chord for its history: in the workbench it walks the tab's places, and a box typed in keeps it.
  {
    id: "app:back",
    label: "Back",
    keys: ["Alt ArrowLeft"],
    outsideText: true,
    enabled: () => store.get().trail.length > 0,
    run: goBack,
  },
  // A box that takes typed text keeps the two chords for its own text (`outsideText`).
  {
    id: "app:undo",
    label: "Undo",
    keys: ["Accel Z"],
    outsideText: true,
    enabled: () => hasProject() && store.get().history.undo !== null,
    run: () => step(true),
  },
  {
    id: "app:redo",
    label: "Redo",
    keys: ["Accel Shift Z"],
    outsideText: true,
    enabled: () => hasProject() && store.get().history.redo !== null,
    run: () => step(false),
  },
  { id: "app:new-project", label: "New project…", run: () => open("new-project") },
  { id: "app:new-study", label: "New study…", enabled: hasProject, run: () => open("new-study") },
  {
    id: "app:first-study",
    label: "Start from a structure",
    hidden: true,
    enabled: hasProject,
    run: async () => {
      // A project that holds something already takes its next study by the dialog.
      if (!unstarted(store.get().project)) {
        open("new-study");
        return;
      }
      if (!STARTS_A_STUDY.has(store.get().suite)) await commands.execute("app:suite-molecular");
      requestAnimationFrame(() => document.querySelector<HTMLElement>("[data-first-choose]")?.focus());
    },
  },
  // A branch's + names its kind; a kind a plugin declares makes its items by `app:new-item`, a model by `app:new-model`.
  { id: "app:new-model", label: "New model…", hidden: true, enabled: hasProject, run: newItem },
  { id: "app:new-item", label: "New item…", hidden: true, enabled: hasProject, run: newItem },
  {
    id: "app:clone-model",
    label: "Duplicate a model…",
    hidden: true,
    enabled: hasProject,
    run: (args) => openNaming("clone-model", modelOf(args), args?.answer === true),
  },
  {
    // The study the tree unfolds is the tab's own: a view that follows it asks here.
    id: "app:open-study",
    label: "Name the open study",
    hidden: true,
    run: () => store.get().study,
  },
  {
    id: "app:clone-study",
    label: "Duplicate a study…",
    hidden: true,
    enabled: hasProject,
    run: (args) => {
      if (typeof args?.study !== "string" || args.study === "") throw new Error("app:clone-study takes a study");
      open("clone-study", args.study);
    },
  },
  {
    id: "app:rename-model",
    label: "Rename a model…",
    hidden: true,
    enabled: hasProject,
    run: (args) => openNaming("rename-model", modelOf(args), args?.answer === true),
  },
  {
    id: "app:delete-model",
    label: "Delete a model…",
    hidden: true,
    enabled: hasProject,
    run: (args) => deleteModel(modelOf(args)),
  },
  {
    id: "app:delete-study",
    label: "Delete a study…",
    hidden: true,
    enabled: hasProject,
    run: (args) => {
      if (typeof args?.study !== "string" || args.study === "") throw new Error("app:delete-study takes a study");
      return deleteStudy(args.study);
    },
  },
  { id: "app:open-library", label: "Open my library", run: () => store.write("open-library") },
  { id: "app:open-project", label: "Open project…", keys: ["Accel O"], run: () => open("open-project") },
  {
    id: "app:import-case",
    label: "Import case…",
    run: () => open("import-case"),
  },
  { id: "app:export", label: "Export project…", enabled: hasProject, run: () => open("export") },
  {
    id: "app:requests",
    label: "Assistant's requests…",
    enabled: hasProject,
    run: async () => {
      open("requests");
      store.set({ said: null });
      // A budget set in a terminal names no topic, so it is read as the dialog opens.
      await store.requests();
    },
  },
  { id: "app:reload", label: "Reload tab", run: () => window.location.reload() },
  {
    id: "app:quit",
    label: "Quit",
    run: () => (store.setting("confirm") === false ? void store.write("quit").catch(() => undefined) : open("quit")),
  },
  {
    id: "app:toggle-rail",
    label: "Show or hide project tree",
    keys: ["Accel B"],
    run: (args) => {
      // A tree that a pick folded to its head, in a frame of one column, is unfolded first.
      const { treeFolded, frame: now } = store.get();
      if (args?.folded === undefined && treeFolded && !folds(now).rail) store.set({ treeFolded: false });
      else frame(paneFrame("rail", args));
    },
  },
  {
    id: "app:toggle-properties",
    label: "Show or hide properties",
    keys: ["Accel Alt B"],
    run: (args) => frame(paneFrame("properties", args)),
  },
  {
    id: "app:toggle-bottom",
    label: "Show or hide bottom panel",
    keys: ["Accel J"],
    run: () => frame({ bottom_folded: !folds(store.get().frame).bottom }),
  },
  {
    id: "app:toggle-assistant",
    label: "Show or hide assistant",
    // On a keyboard whose AltGr types a letter with A, a text box keeps the chord.
    keys: ["Accel Alt A"],
    enabled: hasProject,
    run: (args) => showAssistant(typeof args?.folded === "boolean" ? !args.folded : folds(store.get().frame).assistant),
  },
  {
    id: "app:focus",
    label: "Focus views",
    keys: ["Accel Shift F"],
    // A second press gives each pane back the fold it had.
    run: () => store.set({ frame: { ...store.get().frame, focus: !store.get().frame.focus } }),
  },
  // A drag's single-pointer path (WCAG 2.2 2.5.7), as the side panes' size menus are.
  ...(
    [
      ["taller", 1],
      ["shorter", -1],
    ] as const
  ).map(
    ([word, sign]): Command => ({
      id: `app:bottom-${word}`,
      label: `Make bottom panel ${word}`,
      run: () => {
        const [low, high] = LIMITS.bottom_px;
        const to = store.get().frame.bottom_px + sign * SIZE_STEP;
        frame({ bottom_folded: false, bottom_px: Math.min(high, Math.max(low, to)) });
      },
    }),
  ),
  ...(["queue", "requests", "log", "problems", "changes"] as const).map(
    (tab): Command => ({
      id: `app:show-${tab}`,
      label: `Show ${tab === "changes" ? "changed values" : tab}`,
      keys: tab === "problems" ? ["Alt Shift P"] : undefined,
      run: () => frame({ bottom_folded: false, bottom_tab: tab }),
    }),
  ),
  {
    id: "app:show-bottom",
    label: "Show a tab of the bottom panel",
    hidden: true,
    run: (args) => {
      // A plugin's tab is shown by its id, as `console:show` shows the console's: one the shown suite lists.
      const tab = typeof args?.tab === "string" ? args.tab : "";
      const own = ["queue", "requests", "log", "problems", "changes"].includes(tab);
      if (!own && !bottombox.of(store.get().suite).some((listed) => listed.id === tab)) {
        throw new Error(`app:show-bottom takes a tab the bottom panel lists in this suite, not "${tab}"`);
      }
      frame({ bottom_folded: false, bottom_tab: tab });
    },
  },
  {
    id: "app:changed-only",
    label: "Show changed values only",
    run: () => setChangedOnly(),
  },
];

/** The commands that show each suite, by its id, each with what removes it. */
const suiteCommands = new Map<string, () => void>();

/**
 * Register `app:suite-<id>` for each suite the bar lists, its chord Ctrl+Alt+0 to 9 by its place in the listing, and
 * remove those of suites gone, as a refused plugin's.
 */
function syncSuiteCommands(): void {
  const wanted = new Map(suitebox.all().map((suite) => [`app:suite-${suite.id}`, suite]));
  for (const [id, remove] of [...suiteCommands]) {
    if (!wanted.has(id)) {
      remove();
      suiteCommands.delete(id);
    }
  }
  for (const [id, suite] of wanted) {
    if (suiteCommands.has(id)) continue;
    const command: Command = {
      id,
      label: `Go to ${suite.title}`,
      keys: suite.place === null ? undefined : [`Accel Alt ${suite.place}`],
      run: () => store.set({ suite: suite.id, treeFolded: false }),
    };
    suiteCommands.set(id, commands.register(command, "app"));
  }
}

/** A kind of item as a sentence names one: `continuum model`; `item` for a kind not listed. */
export const oneOf = (kind: string): string => suitebox.kind(kind)?.one ?? "item";

/**
 * Open a naming dialog. With `answer` the command resolves with the item made or renamed, null where it is cancelled,
 * and its caller shows it; without, the dialog selects it.
 */
function openNaming(dialog: Dialog, opening: string, answer: boolean): Promise<string | null> | undefined {
  open(dialog, opening);
  if (!answer) return undefined;
  return new Promise((naming) => store.set({ naming }));
}

/** Name a new item of a listed kind in the frame's dialog, which makes it (WB-110). */
function newItem(args?: Record<string, unknown>): Promise<string | null> | undefined {
  const kind = typeof args?.kind === "string" ? args.kind : "";
  if (suitebox.kind(kind) === undefined) throw new Error(`no kind of item ${kind || "named"} is listed`);
  return openNaming("new-model", kind, args?.answer === true);
}

/** The model or the plugin's item a command's `item` names, `<kind>/<name>`. */
function modelOf(args?: Record<string, unknown>): string {
  const item = typeof args?.item === "string" ? args.item : "";
  if (!item.includes("/")) throw new Error("the command takes an item");
  return item;
}

/** What the question before each deletion ends with: the history takes one back (WB-107). */
const UNDONE = "You can undo this until you quit nanopnp.";

/**
 * Delete a model, asked first whatever the setting *Ask before resetting or quitting* says; a model the project uses
 * is refused before the question, its refusal naming what uses it (WB-110). Its views close once it is deleted.
 */
export function deleteModel(item: string): Promise<void> {
  const [kind, name] = [item.slice(0, item.indexOf("/")), item.slice(item.indexOf("/") + 1)];
  return deleting("delete-model", { item }, item, () => ({
    title: `Delete the ${oneOf(kind)} “${name}”?`,
    text: `Deletes its file from the project. Nothing in the project uses this model. ${UNDONE}`,
  }));
}

/**
 * Delete a study, asked as a model's deletion is; one whose run waits or runs is refused before the question. Its runs
 * stay on the disk until the settings' clean-up removes them, and the question says how many (WB-153).
 */
function deleteStudy(study: string): Promise<void> {
  return deleting<{ runs: number; sweeps: number }>("delete-study", { study }, `study/${study}`, (kept) => ({
    title: `Delete the study “${study}”?`,
    text: `Deletes the study file and its sweep settings. ${keptWords(kept)} ${UNDONE}`,
  }));
}

const keptWords = ({ runs, sweeps }: { runs: number; sweeps: number }): string => {
  const where = "in Settings › Runs and storage.";
  // A sweep whose points were all refused has a record and no run, and still holds the study's name.
  if (runs === 0 && sweeps > 0) return `It has no runs. The record of its sweep is kept. You can delete it ${where}`;
  if (runs === 0) return "It has no runs.";
  return runs === 1
    ? `Its run is kept. You can delete it ${where}`
    : `Its ${runs} runs are kept. You can delete them ${where}`;
};

/** Ask before a write that deletes `item`, once the server has checked that it may go; then close the item's views. */
async function deleting<T>(
  write: string,
  values: Record<string, unknown>,
  item: string,
  asked: (checked: T) => { title: string; text: string },
): Promise<void> {
  const said = (error: unknown): void => {
    if (!(error instanceof Stale)) notices.notify("frame", reasonOf(error));
  };
  let checked: T;
  try {
    checked = await store.write<T>(write, { ...values, check: true });
  } catch (error) {
    said(error);
    return;
  }
  store.set({
    dialog: "confirm",
    asking: {
      ...asked(checked),
      action: "Delete",
      always: true,
      run: () =>
        store.write(write, values).then(() => {
          forgetItem(item);
          if (state.selection() === item) state.select(null);
        }, said),
    },
  });
}

const WORKSPACE: Command[] = [
  {
    id: "workspace:split-right",
    label: "Split right",
    // Held in a narrow window, whose areas stand one under another (WB-162).
    enabled: () => workspace.canSplit("right"),
    keys: ["Accel \\"],
    run: () => refuse(workspace.split("right"), "Cannot split this area, because it has only one view."),
  },
  {
    id: "workspace:split-down",
    label: "Split down",
    enabled: () => workspace.canSplit("down"),
    run: () => refuse(workspace.split("down"), "Cannot split this area, because it has only one view."),
  },
  {
    id: "workspace:move-to-next",
    label: "Move view to next area",
    run: () => refuse(workspace.moveToNext(), "The workspace has one area."),
  },
  {
    id: "workspace:close-view",
    label: "Close view",
    // A chord that does not apply is left unrun, never thrown from the key's handler as the palette's refusal is.
    enabled: () => workspace.canClose(),
    keys: ["Accel Alt W"],
    run: () => {
      refuse(workspace.closeActive(), "No view is active.");
      // The last view closed leaves no tab: the focus goes to the suite's button, never to the page.
      if (document.activeElement === document.body) {
        document.querySelector<HTMLElement>("[data-region='suites'] [aria-current='page']")?.focus();
      }
    },
  },
  {
    id: "workspace:next-group",
    label: "Next area",
    enabled: () => workspace.areaCount() > 1,
    keys: ["Accel Alt G"],
    run: () => refuse(workspace.nextGroup(), "The workspace has one area."),
  },
  {
    id: "workspace:maximise",
    label: "Maximise or restore area",
    run: () => refuse(workspace.maximise(), "The workspace has one area."),
  },
  {
    id: "workspace:close-others",
    label: "Close other views",
    run: () => refuse(workspace.closeOthers(), "This area has no other views to close."),
  },
  ...(
    [
      ["grow", 1],
      ["shrink", -1],
    ] as const
  ).map(
    ([word, sign]): Command => ({
      id: `workspace:${word}-area`,
      label: `${word === "grow" ? "Grow" : "Shrink"} active area`,
      run: () => refuse(workspace.growActive(sign * SIZE_STEP), "The active view's area fills the view area."),
    }),
  ),
  {
    id: "workspace:reset-layout",
    label: "Reset layout",
    // `asked`: the caller has asked already, as a script that lays out a state does.
    run: (args) =>
      store.askFirst({
        asked: args?.asked === true,
        title: "Reset layout?",
        text: "Restores the default views and panel sizes of this suite. Closes its other views.",
        action: "Reset layout",
        run: () => {
          workspace.closeAll();
          store.set({ frame: { ...FRAME_DEFAULTS } });
          layOutDefault(store.get().suite);
        },
      }),
  },
  {
    id: "workspace:show-plugins",
    label: "Show plugins",
    enabled: () => commands.has("about:open"),
    run: () => commands.execute("about:open"),
  },
];

const MAC = /Mac|iPhone|iPad/.test(navigator.platform);

/** A chord as the keyboard shows it: `Accel` the platform's Ctrl or ⌘. */
const shownChord = (chord: string): string => chord.replace(/\bAccel\b/g, MAC ? "⌘" : "Ctrl");

/** The chord a command runs on now, as shown; null where it has none. */
export function chordOf(id: string): string | null {
  const bound = commands.list().find((each) => each.id === id)?.keys[0];
  return bound ? shownChord(bound) : null;
}

/** The chord a command runs on now, as `aria-keyshortcuts` writes it (`Control+Alt+1`); null where it has none. */
export function ariaChordOf(id: string): string | null {
  const bound = commands.list().find((each) => each.id === id)?.keys[0];
  if (!bound) return null;
  return bound
    .split(/\s+/)
    .map((key) =>
      key === "Accel" ? (MAC ? "Meta" : "Control") : key === "Ctrl" ? "Control" : key === "Cmd" ? "Meta" : key,
    )
    .join("+");
}

/** Register the host's commands, under their owners `app` and `workspace`. */
export function registerHostCommands(): void {
  for (const command of APP) commands.register(command, "app");
  for (const command of WORKSPACE) commands.register(command, "workspace");
  syncLayoutCommands();
  treebox.on(syncLayoutCommands);
  syncSuiteCommands();
  suitebox.on(syncSuiteCommands);
}
