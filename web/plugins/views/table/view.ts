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
// A row may hold rows of its own, set in under it on a guide line (WB-83): its head is a button that asks the server
// to show or hide them, as Right and Left on the row do; the sort keeps them under it and the filter keeps it while
// one of them stands. The rows are data, and the page holds those near the visible ones alone where more than
// WINDOW_ROWS are shown, a space above and below standing for the rest: each is then one line, its cells' texts whole
// in their tooltips. The sort, the filter, the copies, the arrows and the pick act on every row, drawn or not.
// The right edge of each column's head is a grip that sets the column's width (WB-143), by a drag or by Left and Right;
// a double click, or Enter, widens the column to its longest text, then gives its width back. A width set keeps every
// other column's, stands through every read and ends with the page. A command does the same for every column. A scene
// that asks to `fit` shares the view's width among its columns, so that all stand in sight, a longer text cut with an
// ellipsis and whole in its tooltip.

import type { TableScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import {
  copyButton,
  copyText,
  csv,
  exportMenu,
  frame,
  nextButton,
  nextHeld,
  readout,
  rules,
  strip,
  typedText,
} from "../chrome";
import { tabular } from "../latex";
import { sentence } from "../sentence";
import { Source } from "../source";
import { reasonOf } from "../words";

// A button scrolled into view keeps its focus ring, 2 px wide and 1 px off it, inside the table.
const RING_PX = 4;

// A body shorter than this, about six rows, gives the caption's line to the rows: the view's tab says the title.
const SHORT_PX = 160;

// Above this many rows shown, the page holds those within MARGIN_ROWS of the visible ones alone.
const WINDOW_ROWS = 200;
const MARGIN_ROWS = 30;

// The rows out of a long table's page that are drawn to measure a column's longest text: those whose plain text is widest.
const WIDEST_ROWS = 8;
// A row's height until one is drawn and measured.
const ROW_PX = 24;

// A column is never set narrower or wider than these, and a key moves its edge by STEP_PX.
const LEAST_PX = 48;
const MOST_PX = 4000;
const STEP_PX = 16;

// The widths set, in px, by the view and by the column's place and name, until the page is loaded again.
const WIDTHS = new Map<string, Map<string, number>>();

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
.np-views-sheet tr.np-views-group button:focus-visible,
.np-views-sheet .np-views-opens:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px;
}
/* A folded group's rows stand hidden under its header, whatever the filter keeps. */
.np-views-sheet tbody tr[data-folded] { display: none; }
.np-views-sheet thead th, .np-views-sheet .np-views-one-line { white-space: nowrap; }
.np-views-sheet tbody tr[data-even] { background: var(--bg); }
/* A group's header, small and on its rows' left edge; its rows' heads set in under it. */
.np-views-sheet tr.np-views-group th {
  padding-top: var(--gap); font-size: 0.85em; font-weight: 600; color: var(--muted); white-space: nowrap;
}
/* A group's header, and the head of a row with rows of its own, is a button that hides and shows them, its chevron
   turned while they are shown. */
