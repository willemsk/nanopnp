// The host's own commands, owned by `app` and `workspace`: the dialogs, the panels, the suites and the
// dock's moves. Each is in the palette, and a chord the user may rebind in the settings.

import { useSyncExternalStore } from "react";
import { bottombox } from "../platform/bottom";
import { commands } from "../platform/commands";
import { notices } from "../platform/notices";
import { server } from "../platform/server";
import { state } from "../platform/state";
import { suitebox } from "../platform/suites";
import { toolbox } from "../platform/tools";
import { isNode, treebox } from "../platform/trees";
import { reasonOf } from "../platform/words";
import { viewId, workspace } from "../platform/workspace";
import type { Command, Tool, ViewRef } from "../workbench-api";
import { setChangedOnly } from "./ChangedOnly";
import { LIMITS } from "./PaneHead";
import { goBack } from "./places";
import { firstTool } from "./RowStates";
import { type Dialog, FRAME_DEFAULTS, type FrameSizes, folds, Stale, setFrame, store, unstarted } from "./store";
import { openGlossary } from "./Term";

/** Draw again as the suites or the kinds change, as a refused plugin takes its own away. */
export function useSuites(): void {
  useSyncExternalStore(suitebox.on, suitebox.version);
}

/** The suite an item of `kind` is shown in: the shown suite where its tools edit the kind, else the kind's own. */
function suiteOfKind(kind: string): string {
  const suite = store.get().suite;
  return suitebox.kindOf(suite) === kind ? suite : (suitebox.homeOf(kind) ?? kind);
}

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

/**
 * The suite whose tools an item's form shows: the shown suite's where it edits the item's kind, else the kind's; a
 * node of a suite's tree, `<plugin>/<branch>:<id>`, the shown suite's.
 */
export function suiteFor(item: string): string {
  const [kind] = item.split("/");
  if (isNode(item)) return store.get().suite;
  return suiteOfKind(kind);
}

/**
 * The tool an item's form shows: the one selected in the tree where it is among the item's, else the first whose form
 * is not held (WB-152); a node's own tool, as its tree's read names it.
 */
export function shownTool(item: string): Tool | undefined {
  if (isNode(item)) {
    const named = treebox.node(item)?.tool ?? store.get().tool;
    return named ? toolbox.get(named) : undefined;
  }
  const tools = toolbox.of(suiteFor(item));
  const chosen = store.get().tool;
  return tools.find((tool) => tool.id === chosen) ?? firstTool(item, tools);
}

/** The view area's least width, in CSS pixels, at which a tool's views named `beside` open in areas of their own. */
export const BESIDE_MIN_PX = 640;

/**
 * Open each view a tool names for an item that is not open, then bring its first forward; false where it names none.
 * Where the dock held one area or none and the view area is `BESIDE_MIN_PX` wide or more, each view after the first
 * named `beside` and newly opened stands in an area of its own, split from the first view's: the second to the right
 * over the full height, a third under the first. In a narrower view area each opens as a tab of the one area. A view
 * named `beside: "tab"` opens as a tab of the area of the view named before it.
 */
export function openViews(tool: Tool, item: string | null): boolean {
  const views = tool.views?.(item) ?? [];
  if (views.length === 0) return false;
  const open = new Set(workspace.groups().flatMap((group) => group.views));
  // Views beside one another need room: in a narrow view area each opens as a tab of the one area.
  const single = workspace.groups().length <= 1 && workspace.width() >= BESIDE_MIN_PX;
  const fresh = views.filter((each) => !open.has(viewId(each.kind, each.subject)));
  const [first] = views;
  const opened = (view: ViewRef, run: () => void): void => {
    try {
      run();
    } catch (error) {
      console.warn(`the view ${view.kind} of ${tool.id} did not open`, error);
    }
  };
  opened(first, () => workspace.open(first.kind, first.subject));
  for (const view of fresh.filter((each) => each !== first)) {
    opened(view, () => {
      const beside = view.beside;
      if (beside === "tab") {
        // A tab of the area of the view named before it, as Outline's *Vertices* beside *Residues*: that view is
        // made active so the tab joins its area, and is brought forward again after.
        const before = views[views.indexOf(view) - 1];
        workspace.open(before.kind, before.subject);
        workspace.open(view.kind, view.subject);
        workspace.open(before.kind, before.subject);
        return;
      }
      if (beside === undefined || !single) {
        workspace.open(view.kind, view.subject);
        return;
      }
      workspace.open(first.kind, first.subject);
      workspace.open(view.kind, view.subject);
      workspace.split(beside, viewId(first.kind, first.subject), view.share);
    });
  }
  opened(first, () => workspace.open(first.kind, first.subject));
  return true;
}

