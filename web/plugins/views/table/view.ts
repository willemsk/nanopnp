// A table alone (D4): the scene its subject's source reads, drawn as one table in a named, scrolling
// region the keys reach. Each cell is a sentence, its mathematics set by the workbench; every number in
// it is the server's text. A table with no row says its first note in its place.

import type { TableScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { copyButton, frame, readout } from "../chrome";
import { rules } from "../molecule/assets";
import { sentence } from "../sentence";
import { Source } from "../source";

const RULES = `
.np-views-table-body { overflow: auto; }
.np-views-table-body:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet { border-collapse: collapse; margin: var(--gap) var(--pad); font-family: var(--font-ui); }
.np-views-sheet caption { padding: var(--gap) var(--pad); text-align: start; font-weight: 600; }
.np-views-sheet .np-views-name { white-space: nowrap; max-width: 16em; }
.np-views-name-line { display: flex; align-items: center; gap: 4px; min-width: 0; }
.np-views-sheet tr:not(:hover, :focus-within) .np-views-icon-button { opacity: 0; }
.np-views-name-line > code { min-width: 0; overflow: hidden; text-overflow: ellipsis; font-family: var(--font-num); }
.np-views-sheet th, .np-views-sheet td {
  padding: 2px var(--pad); text-align: start; vertical-align: baseline; border-bottom: 1px solid var(--line);
}
.np-views-sheet thead th { position: sticky; top: 0; background: var(--panel); color: var(--muted); font-weight: 600; }
.np-views-sheet tbody th { font-weight: 400; }
.np-views-sheet tbody tr:nth-child(even) { background: var(--bg); }
.np-views-sheet-note { margin: var(--gap) var(--pad); color: var(--muted); }
`;

/** A name the program defines, as a field's library name: one word of letters, figures, `_` and `.`, no `$`. */
const NAME = /^[A-Za-z_][\w.]*$/;

/**
 * The columns that hold names: each of whose cells is a name or empty, one at least with an `_` or a `.`, which
 * a word of a sentence never has. Each is drawn on one line (WB-84).
 */
function nameColumns(scene: TableScene): Set<number> {
  const found = new Set<number>();
  scene.columns.forEach((_column, index) => {
    const cells = scene.rows.map((row) => row[index] ?? "");
    if (cells.every((text) => text === "" || NAME.test(text)) && cells.some((text) => /[_.]/.test(text))) {
      found.add(index);
    }
  });
  return found;
}

/** A name's cell: the name on one line, cut with an ellipsis, whole in its tooltip, and its copy beside it. */
function nameCell(cell: HTMLElement, text: string, column: string): HTMLElement {
  cell.classList.add("np-views-name");
  if (text === "") return cell;
  const line = document.createElement("span");
  line.className = "np-views-name-line";
  const name = document.createElement("code");
  name.textContent = text;
  name.title = text;
  line.append(name, copyButton(text, `Copy the ${column.toLowerCase()} ${text}`));
  cell.append(line);
  return cell;
}

/** Draw the scene: its table, or its first note where it has no row, then its other notes. */
async function drawn(workbench: WorkbenchApi, scene: TableScene): Promise<HTMLElement[]> {
  const parts: HTMLElement[] = [];
  const notes = [...scene.notes];
  if (scene.rows.length === 0) {
    const said = document.createElement("p");
    said.className = "np-views-sheet-note";
    parts.push(await sentence(workbench, said, notes.shift() ?? "Nothing to list."));
  } else {
    const table = document.createElement("table");
    table.className = "np-views-sheet";
    const caption = document.createElement("caption");
    caption.textContent = scene.title;
    const head = document.createElement("thead");
    const headRow = document.createElement("tr");
    for (const column of scene.columns) {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = column;
      headRow.append(cell);
    }
    head.append(headRow);
    const body = document.createElement("tbody");
    const named = nameColumns(scene);
    const rows = await Promise.all(
      scene.rows.map(async (row) => {
        const element = document.createElement("tr");
        const cells = await Promise.all(
          row.map((text, index) => {
            const cell = document.createElement(index === 0 ? "th" : "td");
            if (index === 0) cell.setAttribute("scope", "row");
            if (named.has(index)) return Promise.resolve(nameCell(cell, text, scene.columns[index] ?? "name"));
            return sentence(workbench, cell, text);
          }),
        );
        element.append(...cells);
        return element;
      }),
    );
    body.append(...rows);
    table.append(caption, head, body);
    parts.push(table);
  }
  for (const note of notes) {
    const said = document.createElement("p");
    said.className = "np-views-sheet-note";
    parts.push(await sentence(workbench, said, note));
  }
  return parts;
}

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, bottom } = frame(element, "table");
  const line = readout();
  bottom.append(line.element);
  rules("table", RULES);
  body.classList.add("np-views-table-body");
  // The table scrolls: a named region the keys reach and scroll (WCAG 2.2 2.1.1).
  body.tabIndex = 0;
  body.setAttribute("role", "region");
  body.setAttribute("aria-label", context.subject.title ?? "Table");

  let shown = { rows: 0, columns: 0 };
  let asked = 0;
  const source = new Source<"read", TableScene>(workbench, context, "read", (scene) => {
    asked += 1;
    const mine = asked;
    void drawn(workbench, scene).then((parts) => {
      // A scene read meanwhile draws in this one's place.
      if (mine !== asked) return;
      body.replaceChildren(...parts);
      body.setAttribute("aria-label", scene.title || context.subject.title || "Table");
      shown = { rows: scene.rows.length, columns: scene.columns.length };
      line.set(`${shown.rows} ${shown.rows === 1 ? "row" : "rows"}`);
      workbench.drawn(context.id);
    });
  });
  await source.read();

  return {
    probe() {
      return { ...shown };
    },
    dispose() {
      source.dispose();
    },
  };
}
