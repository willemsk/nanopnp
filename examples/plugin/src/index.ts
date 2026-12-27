// An example plugin of the nanopnp workbench. Its view shows what its Python side's read `summary`
// returns: nanopnp's version, the open project and its studies. Its command opens the view, and its one
// value, whether the studies are listed, is drawn by the workbench's form in the properties pane. A second
// command opens the workbench's shared plot, `views:plot`, over a read of its own, `debye`, whose scene
// the Python side builds with `nanopnp.gui.workbench.scenes`. Its served tool, *Debye length*, stands as a row
// under each study: the Python side builds its form and the word on its row, and the plot for the study opens
// beside it.
//
// Its Python side adds a suite, *Example*, with its own icon, and a kind of item, a note, kept as a file of the
// project. The tool *Note* stands under each note: its form holds the five new kinds of field, and its action *Count*
// queues a job that sends each count on a stream, which the tab *Counts* of the bottom panel shows. The job counts up
// to the plugin's setting *Count to*, and the tab's words mark the plugin's glossary term.
//
// It imports only the types of the interface, from its own copy of the file the workbench ships, so
// nothing of the workbench is bundled into it.

import type { Form, Plugin, ViewContext, WorkbenchApi } from "./workbench-api";

interface Summary {
  nanopnp: string;
  project: string | null;
  studies: string[];
}

interface Counted {
  note: string;
  count: number;
  of: number;
}

const KIND = "example:summary";
const SHOW_STUDIES = "show-studies";
// The note's kind, and its tool, as the Python side names them; the topic a write to a note names.
const NOTE = "example:note";
// The view of the counts, which the bottom panel's tab shows, and the stream the job sends them on.
const COUNTS = "example:counts";
const COUNTED = "example:count";

// Whether the view lists the studies: the tab keeps it for every project, the default is to list them.
const showsStudies = (workbench: WorkbenchApi): boolean => workbench.state.shared.get(SHOW_STUDIES) !== false;

// A list in words, as a text a user reads says it: `a`, `a and b`, `a, b and c`.
const inWords = (items: string[]): string =>
  items.length < 2 ? (items[0] ?? "") : `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`;

// The counts view: the last count each job sent, as it arrives on the plugin's stream.
function counts(workbench: WorkbenchApi, element: HTMLElement, view: ViewContext): () => void {
  const said = document.createElement("p");
  said.append("No ", workbench.term("example:example-note", "example note"), " has counted yet: choose Count on one.");
  const shown = document.createElement("output");
  shown.dataset.counted = "";
  element.append(said, shown);
  workbench.drawn(view.id);
  return workbench.server.stream(COUNTED, (data) => {
    const counted = data as Counted;
    said.replaceChildren(`The note ${counted.note} counts to ${counted.of}.`);
    shown.dataset.count = String(counted.count);
    shown.dataset.of = String(counted.of);
    shown.textContent = `${counted.count} of ${counted.of}`;
    workbench.drawn(view.id);
  });
}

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
          workbench.state.shared.set(SHOW_STUDIES, value);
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
                      label: "List studies",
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
      label: "Open summary",
      run: () => workbench.views.open(KIND),
    });
    // A shared view's subject names the read that returns its scene; its other keys are the read's
    // parameters, and `title` the view's title.
    workbench.commands.register({
      id: "example:plot",
      label: "Plot Debye length",
      run: () => workbench.views.open("views:plot", { source: "example/debye", valence: "1", title: "Debye length" }),
    });
    // The counts, in a tab of the bottom panel while the suite Example is shown.
    workbench.views.register({
      kind: COUNTS,
      title: () => "Counts",
      mount(element, view) {
        const stop = counts(workbench, element, view);
        return {
          dispose() {
            stop();
            element.replaceChildren();
          },
        };
      },
    });
    workbench.bottom.register({ id: COUNTS, title: "Counts", suite: "example", view: { kind: COUNTS } });
    // The note's tool, a row under each note in the suite Example: its form is the Python side's, with a field of
    // each new kind, and its action Count queues the job.
    workbench.tools.register({
      id: NOTE,
      suite: "example",
      title: "Note",
      paths: ["example.level", "example.window", "example.tags", "example.text", "example.colour"],
      topics: [NOTE],
      served: { read: "form", write: "set" },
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