/**
 * Select an item, and the tool `tool` under it, or its first not held where null (WB-75, WB-152): its form shows that tool's, and
 * where the shown suite edits its kind, the tool's views open, the first brought forward; else the item's views. A
 * node's views its tool no longer names close in the dock, as a plot group drawn another way closes its last drawing's.
 */
export function selectItem(item: string, tool: string | null = null): void {
  if (isNode(item)) {
    // A node of a suite's tree is no project item: none is opened, and its tool is its own.
    const own = tool ?? treebox.node(item)?.tool ?? null;
    store.set({ tool: own });
    state.select(item);
    const found = own === null ? undefined : toolbox.get(own);
    if (found === undefined || !openViews(found, item)) workspace.showItem(item);
    else workspace.close(item, new Set((found.views?.(item) ?? []).map((view) => viewId(view.kind, view.subject))));
    return;
  }
  const before = state.selection();
  if (opening !== null && (opening.item !== item || opening.tool !== tool)) opening = null;
  store.set({ tool });
  state.select(item);
  if (before !== item) void store.write("open-item", { item }).catch(() => undefined);
  const [kind] = item.split("/");
  const shown = suitebox.kindOf(store.get().suite) === kind ? shownTool(item) : undefined;
  if (shown === undefined || !openViews(shown, item)) workspace.showItem(item);
}

// How long a link waits for the field's form to be read before it gives up focusing it.
const FIELD_WAIT_MS = 10_000;

/** How many frames with no request in flight a shown field is watched for before it is left. */
const STILL_FRAMES = 5;

/**
 * Focus the field of a case path in the properties pane once its form is drawn; false where it never is. With `tool`,
 * a path that is a row of that tool's form and no field, as a study's model, focuses the row's button; the form shown
 * before may hold a row of the same path, which is not taken. A path in no form, as a switch of a model's terms, is
 * focused where a view in sight sets it for `item`, by its `data-control`.
 */
async function focusField(path: string, tool?: string, item?: string): Promise<boolean> {
  const [pane, named] = ['[data-region="properties"]', CSS.escape(path)];
  const inView = `[data-region="views"] [data-control="${named}"][data-item="${CSS.escape(item ?? "")}"]`;
  const row = tool === undefined ? null : `${pane} [data-tool="${CSS.escape(tool)}"] [data-row="${named}"]`;
  const find = (): HTMLElement | null =>
    document.querySelector<HTMLElement>(`${pane} [data-field="${named}"]`) ??
    (row === null ? null : document.querySelector<HTMLElement>(row)) ??
    [...document.querySelectorAll<HTMLElement>(inView)].find((each) => each.offsetParent !== null) ??
    null;
  const until = performance.now() + FIELD_WAIT_MS;
  while (performance.now() < until) {
    const field = find();
    // A field in a folded table unfolds it first, and is focused once the table shows it.
    const fold = field?.closest("[data-folded]")?.querySelector<HTMLElement>("[data-fold]");
    if (fold) {
      fold.click();
      await new Promise((done) => requestAnimationFrame(done));
      continue;
    }
    if (field) {
      const show = (shown: HTMLElement): void => {
        const control = shown.querySelector<HTMLElement>(
          "input:not([disabled]), button:not([disabled]):not([data-info] *), [tabindex='0']",
        );
        // A field held has no control to focus: the field itself takes the focus, for its words to be read.
        if (control === null) shown.tabIndex = -1;
        // In the middle: at the form's foot its sticky main action would cover the field.
        shown.scrollIntoView({ block: "center" });
        (control ?? shown).focus({ preventScroll: true });
      };
      show(field);
      await settled(() => {
        const now = find();
        if (now === null) return;
        const lost = !now.contains(document.activeElement) && document.activeElement === document.body;
        if (now !== field || lost || !inSight(now)) show(now);
      });
      return true;
    }
    await new Promise((done) => requestAnimationFrame(done));
  }
  return false;
}

