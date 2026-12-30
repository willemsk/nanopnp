// Where the tab stands, and the way back (WB-133). A place is the suite shown, the study the tree unfolds, the item
// selected, the tool its form shows and the view in front. Each change of one of the first four, by whatever route,
// puts the place before it on a trail that *Back* walks, and so does a step between a view that shows no item, as the
// project map, and an item's, unless the two stand side by side; another tab of the same views is no place. The tab
// keeps its place and its trail for each project, so that a reload keeps them.

import { onMac } from "../platform/commands";
import { parseViewId } from "../platform/ids";
import { state } from "../platform/state";
import { suitebox } from "../platform/suites";
import { toolbox } from "../platform/tools";
import { isNode, treebox } from "../platform/trees";
import { workspace } from "../platform/workspace";
import { selectItem, shownTool } from "./selecting";
import { type Place, store } from "./store";

/** How many places the trail keeps. */
const TRAIL = 50;

/** The tab's storage of the places, under the frame's name, by the project's folder. */
const OWNER = "frame";

/** The tool that is a study's own row, and the one over its pair of models, a row of the study. */
export const OVERVIEW = "study:overview";
export const CHARGE_MAP = "meso:charge";

/** Whether the project holds an item, `<kind>/<name>`; a node of a suite's tree is not the project's to list. */
function holds(item: string): boolean {
  const slash = item.indexOf("/");
  const [kind, name] = [item.slice(0, slash), item.slice(slash + 1)];
  return store.get().project?.items[kind]?.some((each) => each.name === name) ?? false;
}

/** The studies that name an item, a study naming itself, in the project's order. */
const naming = (item: string): string[] =>
  (store.get().tree?.studies ?? [])
    .filter(
      ({ name, models }) => `study/${name}` === item || Object.values(models).some((model) => model.item === item),
    )
    .map(({ name }) => name);

/** The study to unfold for an item: the one unfolded where it names it, else the first that does; null for none. */
function studyFor(item: string | null): string | null {
  if (item === null) return null;
  if (item.startsWith("study/")) return item.slice("study/".length);
  const named = naming(item);
  const { study } = store.get();
  return study !== null && named.includes(study) ? study : (named[0] ?? null);
}

/** Whether a model of the library's kinds stands under no study of the tree. */
export function inNoStudy(item: string | null): item is string {
  if (item === null || isNode(item) || store.get().tree === null) return false;
  const kind = item.slice(0, item.indexOf("/"));
  return kind !== "study" && !kind.includes(":") && holds(item) && naming(item).length === 0;
}

// A selection of another study's item unfolds that study.
state.on("selection", () => {
  const study = studyFor(state.selection());
  if (study !== null && study !== store.get().study) store.set({ study });
});

let read: unknown = null;
// A tree read with the study unfolded gone, or the first read, unfolds the study of the selected item, else of the
// project's current one, else the first; a study the user folded stays folded.
store.subscribe(() => {
  const { tree, study, project } = store.get();
  if (tree === read) return;
  const first = read === null;
  read = tree;
  const listed = (name: string | null): boolean => tree?.studies.some((each) => each.name === name) ?? false;
  if (study === null ? !first : listed(study) || state.selection() === `study/${study}`) return;
  const chosen = [studyFor(state.selection()), studyFor(project?.current ?? null)].find(listed);
  store.set({ study: chosen ?? tree?.studies[0]?.name ?? null });
});

function placeNow(): Place {
  const { suite, study } = store.get();
  const item = state.selection();
  const tool = item === null ? null : (shownTool(item)?.id ?? null);
  return { suite, study, item, tool, view: workspace.activeView() };
}

/** The item a view shows; null where it shows none, as the project map. */
const itemOf = (view: string): string | null => parseViewId(view).subject.item ?? null;

/**
 * Whether one place shows an item's view and the other a view of none, the two not in sight together, as two of
 * Analysis' tiles are; a place with no view yet differs from neither.
 */
function apart({ view: a }: Place, { view: b }: Place): boolean {
  if (!a || !b || (itemOf(a) === null) === (itemOf(b) === null)) return false;
  const inSight = workspace.groups().map((group) => group.active);
  return !(inSight.includes(a) && inSight.includes(b));
}

const same = (a: Place, b: Place): boolean =>
  a.suite === b.suite && a.study === b.study && a.item === b.item && a.tool === b.tool && !apart(a, b);

/** Whether a place waits for its suite's own tree to select a node, as Analysis does a moment after it shows. */
const unsettled = ({ suite, item }: Place): boolean => treebox.of(suite).length > 0 && !isNode(item);