.np-views-sheet tr.np-views-group button, .np-views-sheet .np-views-opens {
  display: inline-flex; align-items: center; gap: 4px; min-height: var(--target-min, 24px); padding: 0;
  border: 0; background: none; color: inherit; font: inherit; cursor: pointer;
}
.np-views-sheet tr.np-views-group button::before, .np-views-sheet .np-views-opens::before { content: "▸"; content: "▸" / ""; display: inline-block; transition: transform var(--motion-fast) var(--ease); }
.np-views-sheet tr.np-views-group button[aria-expanded="true"]::before,
.np-views-sheet .np-views-opens[aria-expanded="true"]::before { transform: rotate(90deg); }
/* The name gives way to the columns beside it, down to a few words, before the table scrolls. */
.np-views-opens-name {
  display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 1; min-width: 8em; overflow: hidden;
  overflow-wrap: anywhere; text-align: start; white-space: normal;
}
.np-views-sheet { --set-in: var(--pad); }
.np-views-sheet tr[data-group] { --set-in: calc(var(--pad) + 1em); }
.np-views-sheet tr[data-group] > th:first-child { padding-inline-start: var(--set-in); }
/* A row under another is set in on a guide line under its parent's chevron. */
.np-views-sheet tr[data-level="1"] > th:first-child {
  padding-inline-start: calc(var(--set-in) + 1.5em);
  background: linear-gradient(var(--line-strong, var(--line)), var(--line-strong, var(--line))) calc(var(--set-in) + 0.5em) 0 / 1px 100% no-repeat;
}
/* The rows drawn in a window: each on one line and as high as the next, a cell cut with an ellipsis. */
.np-views-sheet[data-windowed] tbody :is(th, td) {
  box-sizing: border-box; height: calc(var(--target-min, 24px) + 5px); max-width: max(16em, 50cqi);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap; vertical-align: middle;
}
.np-views-sheet[data-windowed] thead th { box-sizing: border-box; }
.np-views-sheet[data-windowed] tbody tr.np-views-space > td { height: 0; padding: 0; border: 0; }
.np-views-table-body:has(> [data-windowed]) { overflow-anchor: none; }
/* The grip at a head's right edge, over the room its cell leaves there. */
.np-views-grip {
  position: absolute; inset-block: 0; inset-inline-end: 0; width: 12px; cursor: col-resize; touch-action: none;
  user-select: none;
}
.np-views-grip::after {
  content: ""; position: absolute; inset-block: 25%; inset-inline-end: 0; width: 1px; background: var(--control-edge, var(--line));
}
.np-views-grip:hover::after, .np-views-grip:focus-visible::after, [data-sizing] .np-views-grip[data-held]::after {
  inset-block: 0; width: 3px; background: var(--accent);
}
.np-views-grip:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-table-body[data-sizing], .np-views-table-body[data-sizing] * { cursor: col-resize; user-select: none; }
/* Its columns' widths set: a text longer than its column is cut with an ellipsis. */
.np-views-sheet[data-sized] { table-layout: fixed; }
.np-views-sheet[data-sized] tbody :is(th, td) { max-width: none; }
.np-views-sheet[data-sized] tbody :is(th, td):not(:has(> input)) { overflow: hidden; text-overflow: ellipsis; }
.np-views-sheet[data-sized="fit"] tbody :is(th, td) { white-space: nowrap; }
.np-views-sheet[data-sized] :is(thead th > button, .np-views-opens) {
  max-width: 100%; outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet[data-sized] thead th > button > span { min-width: 0; overflow: hidden; text-overflow: ellipsis; }
.np-views-sheet[data-sized] .np-views-opens-name { min-width: 0; }
/* The copy a column's longest text is measured on: no name is cut, and no text wraps where the table's own do not. */
.np-views-sheet[data-whole] { visibility: hidden; }
.np-views-sheet[data-whole] tbody :is(th, td) { max-width: none; }
.np-views-sheet[data-whole="line"] tbody :is(th, td) { white-space: nowrap; }
.np-views-sheet[data-whole] .np-views-opens-name { display: block; white-space: nowrap; }
/* A row the keys reach stands clear of the sticky heads (WCAG 2.2 2.4.11). */
.np-views-sheet tbody tr { scroll-margin-top: calc(var(--target-min, 24px) + 6px); }
/* A result out of date: its words are read out, and the mark stands for them. */
.np-views-outdated::after { content: " ↻"; content: " ↻" / ""; color: var(--warn); }
/* In a narrow area the cells close up, the text is a step smaller and a head's arrow stands in the room between two,
   so that a table of a few short columns fits its area. */
@container (width < 34rem) {
  .np-views-sheet { margin-inline: 0; font-size: min(var(--text-sm), 1em); }
  .np-views-sheet th, .np-views-sheet td { padding-inline: calc(var(--pad) / 2); }
  .np-views-sheet { --set-in: calc(var(--pad) / 2); }
  .np-views-sheet tr[data-group] { --set-in: calc(var(--pad) / 2 + 1em); }
  .np-views-sheet tr[data-group] > th:first-child { padding-inline-start: var(--set-in); }
  .np-views-sheet tr[data-level="1"] > th:first-child { padding-inline-start: calc(var(--set-in) + 1.5em); }
  /* A head's button fills its cell, so that a head of one character is still a target 24 px wide (WCAG 2.2 2.5.8). */
  .np-views-sheet thead th { padding-inline: 0; min-width: calc(var(--target-min, 24px) + 8px); }
  /* The grip leaves such a head's button 24 px clear of it. */
  .np-views-grip { width: 8px; }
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

const KEYS = "Up and down arrows, Home and End move between the rows. Enter picks the row.";
const OPEN_KEYS = " Right and left arrows show and hide a row's own rows.";

const GRIP_KEYS =
  "Drag, or press the left and right arrows, to set the column's width. Double-click, or press Enter, to show its " +
  "longest text whole, and again to give the width back.";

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

/** A run of rows of one group, a body of the table of its own; its rows' places in the scene, as read. */
interface Run {
  group: string | null;
  body: HTMLTableSectionElement;
  header: HTMLTableRowElement | null;
  rows: number[];
}

/** A scene's table: its heads drawn, its rows held as data and each drawn once it is asked for. */
interface Sheet {
  scene: TableScene;
  /** What the view's body holds: the table, or the first note where it has no row, then the other notes. */
  parts: HTMLElement[];
  table: HTMLTableElement | null;
  runs: Run[];
  /** Each row's parent's place, itself for a row under none. */
  parents: number[];
  /** The rows drawn so far, by their place in the scene. */
  drawn: Map<number, HTMLTableRowElement>;
  /** Draw the row at a place, or return it as drawn. */
  row: (at: number) => HTMLTableRowElement;
  /** Settles once the mathematics of what is drawn is set. */
  settled: () => Promise<unknown>;
}

/** A row's text at a column: its box's as typed, else the scene's. */
function textAt(sheet: Sheet, at: number, column: number): string {
  const text = sheet.scene.rows[at]?.[column] ?? "";
  if ((sheet.scene.edits?.[at]?.[column] ?? null) === null) return text;
  return sheet.drawn.get(at)?.cells[column]?.querySelector<HTMLInputElement>("input[data-field]")?.value ?? text;
}

/** A table's heads: each a button that sorts by its column, and a grip that sets the column's width. */
function headsOf(scene: TableScene, valued: Set<number>, ids: string): HTMLTableSectionElement {
  const head = document.createElement("thead");
  const row = document.createElement("tr");
  scene.columns.forEach((column, index) => {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.dataset.column = String(index);
    if (valued.has(index)) cell.classList.add("np-views-num");
    const button = document.createElement("button");
    button.type = "button";
    button.id = `${ids}-head-${index}`;
    const label = document.createElement("span");
    label.textContent = column;
    button.append(label);
    button.title = `Sort by ${column}: ascending, descending, then as read`;
    const grip = document.createElement("span");
    grip.className = "np-views-grip";
    grip.tabIndex = 0;
    grip.setAttribute("role", "separator");
    grip.setAttribute("aria-orientation", "vertical");
    grip.setAttribute("aria-label", `Width of ${column || `column ${index + 1}`}`);
    grip.setAttribute("aria-valuemin", String(LEAST_PX));
    grip.setAttribute("aria-valuemax", String(MOST_PX));
    grip.setAttribute("aria-valuenow", String(LEAST_PX));
    grip.title = GRIP_KEYS;
    // The column is named by its own words alone, not by its grip's too.
    cell.setAttribute("aria-labelledby", button.id);
    cell.append(button, grip);
    row.append(cell);
  });
  head.append(row);
  return head;
}

/** The header of a group's rows: a button that folds them. */
function groupHeader(group: string, columns: number): HTMLTableRowElement {
  const header = document.createElement("tr");
  header.className = "np-views-group";
  header.dataset.header = group;
  const cell = document.createElement("th");
  cell.scope = "rowgroup";
  cell.colSpan = columns;
  const fold = document.createElement("button");
  fold.type = "button";
  fold.textContent = group;
  cell.append(fold);
  header.append(cell);
  return header;
}

/** Lay out the scene: its table's heads and runs, or its first note where it has no row, then its other notes. */
function sheetOf(workbench: WorkbenchApi, scene: TableScene, hint: string): Sheet {
  const parts: HTMLElement[] = [];
  const pending: Promise<unknown>[] = [];
  const notes = [...scene.notes];
  const note = (text: string): void => {
    const said = document.createElement("p");
    said.className = "np-views-sheet-note";
    pending.push(sentence(workbench, said, text));
    parts.push(said);
  };
  const valued = valuedColumns(scene);
  const named = nameColumns(scene);
  const long = scene.rows.length > WINDOW_ROWS;
  const drawn = new Map<number, HTMLTableRowElement>();

  const draw = (at: number): HTMLTableRowElement => {
    const row = scene.rows[at] ?? [];
    const element = document.createElement("tr");
    const group = scene.groups?.[at] ?? null;
    const tip = scene.tips?.[at] ?? null;
    const key = scene.keys?.[at];
    const open = scene.opens?.[at] ?? null;
    const head = (row[0] ?? "").replaceAll("$", "");
    // What a row says of its own rows runs on over the cells it leaves empty at its end.
    const ends =
      open === null
        ? row.length - 1
        : Math.max(
            1,
            row.findLastIndex((text) => text !== ""),
          );
    row.slice(0, ends + 1).forEach((text, index) => {
      const cell = document.createElement(index === 0 ? "th" : "td");
      if (index === ends) cell.colSpan = Math.max(1, row.length - ends);
      element.append(cell);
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
      // In a long table every cell is cut to one line, its whole text its tooltip.
      if (long && cell.title === "") cell.title = text.replaceAll("$", "");
      if (valued.has(index)) cell.classList.add("np-views-num");
      const field = scene.edits?.[at]?.[index] ?? null;
      if (field !== null && typeof key === "string" && index > 0) {
        numberCell(cell, text, field, `${scene.columns[index] ?? field} of ${head}`)
          .querySelector("input")
          ?.setAttribute("aria-describedby", hint);
        return;
      }
      let holder: HTMLElement = cell;
      if (index === 0 && open !== null) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "np-views-opens";
        button.setAttribute("aria-expanded", String(open));
        const name = document.createElement("span");
        name.className = "np-views-opens-name";
        button.append(name);
        cell.append(button);
        holder = name;
        // Cut where the numbers of the rows beside it need the room.
        if (tip === null) cell.title = text.replaceAll("$", "");
      } else if (named.has(index)) {
        nameCell(cell, text, scene.columns[index] ?? "name", shown);
        return;
      }
      if (text.includes("$")) {
        pending.push(sentence(workbench, holder, text));
        return;
      }
      holder.textContent = shown;
      if (shown !== text && tip === null) cell.title = text;
      // A value, a name or a short phrase stays on one line, the table scrolling; a long text wraps (WB-84).
      if (text.length <= ONE_LINE_CHARS) cell.classList.add("np-views-one-line");
      if (scene.outdated?.[at] === index) outdatedCell(holder, text, tip);
    });
    element.dataset.index = String(at);
    if (group !== null) element.dataset.group = group;
    if (scene.levels?.[at] === 1) element.dataset.level = "1";
    if (typeof key === "string") {
      element.dataset.key = key;
      element.tabIndex = -1;
    }
    return element;
  };

  // A run of rows of one group is a body of its own, its header first; the rows in no group stand alone.
  const runs: Run[] = [];
  const parents: number[] = [];
  let table: HTMLTableElement | null = null;
  if (scene.rows.length === 0) {
    note(notes.shift() ?? "Nothing to list.");
    const next = nextButton(
      (id, args) => workbench.commands.execute(id, args),
      (text) => workbench.notify(text),
      scene.next,
    );
    if (next !== null) parts.push(next);
  } else {
    table = document.createElement("table");
    table.className = "np-views-sheet";
    const caption = document.createElement("caption");
    caption.textContent = scene.title;
    table.append(caption, headsOf(scene, valued, hint));
    scene.rows.forEach((_row, at) => {
      const group = scene.groups?.[at] ?? null;
      let run = runs.at(-1);
      if (run === undefined || run.group !== group) {
        const header = group === null ? null : groupHeader(group, scene.columns.length);
        run = { group, body: document.createElement("tbody"), header, rows: [] };
        runs.push(run);
      }
      run.rows.push(at);
      parents.push(scene.levels?.[at] === 1 ? (parents.at(-1) ?? at) : at);
    });
    parts.push(table);
  }
  for (const each of notes) note(each);
  return {
    scene,
    parts,
    table,
    runs,
    parents,
    drawn,
    row(at) {
      const held = drawn.get(at) ?? draw(at);
      drawn.set(at, held);
      return held;
    },
    settled: () => Promise.all(pending),
  };
}

/** Give `parent` these children in this order, moving none that stands in its place, so that a focus is kept. */
function place(parent: HTMLElement, children: HTMLElement[]): void {
  const wanted = new Set<Element>(children);
  for (const child of [...parent.children]) if (!wanted.has(child)) child.remove();
  let next = parent.firstElementChild;
  for (const child of children) {
    if (child === next) next = next.nextElementSibling;
    else parent.insertBefore(child, next);
  }
}

/** A row that stands for the rows not drawn above or below the window. */
function space(): { body: HTMLTableSectionElement; cell: HTMLTableCellElement } {
  const body = document.createElement("tbody");
  const row = document.createElement("tr");
  row.className = "np-views-space";
  row.setAttribute("aria-hidden", "true");
  const cell = document.createElement("td");
  row.append(cell);
  body.append(row);
  return { body, cell };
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
  keys.textContent = KEYS;
  // A number cell's keys, and a refusal of its text, said by its box.
  const hint = document.createElement("p");
  hint.id = `np-views-table-hint-${tables}`;
  hint.hidden = true;
  hint.textContent = "Enter writes the number typed. Escape gives back the number read.";
  const refusal = document.createElement("p");
  refusal.id = `np-views-table-refusal-${tables}`;
  refusal.hidden = true;
  element.append(keys, hint, refusal);

  let shown = { rows: 0, columns: 0, kept: 0 };
  let asked = 0;
  let sheet: Sheet | null = null;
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

  // The rows as the sort orders them and the filter keeps them, a line per row shown and per group's header: what the
  // arrows, the copies and the window read.
  type Line = { run: Run; at: number | null };
  let ordered = new Map<Run, number[]>();
  let kept: boolean[] = [];
  let lines: Line[] = [];
  let rowPx = ROW_PX;
  const sizes = WIDTHS.get(context.id) ?? new Map<string, number>();
  WIDTHS.set(context.id, sizes);
  let widths: number[] = [];
  const above = space();
  const below = space();
  // The key of the row the scroll took out of the page while it held the focus: the arrows go on from it.
  let left: string | null = null;

  const shownRows = (): number[] => lines.flatMap(({ at }) => (at === null ? [] : [at]));

  // The rows' texts as shown: the order the sort gives, the rows the filter keeps and no fold hides.
  const shownTexts = (): string[][] => shownRows().map((at) => sheet?.scene.rows[at] ?? []);
  const tools = strip("Table tools", [
    exportMenu([
      {
        id: "copy-csv",
        icon: "copy-csv",
        label: "Copy CSV",
        hint: "the rows shown, their mathematics as written",
        run: (button) =>
          void copyText(
            sheet === null
              ? ""
              : csv([sheet.scene.columns, ...shownTexts().map((row) => row.map((text) => text.replaceAll("$", "")))]),
            button,
          ),
      },
      {
        id: "copy-latex",
        icon: "copy-latex",
        label: "Copy LaTeX",
        hint: "the rows shown as LaTeX's tabular",
        run: (button) => void copyText(sheet === null ? "" : tabular(sheet.scene.columns, shownTexts()), button),
      },
    ]),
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
  body.addEventListener(
    "scroll",
    () => {
      if (sheet?.table?.hasAttribute("data-windowed")) paint();
      past();
    },
    { passive: true },
  );
  const sized = new ResizeObserver(() => {
    body.toggleAttribute("data-short", body.clientHeight < SHORT_PX);
    size();
    if (sheet?.table?.hasAttribute("data-windowed")) paint();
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

  // The rows in the page, those the filter or a fold hides among them.
  const rowsOf = (): HTMLTableRowElement[] => [...body.querySelectorAll<HTMLTableRowElement>("tbody tr[data-index]")];

  // Order two rows by the sort: by the scene's values where both rows hold one, a row with none after, else by text,
  // figures as numbers; as read where there is no sort.
  const compare = (from: Sheet, a: number, b: number): number => {
    if (sort === null) return a - b;
    const { column, way } = sort;
    const sign = way === "ascending" ? 1 : -1;
    const va = from.scene.values?.[a]?.[column] ?? null;
    const vb = from.scene.values?.[b]?.[column] ?? null;
    if (va !== null && vb !== null && va !== vb) return sign * (va - vb);
    if ((va === null) !== (vb === null)) return va === null ? 1 : -1;
    return sign * textAt(from, a, column).localeCompare(textAt(from, b, column), undefined, { numeric: true }) || a - b;
  };

  // Arrange a sheet's rows: each group's by the sort, a row's own under it, and those the filter's words keep.
  const arrange = (from: Sheet): void => {
    const words = box.value.toLowerCase().split(/\s+/).filter(Boolean);
    const { rows, columns } = from.scene;
    kept = rows.map((_row, at) => {
      if (words.length === 0) return true;
      const text = columns.map((_column, index) => textAt(from, at, index)).join(" ");
      return words.every((word) => text.toLowerCase().includes(word));
    });
    // A row stands while one of its own does.
    from.parents.forEach((parent, at) => {
      if (kept[at]) kept[parent] = true;
    });
    ordered = new Map(
      from.runs.map((run) => {
        const own = new Map<number, number[]>();
        for (const at of run.rows) {
          const parent = from.parents[at] ?? at;
          if (parent === at) own.set(at, []);
          else own.get(parent)?.push(at);
        }
        const by = (a: number, b: number): number => compare(from, a, b);
        return [run, [...own.keys()].sort(by).flatMap((at) => [at, ...(own.get(at) ?? []).sort(by)])];
      }),
    );
    lines = from.runs.flatMap((run) => {
      const stand = (ordered.get(run) ?? []).filter((at) => kept[at]);
      if (stand.length === 0) return [];
      const header: Line[] = run.header === null ? [] : [{ run, at: null }];
      const shut = run.group !== null && folded.has(run.group);
      return shut ? header : [...header, ...stand.map((at) => ({ run, at }))];
    });
  };

  // The lines the page holds at a scroll of `top`: all of them, or those near the visible ones where they are many.
  const span = (top: number): [number, number] => {
    if (shownRows().length <= WINDOW_ROWS) return [0, lines.length];
    const visible = Math.ceil(body.clientHeight / rowPx) + 1;
    const first = Math.min(Math.floor(top / rowPx), lines.length - visible);
    return [Math.max(0, first - MARGIN_ROWS), Math.min(lines.length, Math.max(0, first) + visible + MARGIN_ROWS)];
  };

  // Draw the lines of the page at a scroll of `top`, each with its place, its pick and its group's fold.
  const paint = (top = body.scrollTop, measured = false): void => {
    const table = sheet?.table ?? null;
    if (sheet === null || table === null) return;
    const from = sheet;
    const windowed = shownRows().length > WINDOW_ROWS;
    const [first, last] = span(top);
    const wanted = new Set(picked);
    const bodies: HTMLElement[] = [];
    const drawnIn = new Map<Run, HTMLTableRowElement[]>();
    const active = document.activeElement;
    if (from.scene.rows.length <= WINDOW_ROWS) {
      // A short table's rows all stand in the page, those not shown hidden.
      for (const run of from.runs) {
        const rows = (ordered.get(run) ?? []).map((at) => {
          const row = from.row(at);
          row.hidden = !kept[at];
          if (run.group !== null && folded.has(run.group)) row.dataset.folded = "";
          else delete row.dataset.folded;
          return row;
        });
        if (run.header !== null) {
          run.header.hidden = !(ordered.get(run) ?? []).some((at) => kept[at]);
          rows.unshift(run.header);
        }
        drawnIn.set(run, rows);
      }
    } else {
      for (const { run, at } of lines.slice(first, last)) {
        const row = at === null ? run.header : from.row(at);
        if (row !== null) drawnIn.set(run, [...(drawnIn.get(run) ?? []), row]);
      }
      // The row or group's header focused leaves the page: the table takes the focus, the arrows going on from a row.
      const focused = active?.closest<HTMLTableRowElement>("tr[data-index], tr.np-views-group") ?? null;
      if (focused !== null && body.contains(focused) && ![...drawnIn.values()].some((rows) => rows.includes(focused))) {
        body.focus({ preventScroll: true });
        left = focused.dataset.key ?? null;
      }
    }
    table.toggleAttribute("data-windowed", windowed);
    for (const [run, rows] of drawnIn) {
      run.header
        ?.querySelector("button")
        ?.setAttribute("aria-expanded", String(run.group === null || !folded.has(run.group)));
      place(run.body, rows);
      bodies.push(run.body);
    }
    if (windowed) {
      above.cell.style.height = `${first * rowPx}px`;
      below.cell.style.height = `${(lines.length - last) * rowPx}px`;
      bodies.unshift(above.body);
      bodies.push(below.body);
    }
    place(table, [...([...table.children] as HTMLElement[]).filter((part) => part.tagName !== "TBODY"), ...bodies]);
    // The place of each line, from 1, the heads' line the first; the page's own rows say it where they are all there.
    const head = table.tHead?.rows[0];
    if (windowed) {
      table.setAttribute("aria-rowcount", String(lines.length + 1));
      head?.setAttribute("aria-rowindex", "1");
    } else {
      table.removeAttribute("aria-rowcount");
      head?.removeAttribute("aria-rowindex");
    }
    lines.slice(first, last).forEach(({ run, at }, index) => {
      const row = at === null ? run.header : from.row(at);
      if (windowed) row?.setAttribute("aria-rowindex", String(first + index + 2));
      else row?.removeAttribute("aria-rowindex");
      if (at !== null) row?.toggleAttribute("data-even", (first + index) % 2 === 1);
    });
    for (const row of rowsOf()) {
      if (row.dataset.key !== undefined && wanted.has(row.dataset.key)) {
        row.dataset.picked = "";
        row.setAttribute("aria-current", "true");
      } else {
        delete row.dataset.picked;
        row.removeAttribute("aria-current");
      }
    }
    // The heads keep the widest a column was, so that the columns do not move as the rows drawn change; widths set
    // hold them already.
    const cells = table.dataset.sized === undefined ? [...(head?.cells ?? [])] : [];
    if (cells.length > 0 && (!windowed || widths.length !== cells.length)) widths = cells.map(() => 0);
    cells.forEach((cell, index) => {
      if (!windowed) cell.style.minWidth = "";
      else {
        widths[index] = Math.max(widths[index] ?? 0, cell.offsetWidth);
        cell.style.minWidth = `${widths[index]}px`;
      }
    });
    // The rows not drawn stand as high as the first one drawn, measured once a paint: the rows may differ by a hair.
    const height = windowed && !measured ? (rowsOf()[0]?.getBoundingClientRect().height ?? 0) : 0;
    if (height > 0 && Math.abs(height - rowPx) > 0.5) {
      rowPx = height;
      paint(top, true);
    }
  };

  // -- the columns' widths --

  const headCells = (): HTMLTableCellElement[] => [...(sheet?.table?.tHead?.rows[0]?.cells ?? [])];
  const widthKey = (at: number): string => `${at}:${sheet?.scene.columns[at] ?? ""}`;
  // The widths the table's texts ask for, measured before any is set.
  let own: number[] | null = null;

  // Lay the columns out by the widths set, the others at their own or, in a table that fits, at their share of the
  // view's width. A table with neither is laid out by the page. A view out of sight has no width to share yet.
  const size = (): void => {
    const table = sheet?.table ?? null;
    if (sheet === null || table === null || body.clientWidth === 0) return;
    const heads = headCells();
    const set = heads.map((_cell, at) => sizes.get(widthKey(at)));
    const fit = sheet.scene.fit === true;
    const had = table.querySelector("colgroup");
    if (!fit && set.every((each) => each === undefined)) {
      had?.remove();
      table.style.width = "";
      delete table.dataset.sized;
      own = null;
    } else {
      if (table.dataset.sized === undefined || own === null) {
        own = heads.map((cell) => Math.ceil(cell.getBoundingClientRect().width));
      }
      const { marginLeft, marginRight } = getComputedStyle(table);
      const room = body.clientWidth - Number.parseFloat(marginLeft) - Number.parseFloat(marginRight);
      // The first column, which names the row, takes four parts of the width to each other's three.
      const part = room / (3 * heads.length + 1);
      const drawn = heads.map((_cell, at) => {
        const share = Math.max(LEAST_PX, Math.floor(part * (at === 0 ? 4 : 3)));
        return set[at] ?? (fit ? share : (own?.[at] ?? LEAST_PX));
      });
      const columns = had ?? document.createElement("colgroup");
      columns.replaceChildren(
        ...drawn.map((width) => {
          const column = document.createElement("col");
          column.style.width = `${width}px`;
          return column;
        }),
      );
      if (had === null) table.tHead?.before(columns);
      table.style.width = `${drawn.reduce((sum, width) => sum + width, 0)}px`;
      table.dataset.sized = fit ? "fit" : "";
    }
    for (const cell of heads) {
      cell.querySelector(".np-views-grip")?.setAttribute("aria-valuenow", String(Math.round(cell.offsetWidth)));
    }
  };

  // A column of number boxes is never narrower than its widest box, so that no value is cut (WB-120).
  const setWidth = (at: number, width: number | null): void => {
    const boxed = sheet?.scene.edits?.some((row) => (row?.[at] ?? null) !== null) ?? false;
    const least = boxed ? (own?.[at] ?? headCells()[at]?.offsetWidth ?? LEAST_PX) : LEAST_PX;
    if (width === null) sizes.delete(widthKey(at));
    else sizes.set(widthKey(at), Math.round(Math.min(MOST_PX, Math.max(least, width))));
    size();
    past();
  };

  // The rows of a long table whose plain texts are the widest of a column, whether the page holds them or not.
  const widest = (from: Sheet, at: number): number[] => {
    const pen = document.createElement("canvas").getContext("2d");
    const cell = rowsOf()[0]?.cells[at];
    if (pen === null || cell === undefined) return [];
    pen.font = getComputedStyle(cell.querySelector("code") ?? cell).font;
    const long = from.scene.rows.map((row) => pen.measureText(row[at] ?? "").width);
    return [...long.keys()].sort((a, b) => (long[b] ?? 0) - (long[a] ?? 0)).slice(0, WIDEST_ROWS);
  };

  // The width at which each column's longest text stands whole, with its head, its arrows and its marks: that of a copy
  // of the table laid out with no width set.
  const wholes = (columns: number[]): number[] => {
    const table = sheet?.table ?? null;
    const head = table?.tHead ?? null;
    if (sheet === null || table === null || head === null) return [];
    const from = sheet;
    const windowed = table.hasAttribute("data-windowed");
    const rows = new Set(rowsOf());
    if (windowed) for (const at of columns.flatMap((column) => widest(from, column))) rows.add(from.row(at));
    const copy = table.cloneNode(false) as HTMLTableElement;
    delete copy.dataset.sized;
    copy.style.width = "";
    copy.dataset.whole = windowed || from.scene.fit ? "line" : "";
    const heads = head.cloneNode(true) as HTMLTableSectionElement;
    for (const cell of heads.rows[0]?.cells ?? []) cell.style.minWidth = "";
    const drawn = document.createElement("tbody");
    drawn.append(...[...rows].map((row) => row.cloneNode(true)));
    copy.append(heads, drawn);
    body.append(copy);
    const found = columns.map((at) => heads.rows[0]?.cells[at]?.getBoundingClientRect().width ?? 0);
    copy.remove();
    return found.map((width) => Math.max(LEAST_PX, Math.ceil(width)));
  };
  const toggleWidth = (at: number): void => setWidth(at, sizes.has(widthKey(at)) ? null : (wholes([at])[0] ?? null));
  // The command that does the same for every column at once.
  const unheard = workbench.bus.on("views:whole-columns", (view) => {
    if (view !== context.id) return;
    const wide = sizes.size > 0 ? [] : wholes(headCells().map((_cell, at) => at));
    sizes.clear();
    wide.forEach((width, at) => {
      sizes.set(widthKey(at), Math.min(MOST_PX, width));
    });
    size();
    past();
  });

  const gripOf = (target: EventTarget | null): { grip: HTMLElement; at: number } | null => {
    const grip = target instanceof Element ? target.closest<HTMLElement>(".np-views-grip") : null;
    const column = grip?.closest<HTMLElement>("th[data-column]")?.dataset.column;
    return grip === null || column === undefined ? null : { grip, at: Number(column) };
  };
  // A drag is followed on the page, not on the grip, which a read draws anew.
  let drag: { at: number; from: number; width: number; moved: boolean } | null = null;
  const dragged = (event: PointerEvent): void => {
    if (drag === null) return;
    const by = event.clientX - drag.from;
    // A press that hardly moves is a click, one of two that show the column whole.
    if (!drag.moved && Math.abs(by) < 3) return;
    drag.moved = true;
    setWidth(drag.at, drag.width + by);
  };
  const dropped = (): void => {
    drag = null;
    delete body.dataset.sizing;
    for (const grip of body.querySelectorAll<HTMLElement>(".np-views-grip[data-held]")) delete grip.dataset.held;
    document.removeEventListener("pointermove", dragged);
    document.removeEventListener("pointerup", dropped);
    document.removeEventListener("pointercancel", dropped);
  };
  body.addEventListener("pointerdown", (event) => {
    const held = gripOf(event.target);
    if (held === null || event.button !== 0) return;
    event.preventDefault();
    held.grip.focus({ preventScroll: true });
    drag = { at: held.at, from: event.clientX, width: headCells()[held.at]?.offsetWidth ?? 0, moved: false };
    held.grip.dataset.held = "";
    body.dataset.sizing = "";
    document.addEventListener("pointermove", dragged);
    document.addEventListener("pointerup", dropped);
    document.addEventListener("pointercancel", dropped);
  });
  body.addEventListener("dblclick", (event) => {
    const held = gripOf(event.target);
    if (held !== null) toggleWidth(held.at);
  });
  // A cell cut by its column's width shows its whole text as its tooltip.
  body.addEventListener("pointerover", (event) => {
    const cell = (event.target as Element).closest<HTMLTableCellElement>("[data-sized] tr[data-index] > :is(th, td)");
    if (cell === null || cell.title !== "" || cell.scrollWidth <= cell.clientWidth) return;
    const row = Number(cell.closest<HTMLElement>("tr")?.dataset.index);
    if (cell.querySelector("[title]") === null) {
      cell.title = (sheet?.scene.rows[row]?.[cell.cellIndex] ?? "").replaceAll("$", "");
    }
  });

  // Say the sort at its column's head.
  const heads = (): void => {
    for (const cell of body.querySelectorAll<HTMLTableCellElement>("thead th[data-column]")) {
      if (sort !== null && Number(cell.dataset.column) === sort.column) cell.setAttribute("aria-sort", sort.way);
      else cell.removeAttribute("aria-sort");
    }
  };

  // The count of the rows the filter keeps, and the readout's words.
  const tell = (): void => {
    const words = box.value.trim() !== "";
    shown = { ...shown, kept: kept.filter(Boolean).length };
    count.textContent = words ? `${shown.kept} of ${shown.rows} rows` : "";
    // The count is said once: beside the filter while its words keep rows, else in the readout.
    const total = `${shown.rows} ${shown.rows === 1 ? "row" : "rows"}`;
    line.set([refused, said, words ? "" : total].filter(Boolean).join(" "));
  };

  const redraw = (top?: number): void => {
    if (sheet === null) return;
    arrange(sheet);
    paint(top);
    tell();
  };
  box.addEventListener("input", () => redraw());

  // Bring the row at a place in the scene into view, drawing it first where the window does not hold it.
  const reveal = (at: number): HTMLTableRowElement | null => {
    const index = lines.findIndex((each) => each.at === at);
    if (sheet === null || index < 0) return null;
    const row = sheet.row(at);
    if (!row.isConnected) {
      body.scrollTop = index * rowPx - body.clientHeight / 2;
      paint();
    }
    row.scrollIntoView({ block: "nearest" });
    return row;
  };

  const pick = (row: HTMLTableRowElement): void => {
    const name = sheet?.scene.writes?.pick;
    const key = row.dataset.key;
    if (!name || key === undefined) return;
    pickedHere = key;
    void workbench.server
      .write(name, { ...(sheet?.scene.context ?? {}), key })
      .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`));
  };

  // Ask the server to show or hide a row's own rows, which the next read then holds or not.
  const open = (row: HTMLTableRowElement, to?: boolean): boolean => {
    const name = sheet?.scene.writes?.fold;
    const key = row.dataset.key;
    const now = sheet?.scene.opens?.[Number(row.dataset.index)] ?? null;
    if (!name || key === undefined || now === null || now === to) return false;
    void workbench.server.write(name, { ...(sheet?.scene.context ?? {}), key, open: !now }).then(
      // The rows asked for are read at once, whatever the pace of the scene's topics.
      () => (sheet?.scene.pace_ms ? source.read() : undefined),
      (error: unknown) => line.set(`Refused: ${reasonOf(error)}`),
    );
    return true;
  };

  // A number cell's text, written as typed with its row's key and its field; a refusal marks the box and is said.
  const describe = (box: HTMLInputElement, reason: string | null): void => {
    if (reason === null) box.removeAttribute("aria-invalid");
    else box.setAttribute("aria-invalid", "true");
    refusal.textContent = reason ?? "";
    box.setAttribute("aria-describedby", reason === null ? hint.id : `${refusal.id} ${hint.id}`);
    refused = reason === null ? "" : `Refused: ${reason}`;
    tell();
  };
  const edit = (box: HTMLInputElement): void => {
    const name = sheet?.scene.writes?.edit;
    const key = box.closest<HTMLElement>("tr[data-key]")?.dataset.key;
    const field = box.dataset.field;
    if (!name || key === undefined || field === undefined) return;
    box.dataset.sent = box.value;
    const value = typedText(box.value);
    void workbench.server.write(name, { ...(sheet?.scene.context ?? {}), key, field, value }).then(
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
    const name = sheet?.scene.writes?.paste;
    if (!name || boxOf(event.target) !== null) return;
    const text = event.clipboardData?.getData("text/plain") ?? "";
    event.preventDefault();
    if (text.trim() === "") {
      line.set("The clipboard holds no text to paste.");
      return;
    }
    void workbench.server.write(name, { ...(sheet?.scene.context ?? {}), text }).then(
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
      heads();
      redraw();
      return;
    }
    const header = target.closest<HTMLTableRowElement>("tr.np-views-group");
    if (header && target.closest("button")) {
      const name = header.dataset.header ?? "";
      if (folded.has(name)) folded.delete(name);
      else folded.add(name);
      workbench.state.set(foldKey, [...folded]);
      redraw();
      return;
    }
    const opens = target.closest(".np-views-opens")?.closest<HTMLTableRowElement>("tr[data-key]");
    if (opens) {
      open(opens);
      return;
    }
    const row = target.closest<HTMLTableRowElement>("tr[data-key]");
    if (row && !target.closest("button, input")) pick(row);
  });
  // A head's button sits in a sticky cell, which Chromium leaves partly out of the scrolled table when it takes the
  // focus, its middle under the area's edge (WCAG 2.2 2.4.11): the table scrolls it into view along the row.
  body.addEventListener("focusin", (event) => {
    const target = event.target as HTMLElement;
    if (!target.matches("thead button, tr.np-views-group button, .np-views-opens, .np-views-grip")) return;
    const box = target.getBoundingClientRect();
    const left = body.getBoundingClientRect().left + body.clientLeft;
    const right = left + body.clientWidth;
    if (box.left < left) body.scrollLeft -= left - box.left + RING_PX;
    else if (box.right > right) body.scrollLeft += box.right - right + RING_PX;
    // The browser may have scrolled the table for the focus too. What is past the edge is read now, not at the scroll's
    // own event a frame later: a Tab pressed before it would land on *More columns*, which then leaves and sends the
    // focus back to the table's start (WCAG 2.2 2.4.3).
    past();
  });
  // The arrows, Home and End move between the rows shown, from the region or a row; Enter picks the row focused, and
  // Right and Left show and hide its own rows.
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
    const held = gripOf(event.target);
    if (held !== null) {
      // A chord is the workbench's or the browser's here too.
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      const by = { ArrowLeft: -STEP_PX, ArrowRight: STEP_PX }[event.key];
      if (by !== undefined) setWidth(held.at, (headCells()[held.at]?.offsetWidth ?? 0) + by);
      else if (event.key === "Enter") toggleWidth(held.at);
      if (by !== undefined || event.key === "Enter") event.preventDefault();
      return;
    }
    const scene = sheet?.scene;
    const rows = shownRows().filter((at) => typeof scene?.keys?.[at] === "string");
    if (scene === undefined || rows.length === 0) return;
    const active = document.activeElement as HTMLElement | null;
    const row = active?.closest<HTMLTableRowElement>("tr[data-key]") ?? null;
    const key = row?.dataset.key ?? (active === body ? left : null);
    const at = rows.findIndex((each) => scene.keys?.[each] === key);
    const last = rows.length - 1;
    const to = {
      ArrowDown: Math.min(last, at + 1),
      ArrowUp: Math.max(0, at - 1),
      Home: 0,
      End: last,
    }[event.key];
    if (event.key === "Enter" && row !== null && active === row) {
      pick(row);
      event.preventDefault();
    } else if (event.altKey || event.ctrlKey || event.metaKey) {
      // A chord is the workbench's or the browser's, as Command and Left, which goes back.
      return;
    } else if ((event.key === "ArrowRight" || event.key === "ArrowLeft") && row !== null) {
      if (open(row, event.key === "ArrowRight")) event.preventDefault();
    } else if (to !== undefined) {
      reveal(rows[to] ?? 0)?.focus({ preventScroll: true });
      event.preventDefault();
    }
  });
  body.addEventListener("focusin", (event) => {
    if (event.target !== body) left = null;
  });

  // Where the focus stands in the table, by what stays through a read: a row, its box or its button, or a head's
  // button. The answer gives it back in the page drawn anew.
  const focusHeld = (): (() => void) => {
    const active = document.activeElement as HTMLElement | null;
    if (active === null || active === body || !body.contains(active)) return () => {};
    if (active.matches("[data-next]")) return nextHeld(body);
    const column = active.closest<HTMLElement>("thead th[data-column]")?.dataset.column;
    const group = active.closest<HTMLElement>("tr.np-views-group")?.dataset.header;
    const key = active.closest<HTMLElement>("tr[data-key]")?.dataset.key;
    const opens = active.matches(".np-views-opens");
    const grip = active.matches(".np-views-grip");
    // A focused box keeps the focus, and any text typed and not yet written, through the read.
    const box = boxOf(active);
    const typed = box !== null && box.value !== box.dataset.read && box.value !== box.dataset.sent ? box.value : null;
    return () => {
      const found = [...body.querySelectorAll<HTMLElement>("thead th, tr.np-views-group, tr[data-key]")].find((each) =>
        column !== undefined
          ? each.dataset.column === column
          : group !== undefined
            ? each.dataset.header === group
            : key !== undefined && each.dataset.key === key,
      );
      if (found === undefined) {
        // The row stands in the scene out of the window: the arrows go on from it.
        if (key !== undefined && sheet?.scene.keys?.includes(key)) {
          body.focus({ preventScroll: true });
          left = key;
        }
        return;
      }
      const field = [...found.querySelectorAll<HTMLInputElement>("input[data-field]")].find(
        (each) => box !== null && each.dataset.field === box.dataset.field,
      );
      if (field !== undefined && typed !== null) field.value = typed;
      const button = grip
        ? found.querySelector<HTMLElement>(".np-views-grip")
        : key === undefined || opens
          ? found.querySelector("button")
          : null;
      (field ?? button ?? found).focus({ preventScroll: true });
    };
  };

  const source = new Source<"read", TableScene>(workbench, context, "read", (read) => {
    asked += 1;
    const mine = asked;
    const next = sheetOf(workbench, read, hint.id);
    // The rows the page will hold are drawn first, so that the table is replaced whole.
    if (!read.filter) box.value = "";
    const before = sheet;
    arrange(next);
    const [first, last] = span(body.scrollTop);
    const early = read.rows.length <= WINDOW_ROWS ? read.rows.map((_row, at) => at) : [];
    for (const at of [...early, ...lines.slice(first, last).map((each) => each.at)]) if (at !== null) next.row(at);
    // Until the mathematics is set, the page and its keys are the last scene's.
    if (before !== null) arrange(before);
    void next.settled().then(() => {
      // A scene read meanwhile draws in this one's place.
      if (mine !== asked) return;
      const focus = focusHeld();
      stale(read.stale);
      // The scroll stands through the read, as the sort and the folds do.
      const { scrollTop, scrollLeft } = body;
      const moved = JSON.stringify(read.picked ?? []) !== JSON.stringify(picked);
      picked = [...(read.picked ?? [])];
      sheet = next;
      refused = "";
      refusal.textContent = "";
      drawing = true;
      body.replaceChildren(...next.parts);
      arrange(next);
      own = null;
      paint(scrollTop);
      size();
      drawing = false;
      heads();
      body.scrollTop = scrollTop;
      body.scrollLeft = scrollLeft;
      tools.enable(read.rows.length > 0);
      body.setAttribute("aria-label", read.title || context.subject.title || "Table");
      const opens = read.opens?.some((each) => each !== null) ?? false;
      keys.textContent = `${KEYS}${opens ? OPEN_KEYS : ""}`;
      if (read.writes?.pick) {
        body.setAttribute("aria-describedby", keys.id);
        body.dataset.picks = "";
      } else {
        body.removeAttribute("aria-describedby");
        delete body.dataset.picks;
      }
      shown = { rows: read.rows.length, columns: read.columns.length, kept: read.rows.length };
      const ours = pickedHere;
      const at = ours !== null && picked.includes(ours) ? (read.keys ?? []).indexOf(ours) : -1;
      const head = at < 0 ? undefined : next.row(at).querySelector("th")?.textContent;
      said = head ? `${head} picked.` : "";
      if (head) pickedHere = null;
      // A table with no row has nothing to filter.
      filter.hidden = !read.filter || read.rows.length === 0;
      tell();
      past();
      if (moved) {
        const wanted = new Set(picked);
        const first = shownRows().find((each) => wanted.has(read.keys?.[each] ?? ""));
        if (first !== undefined) reveal(first);
      }
      focus();
      draws += 1;
      workbench.drawn(context.id);
    });
  });
  await source.read();

  return {
    probe() {
      return { ...shown, picked: [...picked], draws, sort, folded: [...folded], drawn: rowsOf().length };
    },
    dispose() {
      dropped();
      unheard();
      element.removeEventListener("paste", pasted);
      sized.disconnect();
      source.dispose();
    },
  };
}