/** Whether a field stands whole within its form's scrolled part, over the footer. */
function inSight(field: HTMLElement): boolean {
  const pane = field.closest<HTMLElement>("[data-region='properties']");
  const foot = pane?.querySelector<HTMLElement>(".np-Footer")?.getBoundingClientRect().top;
  const box = field.getBoundingClientRect();
  const frame = pane?.getBoundingClientRect();
  if (frame === undefined) return true;
  return box.top >= frame.top && box.bottom <= (foot ?? frame.bottom);
}

/**
 * Call `each` once a frame until the page has asked nothing for a few frames: a form drawn when its suite is shown is
 * read again, and what is drawn over a field meanwhile, as a refusal's note, moves it. A press or a key ends it, since
 * the user has moved on.
 */
async function settled(each: () => void): Promise<void> {
  let ended = false;
  const end = (): void => {
    ended = true;
  };
  const over = ["pointerdown", "keydown", "wheel"] as const;
  for (const kind of over) window.addEventListener(kind, end, { capture: true, passive: true });
  const until = performance.now() + FIELD_WAIT_MS;
  let still = 0;
  try {
    while (!ended && still < STILL_FRAMES && performance.now() < until) {
      await new Promise((done) => requestAnimationFrame(done));
      if (ended) return;
      each();
      still = server.pending() === 0 ? still + 1 : 0;
    }
  } finally {
    for (const kind of over) window.removeEventListener(kind, end, { capture: true });
  }
}

// A folded pane, or one a focused view hides, draws no form: it is shown before its control is focused.
function showProperties(): void {
  if (folds(store.get().frame).properties) frame({ properties_folded: false, focus: false });
}

/** Focus the main action of a tool's form once the pane's footer draws it, as an empty view's button leads there. */
async function focusAction(tool: string): Promise<void> {
  const pane = `[data-region="properties"] .np-Footer[data-tool="${CSS.escape(tool)}"]`;
  const find = (): HTMLElement | null => document.querySelector<HTMLElement>(`${pane} [data-primary]:not([disabled])`);
  const until = performance.now() + FIELD_WAIT_MS;
  while (performance.now() < until) {
    const action = find();
    if (action !== null) {
      action.focus();
      await settled(() => {
        // The form read again draws its action anew.
        if (document.activeElement === document.body) find()?.focus();
      });
      return;
    }
    // A form read and drawn whose action is held, or that holds none, has nothing to focus.
    if (document.querySelector(pane) !== null && server.pending() === 0) return;
    await new Promise((done) => requestAnimationFrame(done));
  }
}

// The item a suite is being shown for, whose views the suite's first showing lays out.
let aimed: string | null = null;

/** Show a suite the bar lists, where it is not the one shown, for the item about to be selected. */
function showSuiteOf(suite: string, item: string): void {
  if (suitebox.get(suite) === undefined || store.get().suite === suite) return;
  aimed = item;
  try {
    store.set({ suite });
  } finally {
    aimed = null;
  }
}

/** Show an item in its suite, as `showField` shows a field's, and select it. */
export function showItem(item: string): void {
  const [kind] = item.split("/");
  showSuiteOf(suiteOfKind(kind), item);
  selectItem(item);
}

/**
 * Show a case path's field (D7): its item's suite, the row of the tool whose paths hold it, and the field focused;
 * the item alone where no tool holds the path. `within` names the tool where its paths do not, as a value a study
 * sets among its own.
 */
export function showField(item: string, path: string, within?: string): void {
  const [kind] = item.split("/");
  const suite = suiteOfKind(kind);
  showSuiteOf(suite, item);
  const holds = (tool: Tool): boolean =>
    (tool.paths ?? []).some((held) => path === held || path.startsWith(`${held}.`));
  const tool = toolbox.of(suite).find((each) => each.id === within) ?? toolbox.of(suite).find(holds);
  selectItem(item, tool?.id ?? null);
  showProperties();
  if (tool !== undefined) void focusField(path, tool.id, item);
}

// The queue's entry whose line asked for a tool, held until that tool's next `shown` write carries it.
let opening: { item: string; tool: string; entry: number } | null = null;

/** The entry `app:show-tool` was given for this item and tool, once: the tool's next `shown` carries it. */
export function takeEntry(item: string, tool: string): number | undefined {
  if (opening === null || opening.item !== item || opening.tool !== tool) return undefined;
  const { entry } = opening;
  opening = null;
  return entry;
}

