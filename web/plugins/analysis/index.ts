// The workbench's own plugin `analysis`: the Analysis suite's tree of results in place of the project's items, and
// its tools, each served (WB-54). The plugin's Python side reads the tree, builds each node's form, takes each value
// and serves each plot group's scene; this module registers the tree, the tools and the views each node opens.
//
// The design round's three layouts (D3) are picked by the page's query `layout`: `b`, Wireframe B, the default, lays
// out no view of its own; `tiles` narrows the tree, folds the properties and lays out four areas, a map, a line, the
// global plot and the quantities; `bar` docks Data's runs in the view `analysis:pick` above a map and a line.

import type { Plugin, ViewRef, WorkbenchApi } from "../../src/workbench-api";
import { mountPick } from "./pick";

const NAME = "analysis";

/** The topics on which the tree, the forms and the views read again: a write of the results, a run ended. */
const TOPICS = [`${NAME}:results`, "frame:queue"];

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

/** The view a plot group opens, by its kind: the read that gives its scene and the view kind that draws it. */
const GROUP_VIEWS: Record<string, { kind: string; read: string; title: string }> = {
  map: { kind: "views:map", read: "map", title: "Map" },
  line: { kind: "views:plot", read: "line", title: "Line" },
  global: { kind: "views:plot", read: "global", title: "Plot" },
};

/** Each node's name as the tree's last read gave it, by id: a group's view is titled as its row is named. */
const named = new Map<string, string>();

/** Hold each node's name from a read of the tree. */
function remember(tree: ReadTree): void {
  const walk = (nodes: ReadNode[]): void => {
    for (const node of nodes) {
      named.set(node.id, node.label);
      walk(node.nodes ?? []);
    }
  };
  for (const branch of tree.branches) walk(branch.nodes);
}

/** The views a node opens: a plot group's, `analysis/groups:<kind>/<id>`, its one view; another node none. */
function views(noun: string, item: string | null): ViewRef[] {
  if (noun !== "group" || item === null) return [];
  const key = item.slice(item.indexOf(":") + 1);
  const at = key.indexOf("/");
  const view = GROUP_VIEWS[key.slice(0, at)];
  if (at < 0 || view === undefined) return [];
  const group = key.slice(at + 1);
  const title = named.get(item) ?? `${view.title}, ${group}`;
  return [{ kind: view.kind, subject: { source: `${NAME}/${view.read}`, item, group, title } }];
}

/** The view kind of Data's bar, the layout `bar`'s. */
const PICK = `${NAME}:pick`;

/** The rail's width the layout `tiles` asks for: below the pane's least, which holds it there. */
const NARROWEST_PX = 0;

/** The height Data's bar is shrunk to, in CSS pixels, and how many steps of the dock's separator that may take. */
const BAR_PX = 112;
const BAR_STEPS = 12;

type Layout = "b" | "tiles" | "bar";

/** A node as the tree's read gives it, as far as the plugin reads it. */
interface ReadNode {
  id: string;
  label: string;
  nodes?: ReadNode[];
}

/** The tree as its read gives it, as far as the plugin reads it: each branch's nodes. */
interface ReadTree {
  branches: { id: string; nodes: ReadNode[] }[];
}

const nextFrame = (): Promise<void> => new Promise((resolve) => requestAnimationFrame(() => resolve()));

/**
 * Lay out Analysis's views as `layout` arranges them, over the plot groups the tree lists: a kind's group of the
 * defaults' id where it holds one, else its first. A group it lacks leaves its area out.
 */
