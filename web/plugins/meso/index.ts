// The workbench's own plugin `meso`: the Meso suite's tools, each served, over a continuum model (D2). The plugin's
// Python side lists the tools, builds each form, takes each value and says each tool's state; this module only
// registers them. Every tool opens the same three views, which follow the tool shown, told by `shown` (D3); Outline
// opens *Vertices* too, as a tab beside *Residues*.

import type { Plugin, ViewRef } from "../../src/workbench-api";

const NAME = "meso";

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

/** A view every tool opens: its kind, the read that gives its scene, its title and where it stands. */
interface Opened {
  kind: string;
  read: string;
  title: string;
  beside?: "right" | "down" | "tab";
}

/** The molecule, the map at its right and the residues under it: one set, kept as the tool changes. */
const VIEWS: Opened[] = [
  { kind: "views:molecule", read: "scene", title: "Structure" },
  { kind: "views:map", read: "map", title: "Map", beside: "right" },
  { kind: "views:table", read: "residues", title: "Residues", beside: "down" },
];

/** Outline's own view: the table of the held edit's vertices, a tab beside *Residues* (WB-128). */
const OWN: Record<string, Opened[]> = {
  "meso:outline": [{ kind: "views:table", read: "vertices", title: "Vertices", beside: "tab" }],
};

/** The views tool `tool` opens of the continuum model `item`, `continuum/<name>`; none for another item or for none. */
function views(item: string | null, tool: string): ViewRef[] {
  const prefix = "continuum/";
  if (item === null || !item.startsWith(prefix)) return [];
  const model = item.slice(prefix.length);
  return [...VIEWS, ...(OWN[tool] ?? [])].map((view) => ({
    kind: view.kind,
    subject: { source: `${NAME}/${view.read}`, item, model, title: `${view.title}, ${model}` },
    ...(view.beside ? { beside: view.beside } : {}),
  }));
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
    const listed = await workbench.server.read<Listed[]>("tools");
    for (const tool of listed) {
      workbench.tools.register({
        id: tool.id,
        suite: NAME,
        title: tool.title,
        paths: tool.paths,
        topics: tool.topics,
        served: { read: `${NAME}/pane`, write: `${NAME}/set`, states: `${NAME}/states`, shown: `${NAME}/shown` },
        views: (item) => views(item, tool.id),
      });
    }
  },
};

export default plugin;
