// The workbench's own plugin `analysis`: the Analysis suite's tree of results in place of the project's items, and
// its tools, each served (WB-54). The plugin's Python side reads the tree, builds each node's form, takes each value
// and serves each plot group's scene; this module registers the tree, the tools and the views each node opens.
//
// Analysis opens with layout B (WB-113): a node of the tree opens its views, and the suite lays out no view of its own.
// Layout tiles, one command away as *Lay out as tiles*, narrows the tree, folds the properties and lays out four
// areas two by two: a map, a line, the quantities and the plot against the bias.
//
// While Analysis is shown, the bottom panel lists its *Probes*, *Quantities* and *Cut values* after the frame's tabs.
//
// The command `analysis:show-run`, which a queue line's *Result* and Study's *Show result* run, shows Analysis with a
// run's folder as the shown run (WB-61).

import type { Plugin, ViewRef, WorkbenchApi } from "../../src/workbench-api";

const NAME = "analysis";

/** The topics on which the tree, the forms and the views read again: a write of the results, a run ended. */
const TOPICS = [`${NAME}:results`, "frame:queue"];

/** The bottom panel's tabs (WB-59): each one's noun, title and read. */
const BOTTOM_TABS: [string, string, string][] = [
  ["probes", "Probes", "probes"],
  ["quantities", "Quantities", "quantities"],
  ["cut-values", "Cut values", "cuts"],
];

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

/**
 * The views a plot group opens, by how it is drawn: each view's read and kind. A map over two runs compared is drawn
 * as its group's view says, side by side as two maps on one bar, linked; a map over a revolution in 3D.
 */
const GROUP_VIEWS: Record<string, { kind: string; read: string; side?: string }[]> = {
  map: [{ kind: "views:map", read: "map" }],
  mirrored: [{ kind: "views:map", read: "pair" }],
  side_by_side: [
    { kind: "views:map", read: "pair", side: "first" },
    { kind: "views:map", read: "pair", side: "second" },
  ],
  difference: [{ kind: "views:map", read: "difference" }],
  revolved: [{ kind: "views:revolved", read: "revolved" }],
  line: [{ kind: "views:plot", read: "line" }],
  point: [{ kind: "views:plot", read: "point" }],
  global: [{ kind: "views:plot", read: "global" }],
  section: [{ kind: "views:plot", read: "section" }],
};

/** Each node's name as the tree's last read gave it, by id: a group's view is titled as its row is named. */
const named = new Map<string, string>();

/** How each plot group is drawn as the tree's last read gave it, by its node's id. */
const drawn = new Map<string, string>();

/** Hold each node's name, and each group's drawing, from a read of the tree. */
function remember(tree: ReadTree): void {
  const walk = (nodes: ReadNode[]): void => {
    for (const node of nodes) {
      named.set(node.id, node.label);
      if (node.draws !== undefined) drawn.set(node.id, node.draws);
      walk(node.nodes ?? []);
    }
  };
  for (const branch of tree.branches) walk(branch.nodes);
}

/** The views a node opens: a plot group's, `analysis/groups:<kind>/<id>`, by how it is drawn; another node none. */
function views(noun: string, item: string | null): ViewRef[] {
  if (noun !== "group" || item === null) return [];
  const key = item.slice(item.indexOf(":") + 1);
  const at = key.indexOf("/");
  if (at < 0) return [];
  const opened = GROUP_VIEWS[drawn.get(item) ?? key.slice(0, at)];
  if (opened === undefined) return [];
  const group = key.slice(at + 1);
  const title = named.get(item) ?? group;
  return opened.map((view, index): ViewRef => {
    const subject: Record<string, string> = { source: `${NAME}/${view.read}`, item, group, title };
    if (view.side === undefined) return { kind: view.kind, subject };
    // Side by side: each run's map on the one bar, the two linked so that they share the view last moved.
    const ref: ViewRef = {
      kind: view.kind,
      subject: { ...subject, side: view.side, title: `${title}, ${view.side} run`, linked: "yes" },
    };
    return index === 0 ? ref : { ...ref, beside: "right" };
  });
}

/** The rail's width layout tiles asks for: below the pane's least, which holds it there. */
const NARROWEST_PX = 0;

/** A node as the tree's read gives it, as far as the plugin reads it. */
interface ReadNode {
  id: string;
  label: string;
  /** How a plot group is drawn: a key of `GROUP_VIEWS`. */
  draws?: string;
  nodes?: ReadNode[];
}

/** The tree as its read gives it, as far as the plugin reads it: each branch's nodes. */
interface ReadTree {
  branches: { id: string; nodes: ReadNode[] }[];
}

/**
 * Lay out Analysis's views as tiles, over the plot groups the tree lists: a kind's group of the defaults' id where it
 * holds one, else its first. A group it lacks leaves its area out.
 */
