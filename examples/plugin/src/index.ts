// An example plugin of the nanopnp workbench. Its view shows what its Python side's read `summary`
// returns: nanopnp's version, the open project and its studies. Its command opens the view.
//
// It imports only the types of the interface, from its own copy of the file the workbench ships, so
// nothing of the workbench is bundled into it.

import type { Plugin, ViewContext, WorkbenchApi } from "./workbench-api";

interface Summary {
  nanopnp: string;
  project: string | null;
  studies: string[];
}

const KIND = "example:summary";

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
    field(list, "studies", "Studies", summary.studies.length > 0 ? summary.studies.join(", ") : "None");
    workbench.drawn(view.id);
  } catch (error) {
    // A refusal of the read carries its reason; the workbench shows it in the view's panel.
    const reason = (error as { refusal?: string }).refusal ?? String(error);
    workbench.views.refused(view.id, reason);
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
        return {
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
  },
};

export default plugin;
