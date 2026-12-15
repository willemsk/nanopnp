// The workbench's own plugin `analysis`: the Analysis suite's tree of results in place of the project's items, and
// its tools, each served (WB-54). The plugin's Python side reads the tree, builds each node's form, takes each value
// and serves each plot group's scene; this module registers the tree, the tools and the views each node opens.

import type { Plugin, ViewRef } from "../../src/workbench-api";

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

/** The views a node opens: a plot group's, `analysis/groups:<kind>/<id>`, its one view; another node none. */
function views(noun: string, item: string | null): ViewRef[] {
  if (noun !== "group" || item === null) return [];
  const key = item.slice(item.indexOf(":") + 1);
  const at = key.indexOf("/");
  const view = GROUP_VIEWS[key.slice(0, at)];
  if (at < 0 || view === undefined) return [];
  const group = key.slice(at + 1);
  return [
    { kind: view.kind, subject: { source: `${NAME}/${view.read}`, item, group, title: `${view.title}, ${group}` } },
  ];
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
    workbench.trees.register({ suite: NAME, read: "tree", write: "act", topics: TOPICS });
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
    const grouping = new URLSearchParams(location.search).get("grouping");
    if (grouping === "kind" || grouping === "study") {
      const project = await workbench.server.read<{ root: string | null }>("frame/project");
      if (project.root) await workbench.server.write("arrange", { root: project.root, grouping });
    }
  },
};

export default plugin;
