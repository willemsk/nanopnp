// The workbench's own plugin `molecular`: the Molecular suite's tools, each served, with its row's state in the
// project tree (D2). The plugin's Python side lists the tools, builds each form, takes each value and says each
// tool's state; this module only registers them, each with the views it opens for a molecular model (D3, D5).

import type { Plugin, ViewRef } from "../../src/workbench-api";

const NAME = "molecular";

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

/** A view a tool opens: its kind, the read that gives its scene, that read's part, its title and where it stands. */
interface Opened {
  kind: string;
  read: string;
  part?: string;
  title?: string;
  beside?: "right" | "down";
}

const STRUCTURE: Opened = { kind: "views:molecule", read: "scene", part: "structure", title: "Structure" };
const GROUPS: Opened = { kind: "views:table", read: "groups", title: "Titratable groups", beside: "right" };
/** Each frame's RMSD from the first, under the molecule; a point clicked shows its frame (WP8.14, D8). */
const RMSD: Opened = { kind: "views:plot", read: "rmsd", title: "Frames' RMSD", beside: "down" };
/**
 * The averaged net charge against pH, under the molecule and the groups' table across the view area; a group's marker
 * clicked picks its residue (WP8.14, D10).
 */
const TITRATION: Opened = { kind: "views:plot", read: "titration", title: "Net charge against pH", beside: "down" };

/** The views each tool opens, by its noun. Every tool but Prepare shares one molecule, kept as the tool changes. */
const VIEWS: Record<string, Opened[]> = {
  prepare: [{ kind: "views:molecule", read: "scene", part: "orientation", title: "Orientation" }],
  ensemble: [STRUCTURE, RMSD],
  // The plot opens second, under the molecule, so that the groups' table, split from the molecule after it, leaves
  // the plot the view area's whole width.
  protonation: [STRUCTURE, TITRATION, GROUPS],
  edit: [STRUCTURE, GROUPS],
  view: [STRUCTURE, GROUPS],
  exposed: [{ kind: "views:table", read: "exposed" }],
};

/** The tool's views of the molecular model `item`, `molecular/<name>`; none for another item or for none. */
function views(noun: string, title: string, item: string | null): ViewRef[] {
  if (item === null || !item.startsWith(`${NAME}/`)) return [];
  const model = item.slice(NAME.length + 1);
  return (VIEWS[noun] ?? []).map((view) => {
    const subject: Record<string, string> = {
      source: `${NAME}/${view.read}`,
      item,
      model,
      title: `${view.title ?? title}, ${model}`,
    };
    if (view.part !== undefined) subject.part = view.part;
    return { kind: view.kind, subject, ...(view.beside ? { beside: view.beside } : {}) };
  });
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
        served: { read: `${NAME}/pane`, write: `${NAME}/set`, states: `${NAME}/states`, shown: `${NAME}/shown` },
        views: (item) => views(noun, tool.title, item),
      });
    }
  },
};

export default plugin;
