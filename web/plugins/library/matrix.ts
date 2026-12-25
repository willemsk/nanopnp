// The Library's view `library:matrix`: the project's studies across and its models down, by kind, with a dot where a
// study names a model. A place pressed asks first, then names its model in its study in place of the one there. One
// place takes the Tab key; the arrows, Home and End move between them.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../src/workbench-api";
import { type NextAction, nextButton, nextHeld } from "../views/chrome";
import { follow, made, reasonOf } from "./reading";

/** One model as the read `matrix` gives it: the studies that name it. */
interface Line {
  name: string;
  item: string;
  used: string[];
}

/** The read `matrix`. */
interface Matrix {
  topics: string[];
  root: string;
  studies: string[];
  /** The button that makes a study, in a project that holds none. */
  next: NextAction | null;
  /** The model each study names, by kind; none of a kind it names no model of. */
  named: Record<string, Record<string, string>>;
  groups: { kind: string; title: string; one: string; models: Line[] }[];
}

const NONE = "This project holds no study yet.";

export function mountMatrix(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): ViewHandle {
  const root = made("div", "np-library-matrix");
  const hint = made("p", "np-library-hint", "A dot marks the model a study uses. Press another place to change it.");
  const table = made("table", "np-library-grid");
  root.append(hint, table);
  element.replaceChildren(root);
  let scene: Matrix | null = null;
  // The place the Tab key reaches, by its row and its column.
  let at: [number, number] = [0, 0];

  const places = (): HTMLButtonElement[][] =>
    [...table.querySelectorAll<HTMLTableRowElement>("tr[data-item]")].map((row) => [
      ...row.querySelectorAll<HTMLButtonElement>("button"),
    ]);

  const reach = (focus: boolean): void => {
    const rows = places();
    if (rows.length === 0 || rows[0].length === 0) return;
    at = [Math.min(at[0], rows.length - 1), Math.min(at[1], rows[0].length - 1)];
    for (const [r, row] of rows.entries()) {
      for (const [c, button] of row.entries()) button.tabIndex = r === at[0] && c === at[1] ? 0 : -1;
    }
    if (focus) rows[at[0]][at[1]].focus();
  };

  const press = async (kind: string, one: string, line: Line, study: string): Promise<void> => {
    if (scene === null || line.used.includes(study)) return;
    const other = scene.named[study]?.[kind];
    const question =
      other === undefined
        ? `Use ${line.name} as the ${one} of ${study}?`
        : `Use ${line.name} in ${study} instead of ${other}?`;
    try {
      const asked = await workbench.commands.execute("app:ask", { question, label: "Change the model" });
      if (asked === true) await workbench.server.write("assign", { root: scene.root, study, item: line.item });
    } catch (error) {
      workbench.notify(reasonOf(error));
    }
  };

  const draw = (read: Matrix): void => {
    scene = read;
    const focused = table.contains(document.activeElement);
    hint.textContent =
      read.studies.length === 0 ? NONE : "A dot marks the model a study uses. Press another place to change it.";
    const focus = nextHeld(root);
    root.querySelector("[data-next]")?.remove();
    const next = nextButton(
      (id, args) => workbench.commands.execute(id, args),
      (text) => workbench.notify(text),
      read.next,
    );
    if (next !== null) hint.after(next);
    focus();
    const head = made("tr", "");
    head.append(made("td", "np-library-corner"));
    for (const study of read.studies) {
      const cell = made("th", "np-library-study");
      cell.scope = "col";
      const name = made("span", "np-library-name", study);
      name.title = study;
      cell.append(name);
      head.append(cell);
    }
    const top = made("thead", "");
    top.append(head);
    const bodies = read.groups.map((group) => {
      const body = made("tbody", "");
      const title = made("tr", "np-library-group");
      const over = made("th", "", group.title);
      over.scope = "rowgroup";
      over.colSpan = read.studies.length + 1;
      title.append(over);
      body.append(title);
      for (const line of group.models) {
        const row = made("tr", "");
        row.dataset.item = line.item;
        const label = made("th", "np-library-model");
        label.scope = "row";
        const name = made("span", "np-library-name", line.name);
        name.title = line.name;
        label.append(name);
        row.append(label);
        for (const study of read.studies) {
          const used = line.used.includes(study);
          const cell = made("td", "np-library-place");
          const button = made("button", "np-library-dot");
          button.type = "button";
          button.dataset.study = study;
          button.setAttribute("aria-pressed", String(used));
          button.setAttribute("aria-label", `${line.name} in ${study}`);
          button.title = used ? `${study} uses ${line.name}` : `Use ${line.name} in ${study}`;
          button.addEventListener("click", () => void press(group.kind, group.one, line, study));
          cell.append(button);
          row.append(cell);
        }
        body.append(row);
      }
      return body;
    });
    table.replaceChildren(top, ...bodies);
    reach(focused);
    workbench.drawn(context.id);
  };

  table.addEventListener("focusin", (event) => {
    for (const [r, row] of places().entries()) {
      const c = row.indexOf(event.target as HTMLButtonElement);
      if (c < 0) continue;
      at = [r, c];
      reach(false);
    }
  });
  table.addEventListener("keydown", (event) => {
    const moves: Record<string, [number, number]> = {
      ArrowUp: [-1, 0],
      ArrowDown: [1, 0],
      ArrowLeft: [0, -1],
      ArrowRight: [0, 1],
      Home: [0, Number.NEGATIVE_INFINITY],
      End: [0, Number.POSITIVE_INFINITY],
    };
    const move = moves[event.key];
    if (move === undefined || event.ctrlKey || event.altKey || event.metaKey) return;
    event.preventDefault();
    at = [Math.max(0, at[0] + move[0]), Math.max(0, at[1] + move[1])];
    reach(true);
  });
  const stop = follow<Matrix>(workbench, context.id, "matrix", {}, draw);
  return {
    probe: () => ({
      studies: scene?.studies.length ?? 0,
      dots: table.querySelectorAll('[aria-pressed="true"]').length,
    }),
    dispose() {
      stop();
      element.replaceChildren();
    },
  };
}