let last: Place | null = null;
let noted = false;

// One gesture sets the suite, the item and the tool one after the other: the place is read once it is done.
function note(): void {
  if (noted || last === null) return;
  noted = true;
  queueMicrotask(() => {
    noted = false;
    const now = placeNow();
    if (last === null) return;
    if (same(last, now)) {
      if (last.view === now.view) return;
      // The place left for another later is this one with the view then in front.
      last = now;
      keep();
      return;
    }
    const { trail, shown } = store.get();
    const settling = unsettled(last) && last.suite === now.suite && last.study === now.study;
    const patch = {
      ...(settling ? {} : { trail: [...trail, last].slice(-TRAIL) }),
      ...(now.item !== null && now.tool !== null && now.tool !== CHARGE_MAP && !isNode(now.item)
        ? { shown: { ...shown, [now.item]: now.tool } }
        : {}),
    };
    last = now;
    if (Object.keys(patch).length > 0) store.set(patch);
    keep();
  });
}

function keep(): void {
  const root = store.laidOut();
  if (root === null || last === null) return;
  const { trail, shown } = store.get();
  state.shared.set(OWNER, root, { ...last, trail, shown, mark: store.mark() });
}

/**
 * Take up what the plugins kept in this tab of the open project's folder, as a plot's hidden series, and drop it where an
 * earlier project stood there: they keep it by names that the two may share. It comes before the plugins load, which
 * read it as they do.
 */
export function takeValues(): void {
  const root = store.laidOut();
  state.openIn(root);
  const kept = root === null ? undefined : (state.shared.get(OWNER, root) as { mark?: string | null } | undefined);
  if (kept !== undefined && store.outlived(kept.mark)) state.forget();
}

/**
 * The place this tab kept for the project open, its suite and tool set at once where they are still listed; false
 * where it kept none, as a new tab, whose selection is then none of this project's.
 */
export function takeKept(): boolean {
  const root = store.laidOut();
  if (root === null) return false;
  const kept = state.shared.get(OWNER, root) as
    | (Place & { trail?: Place[]; shown?: Record<string, string>; mark?: string | null })
    | undefined;
  if (kept === undefined || store.outlived(kept.mark)) {
    state.select(null);
    return false;
  }
  const { suite, item, tool, study, trail = [], shown = {} } = kept;
  store.set({
    ...(suitebox.get(suite) === undefined ? {} : { suite }),
    tool: tool !== null && toolbox.get(tool) !== undefined ? tool : null,
    trail,
    shown,
  });
  state.select(item !== null && (isNode(item) || holds(item)) ? item : null);
  if (study === null || store.get().tree?.studies.some((each) => each.name === study)) store.set({ study });
  return true;
}

/** Start the trail at the place the page opened on. */
export function trackPlaces(): void {
  last = placeNow();
  keep();
  store.subscribe(note);
  state.on("selection", note);
  toolbox.on(note);
  workspace.onProperties(note);
  // Alt+Left where *Back* does not take it, in a box typed in or with no place left: the browser would leave the page,
  // but on macOS, where the chord moves a text box's caret.
  window.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft" && event.altKey && !event.ctrlKey && !event.shiftKey && !event.metaKey && !onMac())
      event.preventDefault();
  });
}

/** Bring a place's view to the front of its suite: one of the place's own item while it is open, or one of none. */
function bringForward({ item, view }: Place): void {
  if (!view || view === workspace.activeView()) return;
  const { kind, subject } = parseViewId(view);
  const shown = subject.item ?? null;
  const open = workspace.groups().some((group) => group.views.includes(view));
  if (shown !== null && (shown !== item || !open)) return;
  try {
    workspace.open(kind, subject);
  } catch (error) {
    console.warn(`the view ${kind} did not open`, error);
  }
}

/** Return to the place before this one with its view in front, passing over a place whose item is gone. */
export function goBack(): void {
  const trail = [...store.get().trail];
  const now = placeNow();
  let place = trail.pop();
  while (
    place !== undefined &&
    (same(place, now) || (place.item !== null && !isNode(place.item) && !holds(place.item)))
  )
    place = trail.pop();
  if (place === undefined) {
    store.set({ trail });
    return;
  }
  const { suite, study, item, tool } = place;
  if (suitebox.get(suite) !== undefined) store.set({ suite });
  if (item === null || (treebox.of(suite).length > 0 && !isNode(item))) {
    store.set({ tool });
    state.select(item);
  } else selectItem(item, tool);
  bringForward(place);
  // Showing the suite may have selected another study's item on the way.
  store.set({ study, trail });
  last = placeNow();
  keep();
}
