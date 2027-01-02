// A table alone (D4): the scene its subject's source reads, drawn as one table in a named, scrolling region the keys
// reach. A keyed row picked by a click, or by Enter once the arrows reach it, is written with its key; the rows the
// scene picks are marked, the first scrolled into view. A filter's words keep the rows that hold each.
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
import { copyText, csv, exportMenu, frame, nextHeld, readout, rules, strip, typedText } from "../chrome";
import { tabular } from "../latex";
import { Source } from "../source";
import { reasonOf } from "../words";
import { RING_PX, RULES, WIDTHS } from "./look";
import {
  boxOf,
  KEYS,
  LEAST_PX,
  MARGIN_ROWS,
  MOST_PX,
  OPEN_KEYS,
  place,
  ROW_PX,
  type Run,
  SHORT_PX,
  type Sheet,
  STEP_PX,
  sheetOf,
  space,
  textAt,
  WIDEST_ROWS,
  WINDOW_ROWS,
} from "./sheet";

let tables = 0;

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
  hint.textContent = "Enter saves the number. Escape restores the previous one.";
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
        hint: "the rows shown, with formulas as LaTeX source",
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
    // A number among words has a face of its own, while the widest texts of its column are words, in the table's.
    const faced = cell.classList.contains("np-views-figure") ? (cell.closest("table") ?? cell) : cell;
    pen.font = getComputedStyle(cell.querySelector("code") ?? faced).font;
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
      line.set("The clipboard has no text to paste.");
      return;
    }
    void workbench.server.write(name, { ...(sheet?.scene.context ?? {}), text }).then(
      () => line.set("Rows pasted."),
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
      said = head ? `${head} selected.` : "";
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
