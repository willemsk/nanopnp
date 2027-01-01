// The workbench's own plugin `study`: the Study suite's tools, each served, under a study (D2), and the view kind
// `study:map`, the project's studies and stages as cells, or one study's (WB-138). The plugin's Python side lists the
// tools, builds each form, takes each value, says Runs' state and follows the runs; this module registers the tools,
// each with the views it opens for the study, and the map's view.

import type { Plugin, ViewRef } from "../../src/workbench-api";
import { showChargeMap } from "./charge";
import { mountMap } from "./map";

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
  beside?: "right" | "down" | "tab";
  share?: number;
}

/**
 * The views each tool opens, by its noun: Runs' plot, a run's manifest and two runs' differences behind it, the runs
 * at its right and its rungs under it (WB-98, WB-141).
 */
const VIEWS: Record<string, Opened[]> = {
  overview: [{ kind: "views:table", read: "case", title: "Case" }],
  setup: [{ kind: `${NAME}:map`, read: "map", title: "Study" }],
  sweep: [{ kind: "views:table", read: "points", title: "Points" }],
  runs: [
    { kind: "views:plot", read: "convergence", title: "Convergence" },
    { kind: "views:table", read: "manifest", title: "Manifest", beside: "tab" },
    { kind: "views:table", read: "differences", title: "Differences", beside: "tab" },
    { kind: "views:table", read: "runs", title: "Runs", beside: "right", share: 0.525 },
    { kind: "views:table", read: "rungs", title: "Continuation steps", beside: "down", share: 0.42 },
  ],
};

/** The tool's views of the study `item`, `study/<name>`; none for another item or for none. */
function views(noun: string, item: string | null): ViewRef[] {
  const prefix = `${NAME}/`;
  if (item === null || !item.startsWith(prefix)) return [];
  const study = item.slice(prefix.length);
  return (VIEWS[noun] ?? []).map((view) => ({
    kind: view.kind,
    subject: subject(view, study),
    ...(view.beside ? { beside: view.beside } : {}),
    ...(view.share ? { share: view.share } : {}),
  }));
}

/** The subject of a tool's view of the study. */
function subject(view: Opened, study: string): Record<string, string> {
  return {
    source: `${NAME}/${view.read}`,
    item: `${NAME}/${study}`,
    study,
    title: `${view.title}, ${study}`,
  };
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
    workbench.views.register({
      kind: `${NAME}:map`,
      keys: "The arrows, Home and End move between the parts. Enter or Space opens one.",
      title: (context) => context.subject.title ?? "Project map",
      mount: (element, context) => mountMap(element, context, workbench),
    });
    // The project's row in the tree and a project opened anew show the map of every study.
    workbench.commands.register({
      id: `${NAME}:project-map`,
      label: "Project map",
      run: async () => {
        // In one step with the suite's own views, so that *Back* finds no place between the two.
        const shown = workbench.commands.execute(`app:suite-${NAME}`);
        workbench.views.open(`${NAME}:map`);
        await shown;
      },
    });
    // The project tree's *Charge map* opens here, for the study it stands under.
    workbench.commands.register({
      id: `${NAME}:charge-map`,
      label: "Show a study's charge map",
      hidden: true,
      run: (args) => {
        const study = args?.study;
        if (typeof study !== "string") throw new Error("study:charge-map takes a study");
        return showChargeMap(workbench, study);
      },
    });
    // *Diff two runs* in Runs' form brings the two runs' differences forward.
    workbench.commands.register({
      id: `${NAME}:show-differences`,
      label: "Show the differences of two runs",
      hidden: true,
      run: (args) => {
        const study = args?.study;
        if (typeof study !== "string") throw new Error("study:show-differences takes a study");
        const view = VIEWS.runs.find((each) => each.read === "differences");
        if (view !== undefined) workbench.views.open(view.kind, subject(view, study));
      },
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
