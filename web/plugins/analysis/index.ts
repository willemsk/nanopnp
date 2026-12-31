// The workbench's own plugin `analysis`: the Analysis suite's tree of results in place of the project's items, and
// its tools, each served (WB-54). The plugin's Python side reads the tree, builds each node's form, takes each value
// and serves each plot group's scene; this module registers the tree, the tools and the views each node opens.
//
// Analysis opens with layout B (WB-113): a node of the tree opens its views, and the suite opens on the plot group
// selected, else on its first.
// Layout tiles, one command away as *Lay out as tiles*, narrows the tree, folds the properties and lays out four
// areas two by two: a map, a line, the quantities and the plot against the bias.
//
// While Analysis is shown, the bottom panel lists its *Probes*, *Quantities* and *Cut values* after the frame's tabs.
//
// The command `analysis:show-run`, which a queue line's *Result* and Study's *Show result* run, shows Analysis with a
// run's folder as the shown run (WB-61). `analysis:compare-runs`, which the assistant's line of a comparison runs, shows
// it with the numbers of two runs side by side.
//
// A plot group as Python (WB-121, WB-122): `analysis:copy-python` puts the group's script on the clipboard and
// `analysis:open-notebook` opens its notebook in Marimo, in a tab of its own. Each takes the group its form's action
// names, or else the plot in front's.

import type { Plugin, ViewRef, WorkbenchApi } from "../../src/workbench-api";

const NAME = "analysis";

/** The topics on which the tree, the forms and the views read again: a write of the results, a run ended, a run that came
 * to be out of date. */
const TOPICS = [`${NAME}:results`, "frame:queue", "study:stale"];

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

/** How each node with views is drawn as the tree's last read gave it, by its id: a plot group, or two runs compared. */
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

/**
 * The views a node opens: a plot group's, `analysis/groups:<kind>/<id>`, by how it is drawn; the table of the numbers
 * of two runs compared, `analysis/data:<id>`; another node none.
 */
function views(noun: string, item: string | null): ViewRef[] {
  if (item === null) return [];
  const key = item.slice(item.indexOf(":") + 1);
  if (noun === "data" && drawn.get(item) === "numbers") {
    const title = `Numbers, ${named.get(item) ?? key}`;
    return [{ kind: "views:table", subject: { source: `${NAME}/numbers`, item, data: key, title } }];
  }
  if (noun !== "group") return [];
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
  /** How a plot group is drawn, a key of `GROUP_VIEWS`; `numbers` for two runs compared. */
  draws?: string;
  nodes?: ReadNode[];
}

/** The tree as its read gives it, as far as the plugin reads it: each branch's nodes. */
interface ReadTree {
  branches: { id: string; nodes: ReadNode[] }[];
}

/** The plot groups the tree lists, by their nodes' ids. */
const groupsOf = (tree: ReadTree): string[] =>
  tree.branches.find((branch) => branch.id === "groups")?.nodes.map((node) => node.id) ?? [];

/**
 * Open Analysis on the plot group selected, else on its first, with its form (WB-71, WB-113). Another node of the tree
 * selected, as the run that *Show result* leads to, keeps its form, and the first group's views open beside it. A user
 * who has gone to another suite before the tree is read stays there.
 */
async function layOut(workbench: WorkbenchApi, shown: () => boolean): Promise<void> {
  const project = await workbench.server.read<{ root: string | null }>("frame/project");
  if (!project.root) return;
  const tree = await workbench.server.read<ReadTree>("tree");
  remember(tree);
  if (!shown()) return;
  const groups = groupsOf(tree);
  const selected = workbench.state.selection();
  const [first] = groups;
  if (first === undefined) return;
  if (selected?.startsWith(`${NAME}/`) && !groups.includes(selected)) {
    for (const view of views("group", first)) workbench.views.open(view.kind, view.subject);
    // A view opened selects its own node: the one selected before it is selected again.
    await workbench.commands.execute("app:show-item", { item: selected });
    return;
  }
  const item = selected !== null && groups.includes(selected) ? selected : first;
  await workbench.commands.execute("app:show-item", { item });
}

/**
 * Lay out Analysis's views as tiles, over the plot groups the tree lists: a kind's group of the defaults' id where it
 * holds one, else its first. A group it lacks leaves its area out. A user who has gone to another suite before the tree is
 * read stays there, and Analysis opens nothing in it.
 */
