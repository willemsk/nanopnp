// The workbench's own plugin `physics`: the Physics suite's tools, each served (D1). The plugin's Python
// side lists the tools, builds each form and takes each value; this module only registers them, each with
// the view it opens for a physics model (D4).

import type { Plugin, ViewRef } from "../../src/workbench-api";

const NAME = "physics";

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

/** The view each tool opens, by its noun: the kind, and the read of this plugin that gives its scene. */
const VIEWS: Record<string, { kind: string; read: string }> = {
  equations: { kind: "views:equations", read: "equations" },
  electrolyte: { kind: "views:plot", read: "electrolyte" },
  conditions: { kind: "views:map", read: "conditions" },
  names: { kind: "views:table", read: "names" },
  exposed: { kind: "views:table", read: "exposed" },
};

/** The tool's view of the physics model `item`, `physics/<name>`; none for another item or for none. */
function views(noun: string, title: string, item: string | null): ViewRef[] {
  const view = VIEWS[noun];
  if (view === undefined || item === null || !item.startsWith(`${NAME}/`)) return [];
  const model = item.slice(NAME.length + 1);
  return [{ kind: view.kind, subject: { source: `${NAME}/${view.read}`, item, model, title: `${title}, ${model}` } }];
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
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
        views: (item) => views(noun, tool.title, item),
      });
    }
  },
};

export default plugin;
