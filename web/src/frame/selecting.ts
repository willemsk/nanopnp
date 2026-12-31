// The item and the tool selected: the suite an item is shown in, the tool its form shows, the views a selection opens,
// and a field or an action brought into sight and focused.

import { useSyncExternalStore } from "react";
import { viewId } from "../platform/ids";
import { isStacked } from "../platform/narrow";
import { server } from "../platform/server";
import { state } from "../platform/state";
import { suitebox } from "../platform/suites";
import { toolbox } from "../platform/tools";
import { isNode, treebox } from "../platform/trees";
import { workspace } from "../platform/workspace";
import type { Tool, ViewRef } from "../workbench-api";
import { firstTool } from "./RowStates";
import { folds, setFrame, store } from "./store";

/** Draw again as the suites or the kinds change, as a refused plugin takes its own away. */
export function useSuites(): void {
  useSyncExternalStore(suitebox.on, suitebox.version);
}

/** The suite an item of `kind` is shown in: the shown suite where its tools edit the kind, else the kind's own. */
function suiteOfKind(kind: string): string {
  const suite = store.get().suite;
  return suitebox.kindOf(suite) === kind ? suite : (suitebox.homeOf(kind) ?? kind);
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
const BESIDE_MIN_PX = 640;

/**
 * Open each view a tool names for an item that is not open, then bring its first forward; false where it names none.
 * Where the dock held one area or none and the view area is `BESIDE_MIN_PX` wide or more, each view after the first
 * named `beside` and newly opened stands in an area of its own, split from the first view's: the second to the right
 * over the full height, a third under the first. In a narrower view area, or where the frame stands in one column, each
 * opens as a tab of the one area. A view
 * named `beside: "tab"` opens as a tab of the area of the view named before it.
 */
export function openViews(tool: Tool, item: string | null): boolean {
  const views = tool.views?.(item) ?? [];
  if (views.length === 0) return false;
  const open = new Set(workspace.groups().flatMap((group) => group.views));
  // Views beside one another need room: in a narrow view area, and in a frame of one column, each opens as a tab.
  const single = workspace.groups().length <= 1 && workspace.width() >= BESIDE_MIN_PX && !workspace.stacked();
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

/** Fold the tree to its head after a row picked in it, where the frame stands in one column and the form is under it. */
export function foldTree(): void {
  if (isStacked()) store.set({ treeFolded: true });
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
export async function focusField(path: string, tool?: string, item?: string): Promise<boolean> {
  const [pane, named] = ['[data-region="properties"]', CSS.escape(path)];
  const inView = `[data-region="views"] [data-control="${named}"][data-item="${CSS.escape(item ?? "")}"]`;
  const row = tool === undefined ? null : `${pane} [data-tool="${CSS.escape(tool)}"] [data-row="${named}"]`;
  const find = (): HTMLElement | null =>
    document.querySelector<HTMLElement>(`${pane} [data-field="${named}"]`) ??
    (row === null ? null : document.querySelector<HTMLElement>(row)) ??
    [...document.querySelectorAll<HTMLElement>(inView)].find((each) => each.offsetParent !== null) ??
    null;
  const until = performance.now() + FIELD_WAIT_MS;
  // In a pane that is only just unfolded, the field takes no focus until the pane is drawn.
  const from = document.activeElement;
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
        const at = document.activeElement;
        const lost = !now.contains(at) && (at === document.body || at === from);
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
export function showProperties(): void {
  if (folds(store.get().frame).properties) frame({ properties_folded: false, focus: false });
}

/** Focus the main action of a tool's form once the pane's footer draws it, as an empty view's button leads there. */
export async function focusAction(tool: string): Promise<void> {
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
export let aimed: string | null = null;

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

export const hasProject = (): boolean => store.get().project?.name != null;
export const frame = setFrame;