async function layOutTiles(workbench: WorkbenchApi): Promise<void> {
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
  await execute("app:toggle-rail", { folded: false, px: NARROWEST_PX });
  await execute("app:toggle-properties", { folded: true });
  const values: ViewRef = { kind: "views:table", subject: { source: `${NAME}/quantities`, title: "Quantities" } };
  // Four areas, two by two: the first two side by side, the third under the first and the fourth under the second.
  const [first, second, third, fourth] = [
    groupView("map", "potential"),
    groupView("line", "axial"),
    values,
    groupView("global", "current-bias"),
  ].filter((view): view is ViewRef => view !== null);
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
}

/**
 * Show Analysis with the run of folder `run` as the shown run: the suite shown, its tree read, which writes the
 * defaults where they are unwritten, then the shown run written and its node selected.
 */
async function showRun(workbench: WorkbenchApi, run: string): Promise<void> {
  await workbench.commands.execute("app:suite-analysis");
  const project = await workbench.server.read<{ root: string | null }>("frame/project");
  if (!project.root) throw new Error("No project is open. Open or create one first.");
  remember(await workbench.server.read<ReadTree>("tree"));
  const answer = await workbench.server.write<{ select?: string } | null>("show", { root: project.root, run });
  if (typeof answer?.select === "string") await workbench.commands.execute("app:show-item", { item: answer.select });
}

/** Save `bytes` as a file the browser downloads under `name`, as a link to it clicked. */
function saveFile(bytes: Uint8Array, name: string): void {
  const address = URL.createObjectURL(new Blob([bytes.slice()]));
  const link = document.createElement("a");
  link.href = address;
  link.download = name;
  link.hidden = true;
  document.body.append(link);
  link.click();
  link.remove();
  // The download has read the address once the click's task is done.
  window.setTimeout(() => URL.revokeObjectURL(address), 0);
}

/**
 * Save a plot group's figure or data: the read `export` draws it on the server, by the plotting library as the
 * group's *Export* says, and answers the file's bytes and name, which the browser saves.
 */
async function saveGroup(workbench: WorkbenchApi, group: string, kind: string): Promise<void> {
  const found = await workbench.server.arrays("export", { group, kind });
  const file = found.arrays.file;
  if (file === undefined || !(file.values instanceof Uint8Array)) throw new Error("The saved file came back empty.");
  saveFile(file.values, typeof found.head.name === "string" ? found.head.name : group);
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
    workbench.commands.register({
      id: `${NAME}:save`,
      label: "Save a plot group's figure or data",
      hidden: true,
      run: (args) => {
        const group = typeof args?.group === "string" ? args.group : "";
        if (group === "") throw new Error("analysis:save takes a plot group");
        return saveGroup(workbench, group, args?.kind === "data" ? "data" : "figure");
      },
    });
    workbench.commands.register({
      id: `${NAME}:show-run`,
      label: "Show a run in Analysis",
      hidden: true,
      run: (args) => {
        const run = typeof args?.run === "string" ? args.run : "";
        if (run === "") throw new Error("analysis:show-run takes a run's folder");
        return showRun(workbench, run);
      },
    });
    // The bottom panel's tables while Analysis is shown, each the views' own table of a read of the shown run.
    for (const [noun, title, read] of BOTTOM_TABS) {
      workbench.bottom.register({
        id: `${NAME}:${noun}`,
        title,
        suite: NAME,
        view: { kind: "views:table", subject: { source: `${NAME}/${read}`, title } },
      });
    }
    workbench.trees.register({
      suite: NAME,
      read: "tree",
      write: "act",
      topics: TOPICS,
      layouts: [{ id: "tiles", label: "tiles", layOut: () => layOutTiles(workbench) }],
    });
    // The names of the tree's nodes title their views: read once a project is open, and again on each of the
    // tree's topics. A selected group whose drawing a read finds changed, as two runs chosen drawn mirrored, has its
    // views shown again: the new drawing's open and the last one's close.
    const reread = async (): Promise<void> => {
      const project = await workbench.server.read<{ root: string | null }>("frame/project");
      if (!project.root) return;
      const tree = await workbench.server.read<ReadTree>("tree");
      const selected = workbench.state.selection();
      const before = selected === null ? undefined : drawn.get(selected);
      remember(tree);
      if (selected !== null && before !== undefined && drawn.get(selected) !== before) {
        await workbench.commands.execute("app:reopen-views", { item: selected });
      }
    };
    const quietly = (): void => void reread().catch(() => undefined);
    for (const topic of [...TOPICS, "frame:project"]) workbench.server.on(topic, quietly);
    quietly();
    // A group a write made and selected at once, as *Turn it in 3D* does, is asked for its views before the tree's
    // read names it, and so before its drawing is known: its views open once the read names it, where it is still
    // selected.
    const openOnceNamed = async (item: string): Promise<void> => {
      remember(await workbench.server.read<ReadTree>("tree"));
      if (named.has(item) && workbench.state.selection() === item) {
        await workbench.commands.execute("app:show-tool", { item, tool: `${NAME}:group` });
      }
    };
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
        views: (item) => {
          if (noun === "group" && item !== null && !named.has(item)) {
            void openOnceNamed(item).catch(() => undefined);
            return [];
          }
          return views(noun, item);
        },
      });
    }
  },
};

export default plugin;
