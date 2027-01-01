// The workbench's own plugin `library`: the Library suite, every model the project may use, its own, the user's
// library's and the shipped ones (WB-134, WB-135). The plugin's Python side reads the tree of sources and filters, the
// table, the matrix and the form, and takes each write; this module registers the tree, its one tool and the views
// `library:matrix` and `library:chooser`.
//
// `library:choose {study, kind}` opens the chooser in the host's dialog, from wherever a study's model is changed.
// `library:show {item}` picks a model of the project in the table, and `library:show {node}` shows a list of the tree.
// `library:new`, `library:clone` and `library:rename` run the host's dialogs, then show the model where it is next
// used: one just made in its own suite, a clone or a renamed one in the table.

import type { Plugin, ViewRef, WorkbenchApi } from "../../src/workbench-api";
import { mountChooser } from "./chooser";
import { mountMatrix } from "./matrix";

const NAME = "library";
const TOOL = `${NAME}:models`;
const SHOWN = `${NAME}:shown`;

/** The tree's node of the project's own models. */
const PROJECT = `${NAME}/sources:project`;

/** The topics on which the tree reads again, a setting naming the user's library; and the form, which says what a
 * change of a model reaches too. */
const TOPICS = [SHOWN, "frame:project", "frame:settings", "study:study"];
const FORM_TOPICS = [...TOPICS, "study:run", "frame:queue"];

const TABLE: Record<string, string> = { source: `${NAME}/models`, title: "Models" };

/** The suite's views: the table, and the matrix a tab beside it. */
const VIEWS: ViewRef[] = [
  { kind: "views:table", subject: TABLE },
  { kind: `${NAME}:matrix`, subject: {}, beside: "tab" },
];

/** What each kind of model is called in the chooser's title. */
const ONE: Record<string, string> = {
  molecular: "Molecular model",
  continuum: "Continuum model",
  physics: "Physics model",
};

const text = (args: Record<string, unknown> | undefined, key: string): string => {
  const value = args?.[key];
  if (typeof value !== "string" || value === "") throw new Error(`the command takes a ${key}`);
  return value;
};

/** Run one of the host's naming dialogs; the item it made or renamed, or null where it was cancelled. */
async function named(workbench: WorkbenchApi, command: string, args: Record<string, unknown>): Promise<string | null> {
  const made = await workbench.commands.execute(command, { ...args, answer: true });
  return typeof made === "string" ? made : null;
}

async function pick(workbench: WorkbenchApi, item: string, node = ""): Promise<void> {
  const project = await workbench.server.read<{ root: string | null }>("frame/project");
  await workbench.server.write("pick", { root: project.root, key: `project/${item}`, node });
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: `${NAME}:matrix`,
      keys: "The arrows move between the cells. Enter or Space changes the model a study uses.",
      title: () => "Matrix",
      mount: (element, context) => mountMatrix(element, context, workbench),
    });
    workbench.views.register({
      kind: `${NAME}:chooser`,
      title: (context) => `${ONE[context.subject.kind] ?? "Model"} for the study “${context.subject.study}”`,
      mount: (element, context) => mountChooser(element, context, workbench),
    });
    workbench.commands.register({
      id: `${NAME}:choose`,
      label: "Change a study's model",
      hidden: true,
      run: (args) => {
        const [study, kind] = [text(args, "study"), text(args, "kind")];
        return workbench.commands.execute("app:dialog", {
          kind: `${NAME}:chooser`,
          subject: { study, kind },
          title: `${ONE[kind] ?? "Model"} for the study “${study}”`,
          icon: kind,
        });
      },
    });
    workbench.commands.register({
      id: `${NAME}:show`,
      label: "Show a model or a list of the Library",
      hidden: true,
      run: async (args) => {
        // A model of the project is picked in the table of the project's own; a node shows its rows alone.
        const node = args?.item === undefined ? text(args, "node") : PROJECT;
        if (args?.item !== undefined) await pick(workbench, text(args, "item"), node);
        await workbench.commands.execute("app:show-tool", { item: node, tool: TOOL });
      },
    });
    workbench.commands.register({
      id: `${NAME}:new`,
      label: "New model",
      hidden: true,
      run: async (args) => {
        const item = await named(workbench, "app:new-model", { kind: text(args, "kind") });
        if (item !== null) await workbench.commands.execute("app:show-item", { item });
      },
    });
    for (const verb of ["clone", "rename"]) {
      workbench.commands.register({
        id: `${NAME}:${verb}`,
        label: `${verb === "clone" ? "Duplicate" : "Rename"} a model`,
        hidden: true,
        run: async (args) => {
          const item = await named(workbench, `app:${verb}-model`, { item: text(args, "item") });
          if (item !== null) await pick(workbench, item);
        },
      });
    }
    workbench.trees.register({ suite: NAME, read: "tree", write: "act", topics: TOPICS });
    workbench.tools.register({
      id: TOOL,
      suite: NAME,
      title: "Models",
      topics: FORM_TOPICS,
      served: { read: `${NAME}/form`, write: `${NAME}/act`, shown: `${NAME}/show` },
      views: () => VIEWS,
    });
    // A row picked while no node of the tree is selected shows its form under the node the table shows.
    workbench.server.on(SHOWN, () => {
      if (workbench.views.active()?.subject.source !== TABLE.source) return;
      if (workbench.state.selection()?.startsWith(`${NAME}/`)) return;
      void workbench.server
        .read<{ shown: string; picked: boolean }>("tree")
        .then((tree) => {
          if (!tree.picked) return undefined;
          return workbench.commands.execute("app:show-tool", { item: tree.shown, tool: TOOL });
        })
        .catch(() => undefined);
    });
  },
};

export default plugin;
