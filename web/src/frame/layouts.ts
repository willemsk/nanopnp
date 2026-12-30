// The dock's layouts: a suite's default views (WB-71), and the other layouts that a suite's tree offers, each a command
// (WB-113).

import { commands } from "../platform/commands";
import { suitebox } from "../platform/suites";
import { toolbox } from "../platform/tools";
import { treebox } from "../platform/trees";
import { workspace } from "../platform/workspace";
import type { Command, TreeLayout } from "../workbench-api";
import { aimed, hasProject, openViews } from "./selecting";
import { store } from "./store";

// Each suite's own layout while it runs, so that the next waits for it.
const layingOut = new Map<string, Promise<void>>();

/**
 * Run a layout of `suite`'s, `owner`'s plugin's, which arranges its views as in a wide window. One layout at a time: one
 * asked while another runs, as a reset while the suite is first shown, waits for it, then closes what that one opened
 * and lays out afresh.
 */
function layOutBy(suite: string, owner: string, layOut: TreeLayout["layOut"]): void {
  const shown = (): boolean => store.get().suite === suite;
  const running = layingOut.get(suite);
  const done: Promise<void> = (running ?? Promise.resolve())
    .then(() => {
      if (!shown()) return;
      if (running !== undefined) workspace.closeAll();
      return workspace.layingOut(() => layOut(shown));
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
export function syncLayoutCommands(): void {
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