/**
 * Show a tool under an item (D11): its suite, as `showField` shows a field's, and the tool's row selected. Given the
 * number of the queue's entry whose line asked for it, the tool's next `shown` write carries it.
 */
export function showTool(item: string, id: string, entry?: number): void {
  const tool = toolbox.get(id);
  if (tool === undefined) throw new Error(`no tool ${id} is registered`);
  showSuiteOf(tool.suite, item);
  opening = entry === undefined ? null : { item, tool: id, entry };
  const again = state.selection() === item && shownTool(item)?.id === id;
  selectItem(item, id);
  // The tool shown already sends no `shown` of its own: the entry goes now.
  if (again && entry !== undefined) shownAgain(tool, item);
}

const shownListeners = new Set<(tool: Tool, item: string) => void>();

/** Listen for a tool shown again for an item it already showed; returns the function that stops listening. */
export function onShownAgain(listener: (tool: Tool, item: string) => void): () => void {
  shownListeners.add(listener);
  return () => void shownListeners.delete(listener);
}

function shownAgain(tool: Tool, item: string): void {
  for (const listener of [...shownListeners]) listener(tool, item);
}

// Each suite's own layout while it runs, so that the next waits for it.
const layingOut = new Map<string, Promise<void>>();

/**
 * Run a layout of `suite`'s, `owner`'s plugin's. One layout at a time: one asked while another runs, as a reset while
 * the suite is first shown, waits for it, then closes what that one opened and lays out afresh.
 */
function layOutBy(suite: string, owner: string, layOut: () => void | Promise<void>): void {
  const running = layingOut.get(suite);
  const done: Promise<void> = (running ?? Promise.resolve())
    .then(() => {
      if (store.get().suite !== suite) return;
      if (running !== undefined) workspace.closeAll();
      return layOut();
    })
    .catch((error: unknown) => console.warn(`the layout of ${suite} by ${owner} failed`, error))
    .finally(() => {
      if (layingOut.get(suite) === done) layingOut.delete(suite);
    });
  layingOut.set(suite, done);
}

/** The commands of the trees' other layouts, by id, each with what removes it. */
const layoutCommands = new Map<string, { suite: string; remove: () => void }>();

/**
 * Register a command per layout a tree offers, `<plugin>:lay-out-<id>`, and remove those of trees gone (WB-113). Each
 * applies while its suite is shown with a project open, asks first as *Reset layout* does, closes the suite's
 * views and runs the layout.
 */
function syncLayoutCommands(): void {
  const wanted = new Map<string, Command & { suite: string }>();
  for (const tree of treebox.all()) {
    for (const layout of tree.layouts ?? []) {
      const label = `Lay out as ${layout.label}`;
      wanted.set(`${tree.owner}:lay-out-${layout.id}`, {
        id: `${tree.owner}:lay-out-${layout.id}`,
        label,
        suite: tree.suite,
        enabled: () => hasProject() && store.get().suite === tree.suite,
        run: (args) =>
          store.askFirst({
            asked: args?.asked === true,
            title: `${label}?`,
            text: "Every view of this suite closes, and this layout's views open.",
            action: label,
            run: () => {
              workspace.closeAll();
              layOutBy(tree.suite, tree.owner, layout.layOut);
            },
          }),
      });
    }
  }
  for (const [id, held] of [...layoutCommands]) {
    if (!wanted.has(id)) {
      held.remove();
      layoutCommands.delete(id);
    }
  }
  for (const [id, { suite, ...command }] of wanted) {
    if (layoutCommands.has(id)) continue;
    layoutCommands.set(id, { suite, remove: commands.register(command, id.slice(0, id.indexOf(":"))) });
  }
}

/** The commands of the shown suite's other layouts, as the View menu lists them. */
export function layoutCommandsOf(suite: string): string[] {
  return [...layoutCommands].filter(([, held]) => held.suite === suite).map(([id]) => id);
}

/** The unfolded study's item of a kind: its model, or the study itself; null for none. */
function ofOpenStudy(kind: string): string | null {
  const { tree, study } = store.get();
  if (study === null) return null;
  if (kind === "study") return `study/${study}`;
  return tree?.studies.find((each) => each.name === study)?.models[kind]?.item ?? null;
}

