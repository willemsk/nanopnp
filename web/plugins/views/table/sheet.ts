// A table's sheet: its heads and its rows laid out from the scene. Each cell is a sentence, its mathematics set by the
// workbench, or a plain text where it holds no `$`; every number in it is the server's text. A table with no row says
// its first note in its place. A row's head, its first cell, a column's head and a short text stay on one line (WB-84).
// A scene's groups stand each over its rows as a small header, a row's head showing the rest of its path (WB-102).

import type { TableScene } from "../../../src/scenes";
import type { WorkbenchApi } from "../../../src/workbench-api";
import { copyButton, nextButton } from "../chrome";
import { sentence } from "../sentence";
import { isNumber } from "../words";

// A body shorter than this, about six rows, gives the caption's line to the rows: the view's tab says the title.
export const SHORT_PX = 160;

// Above this many rows shown, the page holds those within MARGIN_ROWS of the visible ones alone.
export const WINDOW_ROWS = 200;
export const MARGIN_ROWS = 30;

// The rows out of a long table's page that are drawn to measure a column's longest text: those whose plain text is widest.
export const WIDEST_ROWS = 8;
// A row's height until one is drawn and measured.
export const ROW_PX = 24;

// A column is never set narrower or wider than these, and a key moves its edge by STEP_PX.
export const LEAST_PX = 48;
export const MOST_PX = 4000;
export const STEP_PX = 16;

export const KEYS = "Up and down arrows, Home and End move between the rows. Enter selects the row.";
export const OPEN_KEYS = " Right and left arrows show and hide a row's own rows.";

const GRIP_KEYS =
  "Drag, or press the left and right arrows, to set the column's width. Double-click, or press Enter, to fit its " +
  "longest text, and again to restore the width.";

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

/** A run's date and time in its name, in ISO form with its offset. */
const TIME = /(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d)/;

/** A row's name or the table's title, in which a date and time may break after its `T`, as the frame's `timed` breaks one. */
function timed(text: string): (string | HTMLElement)[] {
  return text.split(TIME).map((part, at) => {
    // Split at its one group, the text holds a date and time at each odd place.
    if (at % 2 === 0) return part;
    const [date, time] = part.split("T");
    const [first, last] = [document.createElement("span"), document.createElement("span")];
    first.textContent = `${date}T`;
    last.textContent = time;
    const whole = document.createElement("span");
    whole.className = "np-views-time";
    whole.append(first, document.createElement("wbr"), last);
    return whole;
  });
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
export function boxOf(target: EventTarget | null): HTMLInputElement | null {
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
export interface Run {
  group: string | null;
  body: HTMLTableSectionElement;
  header: HTMLTableRowElement | null;
  rows: number[];
}

/** A scene's table: its heads drawn, its rows held as data and each drawn once it is asked for. */
export interface Sheet {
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
export function textAt(sheet: Sheet, at: number, column: number): string {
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
    button.title = `Sort by ${column}: ascending, descending, then the original order`;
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
export function sheetOf(workbench: WorkbenchApi, scene: TableScene, hint: string): Sheet {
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
      else if (isNumber(text)) cell.classList.add("np-views-figure");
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
      if (index === 0) holder.replaceChildren(...timed(shown));
      else holder.textContent = shown;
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
    const title = document.createElement("span");
    title.className = "np-views-title";
    title.append(...timed(scene.title));
    caption.append(title);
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
export function place(parent: HTMLElement, children: HTMLElement[]): void {
  const wanted = new Set<Element>(children);
  for (const child of [...parent.children]) if (!wanted.has(child)) child.remove();
  let next = parent.firstElementChild;
  for (const child of children) {
    if (child === next) next = next.nextElementSibling;
    else parent.insertBefore(child, next);
  }
}

/** A row that stands for the rows not drawn above or below the window. */
export function space(): { body: HTMLTableSectionElement; cell: HTMLTableCellElement } {
  const body = document.createElement("tbody");
  const row = document.createElement("tr");
  row.className = "np-views-space";
  row.setAttribute("aria-hidden", "true");
  const cell = document.createElement("td");
  row.append(cell);
  body.append(row);
  return { body, cell };
}
