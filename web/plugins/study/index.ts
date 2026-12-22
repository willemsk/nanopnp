// The workbench's own plugin `study`: the Study suite's tools, each served, under a study (D2), and the view kind
// `study:graph`, the study drawn as boxes and lines (D5). The plugin's Python side lists the tools, builds each
// form, takes each value, says Runs' state and follows the runs; this module registers the tools, each with the views
// it opens for the study, and the graph's view.

import type { Plugin, ViewRef } from "../../src/workbench-api";
import { mountGraph } from "./graph";

const NAME = "study";

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

/** A view a tool opens: its kind, the read that gives its scene, its title and where it stands. */
interface Opened {
  kind: string;
  read: string;
  title: string;
  beside?: "right" | "down";
  share?: number;
}

/** The views each tool opens, by its noun: Runs' plot, the runs at its right and its rungs under it (D8). */
const VIEWS: Record<string, Opened[]> = {
  overview: [{ kind: "views:table", read: "case", title: "Case" }],
  setup: [{ kind: `${NAME}:graph`, read: "graph", title: "Study" }],
  sweep: [{ kind: "views:table", read: "points", title: "Points" }],
  runs: [
    { kind: "views:plot", read: "convergence", title: "Convergence" },
    { kind: "views:table", read: "runs", title: "Runs", beside: "right", share: 0.525 },
    { kind: "views:table", read: "rungs", title: "Rungs", beside: "down", share: 0.42 },
  ],
};

/** The tool's views of the study `item`, `study/<name>`; none for another item or for none. */
function views(noun: string, item: string | null): ViewRef[] {
  const prefix = `${NAME}/`;
  if (item === null || !item.startsWith(prefix)) return [];
  const study = item.slice(prefix.length);
  return (VIEWS[noun] ?? []).map((view) => ({
    kind: view.kind,
    subject: { source: `${NAME}/${view.read}`, item, study, title: `${view.title}, ${study}` },
    ...(view.beside ? { beside: view.beside } : {}),
    ...(view.share ? { share: view.share } : {}),
  }));
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
    workbench.views.register({
      kind: `${NAME}:graph`,
      keys: "Tab moves between the boxes; Enter or Space opens the part a box stands for.",
      title: (context) => context.subject.title ?? "Study",
      mount: (element, context) => mountGraph(element, context, workbench),
    });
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
        views: (item) => views(noun, item),
      });
    }
  },
};

export default plugin;