async function layOutTiles(workbench: WorkbenchApi, shown: () => boolean): Promise<void> {
  const tree = await workbench.server.read<ReadTree>("tree");
  remember(tree);
  if (!shown()) return;
  const groups = groupsOf(tree);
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
 * Show Analysis with what a write of runs, named by their folders, selects: the suite shown, its tree read, which
 * writes the defaults where they are unwritten, then the write and its node selected. `show` makes a run the shown one,
 * and `compare-runs` adds the comparison of two where the results hold none.
 */
async function showWritten(workbench: WorkbenchApi, write: string, runs: Record<string, string>): Promise<void> {
  await workbench.commands.execute("app:suite-analysis");
  const project = await workbench.server.read<{ root: string | null }>("frame/project");
  if (!project.root) throw new Error("No project is open. Open or create one first.");
  remember(await workbench.server.read<ReadTree>("tree"));
  const answer = await workbench.server.write<{ select?: string } | null>(write, { root: project.root, ...runs });
  // A node that the write made says in the tree alone what it draws, which opens its views.
  remember(await workbench.server.read<ReadTree>("tree"));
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
  if (file === undefined || !(file.values instanceof Uint8Array)) throw new Error("The exported file is empty.");
  saveFile(file.values, typeof found.head.name === "string" ? found.head.name : group);
}

/** The words said where the browser refuses the page the clipboard, as the views' copy says them. */
const NOT_COPIED = "The browser blocked copying. Select the text and copy it yourself.";

/** A plot group's script as the read `python` answers it, and the name its row has. */
interface Python {
  script: string;
  name: string;
}

/** The group a command names, else the group of the view in front where it is a plot of Analysis. */
function groupOf(workbench: WorkbenchApi, args: Record<string, unknown> | undefined): string {
  if (typeof args?.group === "string" && args.group !== "") return args.group;
  const view = workbench.views.active();
  const group = view?.subject.source?.startsWith(`${NAME}/`) ? view.subject.group : undefined;
  if (group === undefined || group === "") throw new Error("No Analysis plot is active. Select one first.");
  return group;
}

/**
 * Copy a plot group's script: the clipboard is asked for at the click, with the read's text to come, so that a browser
 * that allows a copy only during the click allows this one; where it refuses that, the text is copied once read.
 */
async function copyPython(workbench: WorkbenchApi, group: string): Promise<void> {
  const read = workbench.server.read<Python>("python", { group });
  let asked: Promise<void>;
  try {
    const text = read.then((found) => new Blob([found.script], { type: "text/plain" }));
    asked = navigator.clipboard.write([new ClipboardItem({ "text/plain": text })]);
  } catch (error) {
    asked = Promise.reject(error instanceof Error ? error : new Error(String(error)));
  }
  // A refused read is said as itself, not as a copy refused.
  asked.catch(() => undefined);
  const found = await read;
  try {
    await asked;
  } catch {
    // A page served without a secure context has no clipboard: the throw is caught as a refusal.
    try {
      await navigator.clipboard.writeText(found.script);
    } catch {
      throw new Error(NOT_COPIED);
    }
  }
  workbench.notify(`Copied the Python code of ${found.name}.`);
}

/** How long the page waits for a notebook's server before it says that Marimo did not start, in milliseconds. */
const NOTEBOOK_WAIT_MS = 40_000;

/** What `openNotebook` waits on: the server's word that a start ended, and the end of its patience. */
interface Wait {
  /** How often either came. */
  count: number;
  over: boolean;
  next(): Promise<void>;
  end(): void;
}

function notebookWait(workbench: WorkbenchApi): Wait {
  let wake = (): void => undefined;
  const come = (): void => {
    wait.count += 1;
    wake();
  };
  const deaf = workbench.server.on(`${NAME}:notebook`, come);
  const timer = window.setTimeout(() => {
    wait.over = true;
    come();
  }, NOTEBOOK_WAIT_MS);
  const wait: Wait = {
    count: 0,
    over: false,
    next: () =>
      new Promise((resolve) => {
        wake = resolve;
      }),
    end: () => {
      deaf();
      window.clearTimeout(timer);
    },
  };
  return wait;
}

/** The address of a notebook written, once its server stands: read again each time the server says that a start ended. */
async function notebookAddress(workbench: WorkbenchApi, root: string, file: string, wait: Wait): Promise<string> {
  for (;;) {
    const { count, over } = wait;
    const found = await workbench.server.read<{ address: string | null; refused: string | null }>("notebook_address", {
      root,
      file,
    });
    if (found.address !== null) return found.address;
    if (found.refused !== null) throw new Error(found.refused);
    // The last read finds a server whose event was lost.
    if (over) {
      const waited = NOTEBOOK_WAIT_MS / 1000;
      throw new Error(`Marimo did not start within ${waited} s. Run \`marimo edit\` in a terminal to see why.`);
    }
    // One heard as the read was in flight is not waited for.
    if (wait.count === count) await wait.next();
  }
}

/**
 * Open a plot group's notebook in Marimo: a blank tab opened at the click, as a browser allows a tab only then, the
 * notebook written, then the tab sent to its address once its server stands, with no way back to this page. A refusal
 * closes the tab; a tab the browser blocked is said in a notice, the notebook written all the same.
 */
async function openNotebook(workbench: WorkbenchApi, group: string): Promise<void> {
  const tab = window.open("about:blank", "_blank");
  // Heard from before the write, which may answer after the server stands.
  const wait = notebookWait(workbench);
  try {
    const { root } = await workbench.server.read<{ root: string | null }>("frame/project");
    if (!root) throw new Error("No project is open. Open or create one first.");
    const { file } = await workbench.server.write<{ file: string }>("notebook", { root, group });
    if (tab === null || tab.closed) {
      workbench.notify(
        `${file} is saved, but the browser blocked its tab. Allow pop-ups for this page and open it again.`,
      );
      return;
    }
    const address = await notebookAddress(workbench, root, file, wait);
    if (tab.closed) {
      workbench.notify(`The notebook's tab was closed before Marimo started. ${file} is saved. Open it again.`);
      return;
    }
    // Marimo's page is another program's: it is given no handle on this one.
    tab.opener = null;
    tab.location.href = address;
  } catch (error) {
    tab?.close();
    throw error;
  } finally {
    wait.end();
  }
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
      id: `${NAME}:copy-python`,
      label: "Copy Python",
      run: (args) => copyPython(workbench, groupOf(workbench, args)),
    });
    workbench.commands.register({
      id: `${NAME}:open-notebook`,
      label: "Open in Marimo",
      run: (args) => openNotebook(workbench, groupOf(workbench, args)),
    });
    workbench.commands.register({
      id: `${NAME}:show-run`,
      label: "Show a run in Analysis",
      hidden: true,
      run: (args) => {
        const run = typeof args?.run === "string" ? args.run : "";
        if (run === "") throw new Error("analysis:show-run takes a run's folder");
        return showWritten(workbench, "show", { run });
      },
    });
    workbench.commands.register({
      id: `${NAME}:compare-runs`,
      label: "Compare two runs",
      hidden: true,
      run: (args) => {
        const [first, second] = [args?.first, args?.second];
        if (typeof first !== "string" || typeof second !== "string")
          throw new Error("analysis:compare-runs takes the folders of two runs, first and second");
        return showWritten(workbench, "compare-runs", { first, second });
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
      layOut: (shown) => layOut(workbench, shown),
      layouts: [{ id: "tiles", label: "tiles", layOut: (shown) => layOutTiles(workbench, shown) }],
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
    // A group, or two runs compared, that a write made and selected at once, as *Turn in 3D* does, is asked for its
    // views before the tree's read names it, and so before its drawing is known: its views open once the read names it,
    // where it is still selected.
    const openOnceNamed = async (noun: string, item: string): Promise<void> => {
      remember(await workbench.server.read<ReadTree>("tree"));
      if (drawn.has(item) && workbench.state.selection() === item) {
        await workbench.commands.execute("app:show-tool", { item, tool: `${NAME}:${noun}` });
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
          if ((noun === "group" || noun === "data") && item !== null && !named.has(item)) {
            void openOnceNamed(noun, item).catch(() => undefined);
            return [];
          }
          return views(noun, item);
        },
      });
    }
  },
};

export default plugin;