/**
 * Lay out a suite's default views (WB-71): those its first tool opens for the item it is shown for, else the unfolded
 * study's of the suite's kind, else the project's open item, else its first; for a suite that edits no kind, its tree's own layout where it gives one, else those each tool
 * opens for none, in the tools' order. A kind no plugin registered is skipped. With no project open the view area shows the start instead.
 */
export function layOutDefault(suite: string): void {
  const project = store.get().project;
  if (project?.name == null) return;
  const kind = suitebox.kindOf(suite);
  if (kind !== undefined) {
    const [first] = toolbox.of(suite);
    const ofKind = (item: string | null): string | null => (item?.startsWith(`${kind}/`) ? item : null);
    const firstItem = project.items[kind]?.[0];
    const item =
      ofKind(aimed) ?? ofOpenStudy(kind) ?? ofKind(project.current) ?? (firstItem ? `${kind}/${firstItem.name}` : null);
    if (first !== undefined && item !== null) openViews(first, item);
    return;
  }
  // A suite whose tree lays out its own views does so in place of its tools' views for none.
  const laying = treebox.of(suite).find((tree) => tree.layOut !== undefined);
  if (laying?.layOut !== undefined) {
    layOutBy(suite, laying.owner, laying.layOut);
    return;
  }
  for (const tool of toolbox.of(suite)) {
    for (const view of tool.views?.(null) ?? []) {
      try {
        workspace.open(view.kind, Object.keys(view.subject).length > 0 ? view.subject : undefined);
      } catch (error) {
        console.warn(`the default view ${view.kind} of ${tool.id} did not open`, error);
      }
    }
  }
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
export function openRoute(): void {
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

const hasProject = (): boolean => store.get().project?.name != null;
const frame = setFrame;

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
  { id: "app:settings", label: "Settings", keys: ["Accel Alt S"], run: () => open("settings") },
  { id: "app:route", label: "Guided route", run: openRoute },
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
    label: "Clone a model…",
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
    label: "Clone a study…",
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
    run: (args) => frame(paneFrame("rail", args)),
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
  ...(["queue", "log", "problems", "changes"] as const).map(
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
      const own = ["queue", "log", "problems", "changes"].includes(tab);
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
      run: () => store.set({ suite: suite.id }),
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

/**
 * Delete a model, asked first whatever the setting *Ask before resetting or quitting* says; a model the project uses
 * is refused before the question, its refusal naming what uses it (WB-110). Its views close once it is deleted.
 */
export function deleteModel(item: string): Promise<void> {
  const [kind, name] = [item.slice(0, item.indexOf("/")), item.slice(item.indexOf("/") + 1)];
  return deleting("delete-model", { item }, item, () => ({
    title: `Delete the ${oneOf(kind)} ${name}?`,
    text: `Its file is removed from the project. Nothing in the project uses ${name}.`,
  }));
}

/**
 * Delete a study, asked as a model's deletion is; one whose run waits or runs is refused before the question. Its runs
 * stay on the disk until the settings' clean-up removes them, and the question says how many (WB-153).
 */
export function deleteStudy(study: string): Promise<void> {
  return deleting<{ runs: number; sweeps: number }>("delete-study", { study }, `study/${study}`, (kept) => ({
    title: `Delete the study ${study}?`,
    text: `Its file and its sweep's setup are removed. ${keptWords(kept)}`,
  }));
}

const keptWords = ({ runs, sweeps }: { runs: number; sweeps: number }): string => {
  const where = "in Settings › Runs and storage.";
  // A sweep whose points were all refused has a record and no run, and still holds the study's name.
  if (runs === 0 && sweeps > 0) return `It has no runs. Its sweep's record stays until you remove it ${where}`;
  if (runs === 0) return "It has no runs.";
  return runs === 1
    ? `Its run stays until you remove it ${where}`
    : `Its ${runs} runs stay until you remove them ${where}`;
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
    enabled: () => workspace.canSplit(),
    keys: ["Accel \\"],
    run: () => refuse(workspace.split("right"), "The active view is alone in its area."),
  },
  {
    id: "workspace:split-down",
    label: "Split down",
    enabled: () => workspace.canSplit(),
    run: () => refuse(workspace.split("down"), "The active view is alone in its area."),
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
    run: () => refuse(workspace.closeOthers(), "The active view is alone in its area."),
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
        text: "This suite's default views and pane sizes come back. Its other views close.",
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
export const shownChord = (chord: string): string => chord.replace(/\bAccel\b/g, MAC ? "⌘" : "Ctrl");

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
