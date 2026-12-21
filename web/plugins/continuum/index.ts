// The workbench's own plugin `continuum`: the Continuum suite's tools, each served, with its row's state in the
// project tree (D1). The plugin's Python side lists the tools, builds each form, takes each value and says each
// tool's state; this module only registers them, each with the views it opens for a continuum model (D3, D8).

import type { Plugin, ViewRef } from "../../src/workbench-api";

const NAME = "continuum";

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

/** A view a tool opens: its kind, the read of this plugin that gives its scene, its title, and where it opens. */
interface Opened {
  kind: string;
  read: string;
  title?: string;
  beside?: "right" | "down" | "tab";
}

/** The views each tool opens, by its noun; *Mesh quality* opens under the mesh's map (D2). */
const VIEWS: Record<string, Opened[]> = {
  region: [{ kind: "views:map", read: "region" }],
  mesh: [
    { kind: "views:map", read: "mesh" },
    { kind: "views:plot", read: "quality", title: "Mesh quality", beside: "down" },
  ],
  exposed: [{ kind: "views:table", read: "exposed" }],
};

/** The tool's views of the continuum model `item`, `continuum/<name>`; none for another item or for none. */
function views(noun: string, title: string, item: string | null): ViewRef[] {
  if (item === null || !item.startsWith(`${NAME}/`)) return [];
  const model = item.slice(NAME.length + 1);
  return (VIEWS[noun] ?? []).map((view) => ({
    kind: view.kind,
    subject: { source: `${NAME}/${view.read}`, item, model, tool: noun, title: `${view.title ?? title}, ${model}` },
    ...(view.beside ? { beside: view.beside } : {}),
  }));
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
        served: { read: `${NAME}/pane`, write: `${NAME}/set`, states: `${NAME}/states` },
        views: (item) => views(noun, tool.title, item),
      });
    }
  },
};

export default plugin;
