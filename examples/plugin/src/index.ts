// An example plugin of the nanopnp workbench. Its view shows what its Python side's read `summary`
// returns: nanopnp's version, the open project and its studies. Its command opens the view, and its one
// value, whether the studies are listed, is drawn by the workbench's form in the properties pane. A second
// command opens the workbench's shared plot, `views:plot`, over a read of its own, `debye`, whose scene
// the Python side builds with `nanopnp.gui.workbench.scenes`. Its served tool, *Debye length*, stands as a row
// under each study: the Python side builds its form and the word on its row, and the plot for the study opens
// beside it.
//
// It imports only the types of the interface, from its own copy of the file the workbench ships, so
// nothing of the workbench is bundled into it.

import type { Form, Plugin, ViewContext, WorkbenchApi } from "./workbench-api";

interface Summary {
  nanopnp: string;
  project: string | null;
  studies: string[];
}

const KIND = "example:summary";
const SHOW_STUDIES = "show-studies";

// Whether the view lists the studies: the tab keeps it, the default is to list them.
const showsStudies = (workbench: WorkbenchApi): boolean => workbench.state.get(SHOW_STUDIES) !== false;

// A list in words, as a text a user reads says it: `a`, `a and b`, `a, b and c`.
const inWords = (items: string[]): string =>
  items.length < 2 ? (items[0] ?? "") : `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`;

// Why a read failed, in words: its refusal, an error's message, never a value as JavaScript writes it.
function reasonOf(error: unknown): string {
  const refusal = (error as { refusal?: unknown } | null)?.refusal;
  if (typeof refusal === "string") return refusal;
  return error instanceof Error ? error.message : "The summary could not be read.";
}

function field(list: HTMLDListElement, name: keyof Summary, term: string, value: string): void {
  const dt = document.createElement("dt");
  dt.textContent = term;
  const dd = document.createElement("dd");
  dd.dataset.field = name;
  dd.textContent = value;
  list.append(dt, dd);
}

async function show(list: HTMLDListElement, workbench: WorkbenchApi, view: ViewContext): Promise<void> {
  try {
    const summary = await workbench.server.read<Summary>("summary");
    workbench.views.refused(view.id, null);
    list.replaceChildren();
    field(list, "nanopnp", "nanopnp", summary.nanopnp);
    field(list, "project", "Project", summary.project ?? "No project is open");
    if (showsStudies(workbench)) {
      field(list, "studies", "Studies", summary.studies.length > 0 ? inWords(summary.studies) : "None");
    }
    workbench.drawn(view.id);
  } catch (error) {
    // A refusal of the read carries its reason; the workbench shows it in the view's panel.
    workbench.views.refused(view.id, reasonOf(error));
  }
}

const plugin: Plugin = {
  name: "example",
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: KIND,
      keys: "Tab reaches Read again; Enter or Space reads the summary again.",
      title: () => "Example summary",
      mount(element, view) {
        const list = document.createElement("dl");
        const again = document.createElement("button");
        again.type = "button";
        again.textContent = "Read again";
        again.addEventListener("click", () => void show(list, workbench, view));
        element.append(list, again);
        void show(list, workbench, view);
        // A write of another plugin that names this topic changes what the read returns.
        const stop = workbench.server.on("studies", () => void show(list, workbench, view));
        const set = (value: boolean): void => {
          workbench.state.set(SHOW_STUDIES, value);
          void show(list, workbench, view);
          workbench.views.changed(view.id);
        };
        return {
          properties(): Form {
            const shown = showsStudies(workbench);
            return {
              sections: [
                {
                  title: "Summary",
                  fields: [
                    {
                      id: SHOW_STUDIES,
                      label: "List the studies",
                      kind: "toggle",
                      value: shown,
                      default: true,
                      changed: shown ? undefined : "value",
                      set: (value) => set(Boolean(value)),
                      reset: () => set(true),
                    },
                  ],
                },
              ],
            };
          },
          dispose() {
            stop();
            element.replaceChildren();
          },
        };
      },
    });
    workbench.commands.register({
      id: "example:open",
      label: "Open the example summary",
      group: "app",
      run: () => workbench.views.open(KIND),
    });
    // A shared view's subject names the read that returns its scene; its other keys are the read's
    // parameters, and `title` the view's title.
    workbench.commands.register({
      id: "example:plot",
      label: "Plot the Debye length",
      group: "app",
      run: () => workbench.views.open("views:plot", { source: "example/debye", valence: "1", title: "Debye length" }),
    });
    // A served tool: a row under each study in the project tree, whose form the Python side's read `form` returns
    // and whose write `set` takes each value and reset. Its view is the plot for the study, tied to its row.
    workbench.tools.register({
      id: "example:debye",
      suite: "study",
      title: "Debye length",
      paths: ["example.valence"],
      topics: ["example:valence"],
      served: { read: "form", write: "set", states: "states" },
      views: (item) =>
        item === null
          ? []
          : [
              {
                kind: "views:plot",
                subject: { source: "example/debye", study: item.split("/")[1], item, title: `Debye length, ${item}` },
              },
            ],
    });
  },
};

export default plugin;
