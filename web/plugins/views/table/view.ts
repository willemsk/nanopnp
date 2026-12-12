// A table alone (D4): the scene its subject's source reads, drawn as one table in a named, scrolling
// region the keys reach. Each cell is a sentence, its mathematics set by the workbench, or a plain text
// where it holds no `$`; every number in it is the server's text. A table with no row says its first
// note in its place. A keyed row picked by a click, or by Enter once the arrows reach it, is written with
// its key; the rows the scene picks are marked, the first scrolled into view. A filter's words keep the
// rows that hold each. A row's head, its first cell, a column's head and a short text stay on one line (WB-84).
// A scene's groups stand each over its rows as a small header, a row's head showing the rest of its path (WB-102).

import type { TableScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { copyButton, frame, readout } from "../chrome";
import { rules } from "../molecule/assets";
import { sentence } from "../sentence";
import { Source } from "../source";
import { reasonOf } from "../words";

const RULES = `
/* The body is the container a name's cell measures its room against. */
.np-views-table-body { overflow: auto; container-type: inline-size; }
.np-views-table-body:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet { border-collapse: collapse; margin: var(--gap) var(--pad); font-family: var(--font-ui); }
.np-views-sheet caption { padding: var(--gap) var(--pad); text-align: start; font-weight: 600; }
/* A name is whole while it takes under half the view's width; past that the ellipsis cuts it. */
.np-views-sheet .np-views-name { white-space: nowrap; max-width: max(16em, 50cqi); }
.np-views-name-line { display: flex; align-items: center; gap: 4px; min-width: 0; }
.np-views-sheet tr:not(:hover, :focus-within) .np-views-icon-button { opacity: 0; }
.np-views-name-line > code { min-width: 0; overflow: hidden; text-overflow: ellipsis; font-family: var(--font-num); }
.np-views-sheet th, .np-views-sheet td {
  padding: 2px var(--pad); text-align: start; vertical-align: baseline; border-bottom: 1px solid var(--line);
}
.np-views-sheet thead th { position: sticky; top: 0; background: var(--panel); color: var(--muted); font-weight: 600; }
.np-views-sheet tbody th { font-weight: 400; white-space: nowrap; }
.np-views-sheet thead th, .np-views-sheet .np-views-one-line { white-space: nowrap; }
.np-views-sheet tbody tr:nth-child(even of :not(.np-views-group)) { background: var(--bg); }
/* A group's header, small and on its rows' left edge; its rows' heads set in under it. */
.np-views-sheet tr.np-views-group th {
  padding-top: var(--gap); font-size: 0.85em; font-weight: 600; color: var(--muted); white-space: nowrap;
}
.np-views-sheet tr[data-group] > th:first-child { padding-inline-start: calc(var(--pad) + 1em); }
/* In a narrow area the cells close up, so that a table of a few short columns fits its area. */
@container (width < 28rem) {
  .np-views-sheet { margin-inline: 0; }
  .np-views-sheet th, .np-views-sheet td { padding-inline: calc(var(--pad) / 2); }
  .np-views-sheet tr[data-group] > th:first-child { padding-inline-start: calc(var(--pad) / 2 + 1em); }
}
.np-views-sheet-note { margin: var(--gap) var(--pad); color: var(--muted); }
.np-views-sheet tr[data-key] { cursor: pointer; }
.np-views-sheet tr[data-key]:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet tbody tr[data-picked] { background: var(--sel); border-left: 3px solid var(--accent); }
.np-views-filter { display: flex; align-items: center; gap: var(--gap); padding: 2px var(--pad); }
/* The display above would show a hidden filter: a table with no row, or none read yet, has none. */
.np-views-filter[hidden] { display: none; }
.np-views-filter input {
  min-width: 8em; min-height: var(--target-min, 24px); box-sizing: border-box; flex: 0 1 16em; font: inherit;
  padding: 2px 6px; color: var(--ink); background: var(--bg);
  border: 1px solid var(--line-strong, var(--muted)); border-radius: 4px;
}
.np-views-filter input:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
`;

let tables = 0;

/** The longest plain text a cell keeps on one line, in characters. */
const ONE_LINE_CHARS = 40;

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

/**
 * A name's cell: the name on one line, cut with an ellipsis, whole in its tooltip, and its copy beside it. Under
 * a group it shows `shown`, the rest of the name, and copies the whole.
 */
function nameCell(cell: HTMLElement, text: string, column: string, shown = text): HTMLElement {
  cell.classList.add("np-views-name");
  if (text === "") return cell;
  const line = document.createElement("span");
  line.className = "np-views-name-line";
  const name = document.createElement("code");
  name.textContent = shown;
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
    const named = nameColumns(scene);
    const rows = await Promise.all(
      scene.rows.map(async (row, at) => {
        const element = document.createElement("tr");
        const group = scene.groups?.[at] ?? null;
        const tip = scene.tips?.[at] ?? null;
        const cells = await Promise.all(
          row.map((text, index) => {
            const cell = document.createElement(index === 0 ? "th" : "td");
            // A head under its group shows the rest of its path; the filter reads it whole.
            let shown = text;
            if (index === 0) {
              cell.setAttribute("scope", "row");
              if (group !== null && text.startsWith(`${group}.`)) {
                shown = text.slice(group.length + 1);
                element.dataset.prefix = `${group}.`;
              }
              if (tip !== null) cell.title = tip;
            }
            if (named.has(index)) return Promise.resolve(nameCell(cell, text, scene.columns[index] ?? "name", shown));
            if (!text.includes("$")) {
              cell.textContent = shown;
              if (shown !== text && tip === null) cell.title = text;
              // A value, a name or a short phrase stays on one line, the table scrolling; a long text wraps (WB-84).
              if (text.length <= ONE_LINE_CHARS) cell.classList.add("np-views-one-line");
              return Promise.resolve(cell);
            }
            return sentence(workbench, cell, text);
          }),
        );
        element.append(...cells);
        if (group !== null) element.dataset.group = group;
        const key = scene.keys?.[at];
        if (typeof key === "string") {
          element.dataset.key = key;
          element.tabIndex = -1;
        }
        return element;
      }),
    );
    // A run of rows of one group is a body of its own, its header first; the rows in no group stand alone.
    const bodies: HTMLTableSectionElement[] = [];
    let last: string | null | undefined;
    rows.forEach((element, at) => {
      const group = scene.groups?.[at] ?? null;
      if (bodies.length === 0 || group !== last) {
        const body = document.createElement("tbody");
        if (group !== null) {
          const header = document.createElement("tr");
          header.className = "np-views-group";
          header.dataset.header = group;
          const cell = document.createElement("th");
          cell.scope = "rowgroup";
          cell.colSpan = scene.columns.length;
          cell.textContent = group;
          header.append(cell);
          body.append(header);
        }
        bodies.push(body);
        last = group;
      }
      bodies[bodies.length - 1]?.append(element);
    });
    table.append(caption, head, ...bodies);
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
  const { body, top, bottom } = frame(element, "table");
  const line = readout();
  bottom.append(line.element);
  rules("table", RULES);
  body.classList.add("np-views-table-body");
  // The table scrolls: a named region the keys reach and scroll (WCAG 2.2 2.1.1).
  body.tabIndex = 0;
  body.setAttribute("role", "region");
  body.setAttribute("aria-label", context.subject.title ?? "Table");
  // The keys, said where the scene offers a pick.
  tables += 1;
  const keys = document.createElement("p");
  keys.id = `np-views-table-keys-${tables}`;
  keys.hidden = true;
  keys.textContent = "Up and down arrows move between the rows; Enter picks the row.";
  element.append(keys);

  let shown = { rows: 0, columns: 0, kept: 0 };
  let asked = 0;
  let scene: TableScene | null = null;
  let picked: string[] = [];
  // The key of the row this table last picked, said once the scene marks it.
  let pickedHere: string | null = null;
  // The readout's words of the row this table picked, said before the count.
  let said = "";

  // The filter: a box in the strip, shown where the scene asks for one, whose words keep the rows that hold each.
  const filter = document.createElement("label");
  filter.className = "np-views-filter";
  filter.hidden = true;
  const box = document.createElement("input");
  box.type = "search";
  box.dataset.filter = "";
  box.placeholder = "Filter";
  box.setAttribute("aria-label", "Filter the rows");
  const count = document.createElement("span");
  count.dataset.count = "";
  count.setAttribute("aria-live", "polite");
  filter.append(box, count);
  top.append(filter);

  const rowsOf = (): HTMLTableRowElement[] => [
    ...body.querySelectorAll<HTMLTableRowElement>("tbody tr:not(.np-views-group)"),
  ];

  const keep = (): void => {
    const words = box.value.toLowerCase().split(/\s+/).filter(Boolean);
    let kept = 0;
    for (const row of rowsOf()) {
      const text = `${row.dataset.prefix ?? ""}${row.textContent ?? ""}`.toLowerCase();
      row.hidden = !words.every((word) => text.includes(word));
      if (!row.hidden) kept += 1;
    }
    // A group's header stands while one of its rows does.
    for (const header of body.querySelectorAll<HTMLTableRowElement>("tbody tr.np-views-group")) {
      header.hidden = [...(header.parentElement?.children ?? [])].every(
        (row) => row === header || (row as HTMLElement).hidden,
      );
    }
    shown = { ...shown, kept };
    count.textContent = words.length > 0 ? `${kept} of ${shown.rows} rows` : "";
    // The count is said once: beside the filter while its words keep rows, else in the readout.
    const total = `${shown.rows} ${shown.rows === 1 ? "row" : "rows"}`;
    line.set([said, words.length > 0 ? "" : total].filter(Boolean).join(" "));
  };
  box.addEventListener("input", keep);

  const mark = (scroll: boolean): void => {
    const wanted = new Set(picked);
    let first: HTMLTableRowElement | null = null;
    for (const row of rowsOf()) {
      const on = row.dataset.key !== undefined && wanted.has(row.dataset.key);
      if (on) {
        row.dataset.picked = "";
        row.setAttribute("aria-current", "true");
        first ??= row;
      } else {
        delete row.dataset.picked;
        row.removeAttribute("aria-current");
      }
    }
    if (scroll && first && !first.hidden) first.scrollIntoView({ block: "nearest" });
  };

  const pick = (row: HTMLTableRowElement): void => {
    const name = scene?.writes?.pick;
    const key = row.dataset.key;
    if (!name || key === undefined) return;
    pickedHere = key;
    void workbench.server
      .write(name, { ...(scene?.context ?? {}), key })
      .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`));
  };

  body.addEventListener("click", (event) => {
    const row = (event.target as HTMLElement).closest<HTMLTableRowElement>("tr[data-key]");
    if (row && !(event.target as HTMLElement).closest("button")) pick(row);
  });
  // The arrows move between the rows kept, from the region or a row; Enter picks the row focused.
  body.addEventListener("keydown", (event) => {
    const rows = rowsOf().filter((row) => row.dataset.key !== undefined && !row.hidden);
    const at = rows.indexOf(document.activeElement as HTMLTableRowElement);
    if (event.key === "Enter" && at >= 0) {
      pick(rows[at]);
      event.preventDefault();
    } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      const next = rows[Math.min(rows.length - 1, Math.max(0, at + (event.key === "ArrowDown" ? 1 : at < 0 ? 0 : -1)))];
      if (next) {
        next.focus();
        event.preventDefault();
      }
    }
  });

  const source = new Source<"read", TableScene>(workbench, context, "read", (read) => {
    asked += 1;
    const mine = asked;
    void drawn(workbench, read).then((parts) => {
      // A scene read meanwhile draws in this one's place.
      if (mine !== asked) return;
      const focusedKey = (document.activeElement as HTMLElement | null)?.closest<HTMLElement>("tr[data-key]")?.dataset
        .key;
      scene = read;
      body.replaceChildren(...parts);
      body.setAttribute("aria-label", read.title || context.subject.title || "Table");
      if (read.writes?.pick) body.setAttribute("aria-describedby", keys.id);
      else body.removeAttribute("aria-describedby");
      shown = { rows: read.rows.length, columns: read.columns.length, kept: read.rows.length };
      const ours = pickedHere;
      const head =
        ours !== null && (read.picked ?? []).includes(ours)
          ? rowsOf()
              .find((row) => row.dataset.key === ours)
              ?.querySelector("th")?.textContent
          : undefined;
      said = head ? `${head} picked.` : "";
      if (head) pickedHere = null;
      // A table with no row has nothing to filter.
      filter.hidden = !read.filter || read.rows.length === 0;
      if (!read.filter) box.value = "";
      keep();
      const next = read.picked ?? [];
      const moved = JSON.stringify(next) !== JSON.stringify(picked);
      picked = [...next];
      mark(moved);
      // The row focused before the read keeps the focus.
      if (focusedKey !== undefined) {
        rowsOf()
          .find((row) => row.dataset.key === focusedKey)
          ?.focus();
      }
      workbench.drawn(context.id);
    });
  });
  await source.read();

  return {
    probe() {
      return { ...shown, picked: [...picked] };
    },
    dispose() {
      source.dispose();
    },
  };
}
