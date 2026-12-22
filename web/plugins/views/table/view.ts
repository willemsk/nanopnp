// A table alone (D4): the scene its subject's source reads, drawn as one table in a named, scrolling
// region the keys reach. Each cell is a sentence, its mathematics set by the workbench, or a plain text
// where it holds no `$`; every number in it is the server's text. A table with no row says its first
// note in its place. A keyed row picked by a click, or by Enter once the arrows reach it, is written with
// its key; the rows the scene picks are marked, the first scrolled into view. A filter's words keep the
// rows that hold each. A row's head, its first cell, a column's head and a short text stay on one line (WB-84).
// A scene's groups stand each over its rows as a small header, a row's head showing the rest of its path (WB-102).
// A column's head sorts the rows within each group, ascending, descending and as read, by the scene's values where
// the column holds them, else by text; a group's header folds its rows (WB-106). The sort, the folds and the scroll
// stand through every read and the filter. The table copies as CSV and as LaTeX (WB-112). A keyed row's cell the
// scene edits holds a box of its text: Enter, or leaving it changed, writes the text as typed with the row's key and
// the cell's field, and Escape gives back the text read; a refusal marks the box and is said until the next read.

import type { TableScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { copyButton, copyText, csv, frame, readout, rules, strip, tabular } from "../chrome";
import { sentence } from "../sentence";
import { Source } from "../source";
import { reasonOf } from "../words";

// A button scrolled into view keeps its focus ring, 2 px wide and 1 px off it, inside the table.
const RING_PX = 4;

// A body shorter than this, about six rows, gives the caption's line to the rows: the view's tab says the title.
const SHORT_PX = 160;

const RULES = `
/* The body is the container a name's cell measures its room against. */
.np-views-table-body { overflow: auto; container-type: inline-size; }
.np-views-table-body:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet { border-collapse: collapse; margin: var(--gap) var(--pad); font-family: var(--font-ui); }
.np-views-sheet caption { padding: var(--gap) var(--pad); text-align: start; font-weight: 600; }
[data-short] > .np-views-sheet { margin-block: 0; }
[data-short] > .np-views-sheet caption {
  position: absolute; width: 1px; height: 1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;
}
/* A name is whole while it takes under half the view's width; past that the ellipsis cuts it. */
.np-views-sheet .np-views-name { white-space: nowrap; max-width: max(16em, 50cqi); }
.np-views-name-line { display: flex; align-items: center; gap: 4px; min-width: 0; }
.np-views-sheet tr:not(:hover, :focus-within) .np-views-icon-button { opacity: 0; }
.np-views-name-line > code { min-width: 0; overflow: hidden; text-overflow: ellipsis; font-family: var(--font-num); }
.np-views-sheet th, .np-views-sheet td {
  padding: 2px var(--pad); text-align: start; vertical-align: baseline; border-bottom: 1px solid var(--line);
}
.np-views-sheet thead th { position: sticky; top: 0; background: var(--panel); color: var(--muted); font-weight: 600; vertical-align: middle; }
.np-views-sheet tbody th { font-weight: 400; white-space: nowrap; }
/* A column of numbers: end-aligned, each figure as wide as the next. */
.np-views-sheet .np-views-num { text-align: end; font-variant-numeric: tabular-nums; }
/* A column's head is a button that sorts; its arrow shows how, out of its name, which aria-sort says. */
.np-views-sheet thead th > button {
  display: inline-flex; align-items: center; gap: 4px; min-height: var(--target-min, 24px); padding: 0;
  border: 0; background: none; color: inherit; font: inherit; cursor: pointer;
}
.np-views-sheet thead th.np-views-num > button { flex-direction: row-reverse; }
.np-views-sheet thead th > button::after { content: ""; width: 1em; text-align: center; }
.np-views-sheet thead th[aria-sort="ascending"] > button::after { content: "▲"; content: "▲" / ""; font-size: 0.75em; }
.np-views-sheet thead th[aria-sort="descending"] > button::after { content: "▼"; content: "▼" / ""; font-size: 0.75em; }
.np-views-sheet thead th > button:focus-visible,
.np-views-sheet tr.np-views-group button:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px;
}
/* A folded group's rows stand hidden under its header, whatever the filter keeps. */
.np-views-sheet tbody tr[data-folded] { display: none; }
.np-views-sheet thead th, .np-views-sheet .np-views-one-line { white-space: nowrap; }
.np-views-sheet tbody tr:nth-child(even of :not(.np-views-group)) { background: var(--bg); }
/* A group's header, small and on its rows' left edge; its rows' heads set in under it. */
.np-views-sheet tr.np-views-group th {
  padding-top: var(--gap); font-size: 0.85em; font-weight: 600; color: var(--muted); white-space: nowrap;
}
/* A group's header is a button that folds its rows, its chevron turned while they are shown. */
.np-views-sheet tr.np-views-group button {
  display: inline-flex; align-items: center; gap: 4px; min-height: var(--target-min, 24px); padding: 0;
  border: 0; background: none; color: inherit; font: inherit; cursor: pointer;
}
.np-views-sheet tr.np-views-group button::before { content: "▸"; content: "▸" / ""; display: inline-block; transition: transform 0.1s; }
.np-views-sheet tr.np-views-group button[aria-expanded="true"]::before { transform: rotate(90deg); }
.np-views-sheet tr[data-group] > th:first-child { padding-inline-start: calc(var(--pad) + 1em); }
/* A result out of date: its words are read out, and the mark stands for them. */
.np-views-outdated::after { content: " ↻"; content: " ↻" / ""; color: var(--warn); }
/* In a narrow area the cells close up, the text is a step smaller and a head's arrow stands in the room between two,
   so that a table of a few short columns fits its area. */
@container (width < 34rem) {
  .np-views-sheet { margin-inline: 0; font-size: min(var(--text-sm), 1em); }
  .np-views-sheet th, .np-views-sheet td { padding-inline: calc(var(--pad) / 2); }
  .np-views-sheet tr[data-group] > th:first-child { padding-inline-start: calc(var(--pad) / 2 + 1em); }
  /* A head's button fills its cell, so that a head of one character is still a target 24 px wide (WCAG 2.2 2.5.8). */
  .np-views-sheet thead th { padding-inline: 0; }
  .np-views-sheet thead th > button {
    gap: 0; min-width: var(--target-min, 24px); padding-inline: calc(var(--pad) / 2);
  }
  .np-views-sheet thead th > button::after { display: flex; width: 0; justify-content: flex-start; }
  .np-views-sheet thead th.np-views-num > button::after { justify-content: flex-end; }
}
/* The columns out of sight to the right, named in a button that scrolls to them: a scroll bar may not show. */
.np-views-table .np-views-bottom {
  display: flex; flex-wrap: wrap; align-items: center; border-top: 1px solid var(--line);
}
.np-views-table .np-views-readout { border-top: 0; }
.np-views-table-more {
  min-height: var(--target-min, 24px); margin-inline-start: auto; padding: 0 var(--pad); border: 0; background: none;
  color: var(--accent); font: inherit; text-align: end; text-decoration: underline; cursor: pointer;
}
.np-views-table-more[hidden] { display: none; }
.np-views-table-more:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
.np-views-sheet-note { margin: var(--gap) var(--pad); color: var(--muted); }
.np-views-table-body[data-picks] .np-views-sheet tr[data-key] { cursor: pointer; }
/* A number cell's box: end-aligned as its column, its figures as wide as each other, ten characters wide, as
   -12.345678, under WCAG's text spacing (letters 0.12 em apart) as well as without it. */
.np-views-sheet input.np-views-cell-box {
  width: calc(10ch + 1.2em + 10px); min-height: var(--target-min, 24px); box-sizing: border-box; padding: 0 4px; font: inherit;
  text-align: end; font-variant-numeric: tabular-nums; color: var(--ink); background: var(--bg);
  border: 1px solid var(--control-edge, var(--line)); border-radius: 4px;
}
.np-views-sheet input.np-views-cell-box:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
.np-views-sheet input.np-views-cell-box[aria-invalid="true"] { border-color: var(--err); color: var(--err); }
.np-views-sheet tr[data-key]:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet tbody tr[data-picked] { background: var(--sel); border-left: 3px solid var(--accent); }
.np-views-table-top { display: flex; flex-wrap: wrap; align-items: center; border-bottom: 1px solid var(--line); }
.np-views-table-top > .np-views-strip { border-bottom: 0; }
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

/** A cell of a result out of date: its last words, after the comma, are read out and drawn as a mark. */
function outdatedCell(cell: HTMLElement, text: string, tip: string | null): void {
  const at = text.lastIndexOf(", ");
  const words = document.createElement("span");
  words.className = "np-views-outdated";
  const read = document.createElement("span");
  read.className = "sr-only";
  read.textContent = at < 0 ? "" : text.slice(at);
  words.append(read);
  cell.replaceChildren(at < 0 ? text : text.slice(0, at), words);
  if (tip !== null) cell.title = tip;
}

/** A number cell: a box holding its text, named by its column and its row's head, its field the scene's. */
function numberCell(cell: HTMLElement, text: string, field: string, label: string): HTMLElement {
  const box = document.createElement("input");
  box.type = "text";
  box.inputMode = "decimal";
  box.className = "np-views-cell-box";
  box.value = text;
  box.dataset.field = field;
  box.dataset.read = text;
  box.setAttribute("aria-label", label);
  cell.append(box);
  return cell;
}

const RAISED = "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079";
/**
 * A number cell's text as it is sent. The cell shows a number as the workbench writes it, `−2.5 × 10⁻¹`; a reader
 * parses ASCII, so its U+2212 is sent as U+002D and a raised power of ten as `e` notation, `-2.5e-1`.
 */
function typedText(text: string): string {
  return text
    .replace(/\u2212/g, "-")
    .replace(
      /(?:([0-9.]+)\s*\u00d7\s*)?10(\u207b?)([\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)/g,
      (_whole, mantissa: string | undefined, minus: string, digits: string) =>
        `${mantissa ?? "1"}e${minus ? "-" : ""}${[...digits].map((digit) => RAISED.indexOf(digit)).join("")}`,
    );
}

/** A cell's text: its box's as typed, else its own. */
function cellText(cell: Element | undefined): string {
  if (cell === undefined) return "";
  return cell.querySelector<HTMLInputElement>("input[data-field]")?.value ?? cell.textContent ?? "";
}

/** A number cell's box, where the element is one. */
function boxOf(target: EventTarget | null): HTMLInputElement | null {
  return target instanceof HTMLInputElement && target.dataset.field !== undefined ? target : null;
}

/** The columns that hold a number of the scene's in a row at least: each sorts by them, its cells end-aligned. */
function valuedColumns(scene: TableScene): Set<number> {
  const found = new Set<number>();
  for (const row of scene.values ?? []) {
    row.forEach((value, index) => {
      if (value !== null) found.add(index);
    });
  }
  return found;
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
    const valued = valuedColumns(scene);
    scene.columns.forEach((column, index) => {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.dataset.column = String(index);
      if (valued.has(index)) cell.classList.add("np-views-num");
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = column;
      button.title = `Sort by ${column}: ascending, descending, then as read`;
      cell.append(button);
      headRow.append(cell);
    });
    head.append(headRow);
    const named = nameColumns(scene);
    const rows = await Promise.all(
      scene.rows.map(async (row, at) => {
        const element = document.createElement("tr");
        const group = scene.groups?.[at] ?? null;
        const tip = scene.tips?.[at] ?? null;
        const key = scene.keys?.[at];
        const head = (row[0] ?? "").replaceAll("$", "");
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
            if (valued.has(index)) cell.classList.add("np-views-num");
            const field = scene.edits?.[at]?.[index] ?? null;
            if (field !== null && typeof key === "string" && index > 0) {
              return Promise.resolve(numberCell(cell, text, field, `${scene.columns[index] ?? field} of ${head}`));
            }
            if (named.has(index)) return Promise.resolve(nameCell(cell, text, scene.columns[index] ?? "name", shown));
            if (!text.includes("$")) {
              cell.textContent = shown;
              if (shown !== text && tip === null) cell.title = text;
              // A value, a name or a short phrase stays on one line, the table scrolling; a long text wraps (WB-84).
              if (text.length <= ONE_LINE_CHARS) cell.classList.add("np-views-one-line");
              if (scene.outdated?.[at] === index) outdatedCell(cell, text, tip);
              return Promise.resolve(cell);
            }
            return sentence(workbench, cell, text);
          }),
        );
        element.append(...cells);
        element.dataset.index = String(at);
        if (group !== null) element.dataset.group = group;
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
          const fold = document.createElement("button");
          fold.type = "button";
          fold.textContent = group;
          fold.setAttribute("aria-expanded", "true");
          cell.append(fold);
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
  const { body, top, bottom, stale } = frame(element, "table");
  const line = readout();
  // The columns past the right edge, named, and the way to them: many a system hides a scroll bar until it is used.
  const more = document.createElement("button");
  more.type = "button";
  more.className = "np-views-table-more";
  more.hidden = true;
  bottom.append(line.element, more);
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
  // A number cell's keys, and a refusal of its text, said by its box.
  const hint = document.createElement("p");
  hint.id = `np-views-table-hint-${tables}`;
  hint.hidden = true;
  hint.textContent = "Enter writes the number typed; Escape gives back the number read.";
  const refusal = document.createElement("p");
  refusal.id = `np-views-table-refusal-${tables}`;
  refusal.hidden = true;
  element.append(keys, hint, refusal);

  let shown = { rows: 0, columns: 0, kept: 0 };
  let asked = 0;
  let scene: TableScene | null = null;
  let picked: string[] = [];
  // The key of the row this table last picked, said once the scene marks it.
  let pickedHere: string | null = null;
  // The readout's words of the row this table picked, said before the count.
  let said = "";
  // The refusal of a number cell's text, said first until the next read.
  let refused = "";
  // While a read replaces the body, a box taken out of it writes nothing.
  let drawing = false;

  // The sort, a column and its way, and the groups folded, kept for the browser tab.
  type Sort = { column: number; way: "ascending" | "descending" } | null;
  const sortKey = `table-sort:${context.id}`;
  const foldKey = `table-folds:${context.id}`;
  let sort = (workbench.state.get(sortKey) as Sort | undefined) ?? null;
  const folded = new Set((workbench.state.get(foldKey) as string[] | undefined) ?? []);
  let draws = 0;

  // The rows' texts as shown: the order the sort gives, the rows the filter keeps and no fold hides.
  const shownTexts = (): string[][] => {
    if (scene === null) return [];
    const rows = scene.rows;
    return rowsOf()
      .filter((row) => !row.hidden && row.dataset.folded === undefined)
      .map((row) => rows[Number(row.dataset.index)] ?? []);
  };
  const tools = strip("Table tools", [
    {
      id: "copy-csv",
      icon: "copy-csv",
      label: "Copy CSV",
      hint: "the rows shown, their mathematics as written",
      run: (button) =>
        void copyText(
          scene === null
            ? ""
            : csv([scene.columns, ...shownTexts().map((row) => row.map((text) => text.replaceAll("$", "")))]),
          button,
        ),
    },
    {
      id: "copy-latex",
      icon: "copy-latex",
      label: "Copy LaTeX",
      hint: "the rows shown as LaTeX's tabular",
      run: (button) => void copyText(scene === null ? "" : tabular(scene.columns, shownTexts()), button),
    },
  ]);
  tools.enable(false);
  const bar = document.createElement("div");
  bar.className = "np-views-table-top";
  top.append(bar);
  bar.append(tools.element);

  const past = (): void => {
    const edge = body.getBoundingClientRect().left + body.clientLeft + body.clientWidth;
    const range = document.createRange();
    const cut = (cell: Element | undefined): boolean => {
      if (cell === undefined) return false;
      range.selectNodeContents(cell);
      return range.getBoundingClientRect().right > edge + 1;
    };
    // A column whose padding or whose arrow's room alone is past the edge hides none of its text.
    const out = [...body.querySelectorAll<HTMLTableCellElement>("thead th[data-column]")]
      .filter((head) => head.getBoundingClientRect().right > edge + 1)
      .filter((head) => {
        const label = head.querySelector("button")?.firstChild;
        if (label) range.selectNode(label);
        const heading = label != null && range.getBoundingClientRect().right > edge + 1;
        return heading || rowsOf().some((row) => cut(row.cells[head.cellIndex]));
      })
      .map((head) => head.textContent ?? "");
    // Pressed, the button leaves once its columns show: the focus stays in the table (WCAG 2.2 2.4.3).
    if (out.length === 0 && document.activeElement === more) body.focus({ preventScroll: true });
    more.hidden = out.length === 0;
    const words = `More columns: ${out.join(", ")}`;
    if (out.length > 0 && more.textContent !== words) more.textContent = words;
  };
  more.addEventListener("click", () => {
    body.scrollLeft = body.scrollWidth;
    past();
  });
  body.addEventListener("scroll", past, { passive: true });
  const sized = new ResizeObserver(() => {
    body.toggleAttribute("data-short", body.clientHeight < SHORT_PX);
    past();
  });
  sized.observe(body);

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
  bar.append(filter);

  const rowsOf = (): HTMLTableRowElement[] => [
    ...body.querySelectorAll<HTMLTableRowElement>("tbody tr:not(.np-views-group)"),
  ];

  const keep = (): void => {
    const words = box.value.toLowerCase().split(/\s+/).filter(Boolean);
    let kept = 0;
    for (const row of rowsOf()) {
      const text = `${row.dataset.prefix ?? ""}${[...row.cells].map(cellText).join("")}`.toLowerCase();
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
    line.set([refused, said, words.length > 0 ? "" : total].filter(Boolean).join(" "));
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

  // A number cell's text, written as typed with its row's key and its field; a refusal marks the box and is said.
  const describe = (box: HTMLInputElement, reason: string | null): void => {
    if (reason === null) box.removeAttribute("aria-invalid");
    else box.setAttribute("aria-invalid", "true");
    refusal.textContent = reason ?? "";
    box.setAttribute("aria-describedby", reason === null ? hint.id : `${refusal.id} ${hint.id}`);
    refused = reason === null ? "" : `Refused: ${reason}`;
    keep();
  };
  const edit = (box: HTMLInputElement): void => {
    const name = scene?.writes?.edit;
    const key = box.closest<HTMLElement>("tr[data-key]")?.dataset.key;
    const field = box.dataset.field;
    if (!name || key === undefined || field === undefined) return;
    box.dataset.sent = box.value;
    const value = typedText(box.value);
    void workbench.server.write(name, { ...(scene?.context ?? {}), key, field, value }).then(
      () => {
        if (box.isConnected && box.getAttribute("aria-invalid") === "true") describe(box, null);
      },
      (error: unknown) => {
        if (box.isConnected) describe(box, reasonOf(error));
      },
    );
  };
  // Text pasted on the table, out of a cell's box, is sent to the scene's `paste`, as rows copied from a spreadsheet
  // onto an outline's *Vertices*.
  const pasted = (event: ClipboardEvent): void => {
    const name = scene?.writes?.paste;
    if (!name || boxOf(event.target) !== null) return;
    const text = event.clipboardData?.getData("text/plain") ?? "";
    event.preventDefault();
    if (text.trim() === "") {
      line.set("The clipboard holds no text to paste.");
      return;
    }
    void workbench.server.write(name, { ...(scene?.context ?? {}), text }).then(
      () => line.set("The pasted rows are placed."),
      (error: unknown) => line.set(`Refused: ${reasonOf(error)}`),
    );
  };
  element.addEventListener("paste", pasted);
  body.addEventListener("focusout", (event) => {
    const box = boxOf(event.target);
    if (drawing || box === null || !box.isConnected) return;
    if (box.value !== box.dataset.read && box.value !== box.dataset.sent) edit(box);
  });

  // Order each group's rows by the sort: by the scene's values where both rows hold one, a row with none after,
  // else by text, figures as numbers; as read where there is no sort.
  const order = (): void => {
    if (scene === null) return;
    const values = scene.values ?? [];
    for (const cell of body.querySelectorAll<HTMLTableCellElement>("thead th[data-column]")) {
      const on = sort !== null && Number(cell.dataset.column) === sort.column;
      if (on && sort !== null) cell.setAttribute("aria-sort", sort.way);
      else cell.removeAttribute("aria-sort");
    }
    for (const group of body.querySelectorAll<HTMLTableSectionElement>("tbody")) {
      const rows = [...group.querySelectorAll<HTMLTableRowElement>(":scope > tr:not(.np-views-group)")];
      const index = (row: HTMLTableRowElement): number => Number(row.dataset.index);
      const sorted = [...rows].sort((a, b) => {
        if (sort === null) return index(a) - index(b);
        const { column, way } = sort;
        const sign = way === "ascending" ? 1 : -1;
        const va = values[index(a)]?.[column] ?? null;
        const vb = values[index(b)]?.[column] ?? null;
        if (va !== null && vb !== null && va !== vb) return sign * (va - vb);
        if ((va === null) !== (vb === null)) return va === null ? 1 : -1;
        const ta = cellText(a.cells[column]);
        const tb = cellText(b.cells[column]);
        return sign * ta.localeCompare(tb, undefined, { numeric: true }) || index(a) - index(b);
      });
      group.append(...sorted);
    }
  };

  // Fold each group's rows as `folded` says, and say so at its header.
  const fold = (): void => {
    for (const header of body.querySelectorAll<HTMLTableRowElement>("tbody tr.np-views-group")) {
      const name = header.dataset.header ?? "";
      const shut = folded.has(name);
      header.querySelector("button")?.setAttribute("aria-expanded", String(!shut));
      for (const row of header.parentElement?.querySelectorAll<HTMLTableRowElement>(":scope > tr") ?? []) {
        if (row === header) continue;
        if (shut) row.dataset.folded = "";
        else delete row.dataset.folded;
      }
    }
  };

  body.addEventListener("click", (event) => {
    const target = event.target as HTMLElement;
    const head = target.closest<HTMLTableCellElement>("thead th[data-column]");
    if (head && target.closest("button")) {
      const column = Number(head.dataset.column);
      sort =
        sort === null || sort.column !== column
          ? { column, way: "ascending" }
          : sort.way === "ascending"
            ? { column, way: "descending" }
            : null;
      workbench.state.set(sortKey, sort);
      order();
      return;
    }
    const header = target.closest<HTMLTableRowElement>("tr.np-views-group");
    if (header && target.closest("button")) {
      const name = header.dataset.header ?? "";
      if (folded.has(name)) folded.delete(name);
      else folded.add(name);
      workbench.state.set(foldKey, [...folded]);
      fold();
      return;
    }
    const row = target.closest<HTMLTableRowElement>("tr[data-key]");
    if (row && !target.closest("button, input")) pick(row);
  });
  // A head's button sits in a sticky cell, which Chromium leaves partly out of the scrolled table when it takes the
  // focus, its middle under the area's edge (WCAG 2.2 2.4.11): the table scrolls it into view along the row.
  body.addEventListener("focusin", (event) => {
    const target = event.target as HTMLElement;
    if (!target.matches("thead button, tr.np-views-group button")) return;
    const box = target.getBoundingClientRect();
    const left = body.getBoundingClientRect().left + body.clientLeft;
    const right = left + body.clientWidth;
    if (box.left < left) body.scrollLeft -= left - box.left + RING_PX;
    else if (box.right > right) body.scrollLeft += box.right - right + RING_PX;
  });
  // The arrows move between the rows kept, from the region or a row; Enter picks the row focused.
  body.addEventListener("keydown", (event) => {
    // In a number cell's box, the keys edit its text: Enter writes it and Escape gives back the text read.
    const box = boxOf(event.target);
    if (box !== null) {
      if (event.key === "Enter") {
        edit(box);
        event.preventDefault();
      } else if (event.key === "Escape") {
        box.value = box.dataset.read ?? "";
        delete box.dataset.sent;
        describe(box, null);
        event.preventDefault();
        event.stopPropagation();
      }
      return;
    }
    const rows = rowsOf().filter(
      (row) => row.dataset.key !== undefined && !row.hidden && row.dataset.folded === undefined,
    );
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
      // A focused box keeps the focus, and any text typed and not yet written, through the read.
      const focusedBox = boxOf(document.activeElement);
      const kept =
        focusedBox === null || !body.contains(focusedBox)
          ? null
          : {
              field: focusedBox.dataset.field,
              typed:
                focusedBox.value !== focusedBox.dataset.read && focusedBox.value !== focusedBox.dataset.sent
                  ? focusedBox.value
                  : null,
            };
      scene = read;
      stale(read.stale);
      // The scroll stands through the read, as the sort and the folds do.
      const { scrollTop, scrollLeft } = body;
      drawing = true;
      body.replaceChildren(...parts);
      drawing = false;
      refused = "";
      refusal.textContent = "";
      for (const box of body.querySelectorAll<HTMLInputElement>("input[data-field]")) {
        box.setAttribute("aria-describedby", hint.id);
      }
      order();
      fold();
      body.scrollTop = scrollTop;
      body.scrollLeft = scrollLeft;
      tools.enable(read.rows.length > 0);
      body.setAttribute("aria-label", read.title || context.subject.title || "Table");
      if (read.writes?.pick) {
        body.setAttribute("aria-describedby", keys.id);
        body.dataset.picks = "";
      } else {
        body.removeAttribute("aria-describedby");
        delete body.dataset.picks;
      }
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
      past();
      const next = read.picked ?? [];
      const moved = JSON.stringify(next) !== JSON.stringify(picked);
      picked = [...next];
      mark(moved);
      // The row focused before the read keeps the focus, or the box focused its row's box of the same field.
      if (focusedKey !== undefined) {
        const row = rowsOf().find((each) => each.dataset.key === focusedKey);
        const box =
          kept === null
            ? null
            : ([...(row?.querySelectorAll<HTMLInputElement>("input[data-field]") ?? [])].find(
                (each) => each.dataset.field === kept.field,
              ) ?? null);
        if (box !== null && kept !== null) {
          if (kept.typed !== null) box.value = kept.typed;
          box.focus();
        } else row?.focus();
      }
      draws += 1;
      workbench.drawn(context.id);
    });
  });
  await source.read();

  return {
    probe() {
      return { ...shown, picked: [...picked], draws, sort, folded: [...folded] };
    },
    dispose() {
      element.removeEventListener("paste", pasted);
      sized.disconnect();
      source.dispose();
    },
  };
}
