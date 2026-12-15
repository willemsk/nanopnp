// The view `analysis:pick`, the design round's layout `bar` (D3): Data's runs as a bar of buttons above the other
// views, each study's own runs and each sweep's points in a group of their own. A button shows whether its run is the
// shown one; pressing it writes `show` with the run's folder. The bar reads again on its topics.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../src/workbench-api";

/** One run as the read `picks` lists it. */
interface Pick {
  key: string;
  label: string;
  shown: boolean;
}

/** The read `picks`: the project, the topics it reads again on, its words where it lists no run, and its groups. */
interface Picks {
  root: string;
  topics: string[];
  empty: string;
  groups: { title: string; runs: Pick[] }[];
}

/** Why a read or a write failed, in words: a refusal's text, else an error's message. */
function reasonOf(error: unknown): string {
  if (typeof error === "string") return error;
  if (error && typeof error === "object" && "refusal" in error) {
    const refusal = (error as { refusal: unknown }).refusal;
    if (typeof refusal === "string") return refusal;
  }
  return error instanceof Error ? error.message : "Data's runs did not read.";
}

export function mountPick(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): ViewHandle {
  const root = document.createElement("div");
  root.className = "np-analysis-pick";
  root.setAttribute("role", "toolbar");
  root.setAttribute("aria-label", "Data: the run shown");
  element.replaceChildren(root);

  let disposed = false;
  let reading = false;
  let again = false;
  let stops: (() => void)[] = [];
  let listened = "";
  let picks: Picks | null = null;

  const press = async (pick: Pick): Promise<void> => {
    if (picks === null || pick.shown) return;
    try {
      await workbench.server.write("show", { root: picks.root, run: pick.key });
    } catch (error) {
      workbench.notify(reasonOf(error));
    }
  };

  const draw = (read: Picks): void => {
    picks = read;
    const focused = (document.activeElement as HTMLElement | null)?.dataset?.run;
    if (read.groups.length === 0) {
      const empty = document.createElement("p");
      empty.className = "np-analysis-empty";
      empty.textContent = read.empty;
      root.replaceChildren(empty);
    } else {
      root.replaceChildren(
        ...read.groups.map((group) => {
          const box = document.createElement("div");
          box.className = "np-analysis-group";
          box.setAttribute("role", "group");
          box.setAttribute("aria-label", group.title);
          const head = document.createElement("span");
          head.className = "np-analysis-head";
          head.setAttribute("aria-hidden", "true");
          head.textContent = group.title;
          box.append(head);
          for (const pick of group.runs) {
            const button = document.createElement("button");
            button.type = "button";
            button.className = "np-analysis-run";
            button.dataset.run = pick.key;
            button.setAttribute("aria-pressed", String(pick.shown));
            button.textContent = pick.label;
            button.title = pick.shown ? `${pick.label}: shown` : `Show ${pick.label}`;
            button.addEventListener("click", () => void press(pick));
            box.append(button);
          }
          return box;
        }),
      );
    }
    if (focused) root.querySelector<HTMLElement>(`[data-run="${CSS.escape(focused)}"]`)?.focus();
    workbench.drawn(context.id);
  };

  const listen = (topics: string[]): void => {
    const key = [...topics].sort().join("\n");
    if (key === listened) return;
    for (const stop of stops) stop();
    listened = key;
    stops = topics.map((topic) => workbench.server.on(topic, () => void read()));
  };

  const read = async (): Promise<void> => {
    if (reading) {
      again = true;
      return;
    }
    reading = true;
    try {
      const found = await workbench.server.read<Picks>("picks");
      if (disposed) return;
      workbench.views.refused(context.id, null);
      listen(found.topics);
      draw(found);
    } catch (error) {
      if (!disposed) workbench.views.refused(context.id, reasonOf(error));
    } finally {
      reading = false;
      if (again && !disposed) {
        again = false;
        void read();
      }
    }
  };

  void read();
  return {
    probe: () => ({
      runs: picks?.groups.reduce((count, group) => count + group.runs.length, 0) ?? 0,
      shown: picks?.groups.flatMap((group) => group.runs).find((pick) => pick.shown)?.key ?? null,
    }),
    dispose() {
      disposed = true;
      for (const stop of stops) stop();
      element.replaceChildren();
    },
  };
}