async function layOut(workbench: WorkbenchApi, layout: Layout): Promise<void> {
  const tree = await workbench.server.read<ReadTree>("tree");
  remember(tree);
  const groups = tree.branches.find((branch) => branch.id === "groups")?.nodes.map((node) => node.id) ?? [];
  const head = `${NAME}/groups:`;
  const groupView = (kind: string, id: string): ViewRef | null => {
    const found =
      groups.find((each) => each === `${head}${kind}/${id}`) ??
      groups.find((each) => each.startsWith(`${head}${kind}/`));
    return found === undefined ? null : (views("group", found)[0] ?? null);
  };
  const open = (view: ViewRef): void => workbench.views.open(view.kind, view.subject);
  const execute = (id: string, args?: Record<string, unknown>): Promise<unknown> =>
    workbench.commands.execute(id, args);
  const map = groupView("map", "potential");
  const line = groupView("line", "axial");
  if (layout === "tiles") {
    await execute("app:toggle-rail", { folded: false, px: NARROWEST_PX });
    await execute("app:toggle-properties", { folded: true });
    const values: ViewRef = { kind: "views:table", subject: { source: `${NAME}/values`, title: "Quantities" } };
    // Four areas, two by two: the first two side by side, the third under the first and the fourth under the second.
    const [first, second, third, fourth] = [map, line, values, groupView("global", "current-bias")].filter(
      (view): view is ViewRef => view !== null,
    );
    open(first);
    if (second !== undefined) {
      open(second);
      await execute("workspace:split-right");
    }
    if (third !== undefined) {
      open(first);
      open(third);
      await execute("workspace:split-down");
    }
    if (fourth !== undefined && second !== undefined) {
      open(second);
      open(fourth);
      await execute("workspace:split-down");
    }
    open(first);
    return;
  }
  // `bar`: Data's runs above a map and a line side by side.
  const bar: ViewRef = { kind: PICK, subject: { title: "Data" } };
  open(bar);
  const below = [map, line].filter((view): view is ViewRef => view !== null);
  if (below.length === 0) return;
  open(below[0]);
  await execute("workspace:split-down");
  if (below[1] !== undefined) {
    open(below[1]);
    await execute("workspace:split-right");
  }
  open(bar);
  for (let step = 0; step < BAR_STEPS; step += 1) {
    await nextFrame();
    const shown = document.querySelector<HTMLElement>(".np-analysis-pick");
    if (shown === null || shown.getBoundingClientRect().height <= BAR_PX) break;
    await execute("workspace:shrink-area");
  }
  open(below[0]);
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
    const query = new URLSearchParams(location.search);
    const asked = query.get("layout");
    const layout: Layout = asked === "tiles" || asked === "bar" ? asked : "b";
    workbench.trees.register({
      suite: NAME,
      read: "tree",
      write: "act",
      topics: TOPICS,
      layOut: layout === "b" ? undefined : () => layOut(workbench, layout),
    });
    workbench.views.register({
      kind: PICK,
      title: (context) => context.subject.title ?? "Data",
      mount: (element, context) => mountPick(element, context, workbench),
    });
    // The names of the tree's nodes title their views: read once a project is open, and again on each of the
    // tree's topics.
    const reread = async (): Promise<void> => {
      const project = await workbench.server.read<{ root: string | null }>("frame/project");
      if (project.root) remember(await workbench.server.read<ReadTree>("tree"));
    };
    const quietly = (): void => void reread().catch(() => undefined);
    for (const topic of [...TOPICS, "frame:project"]) workbench.server.on(topic, quietly);
    quietly();
    const listed = await workbench.server.read<Listed[]>("tools");
    for (const tool of listed) {
      const noun = tool.id.slice(NAME.length + 1);
      workbench.tools.register({
        id: tool.id,
        suite: NAME,
        title: tool.title,
        paths: tool.paths,
        topics: tool.topics,
        served: { read: `${NAME}/pane`, write: `${NAME}/set` },
        views: (item) => views(noun, item),
      });
    }
    // The page's query names how Data lists its runs, by kind or under each study, for the design round.
    const grouping = query.get("grouping");
    if (grouping === "kind" || grouping === "study") {
      const project = await workbench.server.read<{ root: string | null }>("frame/project");
      if (project.root) await workbench.server.write("arrange", { root: project.root, grouping });
    }
  },
};

export default plugin;
