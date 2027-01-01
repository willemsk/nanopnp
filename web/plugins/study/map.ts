// The view kind `study:map` (WB-138): the project's studies across and their stages down, from the molecular model to
// the results, or one study's column alone. A cell opens what it stands for, each tool in it its own form; a model
// that neighbouring studies share is one cell over their columns, one that studies apart share carries the link mark,
// and the cells an edit of a model reaches light while the model's cell is hovered or focused. One button takes the
// Tab key; the arrows, Home and End move between the buttons. Beside one study's column stands what its run will
// do (WB-142), each link in it a tab stop of its own.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../src/workbench-api";
import { follow, made, reasonOf } from "../library/reading";
import { type NextAction, nextButton, nextHeld } from "../views/chrome";
import { showChargeMap } from "./charge";

/** A part of a cell: a tool under an item, or a field of the item. */
interface Part {
  title: string;
  item: string;
  tool: string;
  field: string;
  state: string;
  word: string;
  tip: string;
}

/** One cell as the read `map` gives it. */
interface Cell {
  id: string;
  stage: string;
  first: number;
  span: number;
  item: string | null;
  title: string;
  line: string;
  state: string;
  word: string;
  tip: string;
  link: number | null;
  fork: boolean;
  tools: Part[];
  held: string;
  change: string;
  downstream: string[];
}

/** What the run of the one study drawn will do: its verdict, with a link where a check refuses it, and its lines. */
interface Before {
  title: string;
  verdict: string;
  tone: "ok" | "error";
  link: Part | null;
  lines: [string, string][];
  own: Part[];
  physics: [string, string][];
}

/** The read `map`. */
interface MapScene {
  stages: { id: string; title: string }[];
  columns: { study: string; headline: string | null; tip: string }[];
  cells: Cell[];
  before: Before | null;
  unrun: number;
  unrun_held: string;
  topics: string[];
  context: { root: string; study: string };
  /** The button that makes a study, on the map of a project that holds none. */
  next?: NextAction | null;
}

const HINT = "Hover over a model to see what a change to it affects. Click a cell to open it.";
const NONE = "This project has no studies yet.";

/** Each state's glyph, as the project tree draws it. */
const GLYPHS: Record<string, string> = {
  none: "–",
  empty: "○",
  building: "●",
  built: "✓",
  stale: "↻",
  blocked: "✕",
};

/** Whether a state has a mark: a tool that builds nothing, which has no word, has none. */
const marked = ({ state, word }: { state: string; word: string }): boolean => state !== "none" || word !== "";

const SVG = "http://www.w3.org/2000/svg";
/** The icons of a shared model, a fork and an addition, in the tree's own strokes (Lucide, ISC). */
const ICONS: Record<"shared" | "fork" | "add" | "clone", string[]> = {
  shared: ["M9 17H7A5 5 0 0 1 7 7h2", "M15 7h2a5 5 0 1 1 0 10h-2", "M8 12h8"],
  fork: [
    "M9 18a3 3 0 1 0 6 0a3 3 0 1 0-6 0",
    "M3 6a3 3 0 1 0 6 0a3 3 0 1 0-6 0",
    "M15 6a3 3 0 1 0 6 0a3 3 0 1 0-6 0",
    "M18 9v2c0 .6-.4 1-1 1H7c-.6 0-1-.4-1-1V9",
    "M12 12v3",
  ],
  add: ["M5 12h14", "M12 5v14"],
  clone: [
    "M10 8h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H10a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2z",
    "M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2",
  ],
};

function icon(name: keyof typeof ICONS): SVGSVGElement {
  const drawn = document.createElementNS(SVG, "svg");
  drawn.setAttribute("viewBox", "0 0 24 24");
  drawn.setAttribute("class", "np-study-icon");
  drawn.setAttribute("aria-hidden", "true");
  for (const d of ICONS[name]) {
    const path = document.createElementNS(SVG, "path");
    path.setAttribute("d", d);
    drawn.append(path);
  }
  return drawn;
}

/** Words in a list: one, two joined by "and", more by commas and a last "and". */
function inWords(words: string[]): string {
  return words.length < 2 ? (words[0] ?? "") : `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`;
}

/** What a change of a model reaches, study by study, for a reader that does not see the cells light. */
function reaches(cell: Cell, scene: MapScene): string {
  const lit = scene.cells.filter((each) => cell.downstream.includes(each.id));
  const forks = lit.filter((each) => each.change !== "").map((each) => each.title);
  const studies = scene.columns.flatMap(({ study }) => {
    const stages = lit.filter((each) => each.change === "" && each.id.endsWith(`@${study}`)).map((each) => each.title);
    return stages.length === 0 ? [] : [`${inWords(stages)} in ${study}`];
  });
  const parts = [...new Set(forks), ...studies];
  return parts.map((part, index) => `${index === 0 ? "A change affects" : "It also affects"} ${part}.`).join(" ");
}

export function mountMap(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): ViewHandle {
  const only = context.subject.study ?? "";
  const root = made("div", "np-study-map");
  const head = made("div", "np-study-maphead");
  const hint = made("p", "np-study-hint", HINT);
  head.append(hint);
  const grid = made("div", "np-study-grid");
  const before = made("section", "np-study-before");
  before.hidden = true;
  // The summary stands at the right of the study's column where there is room, else under it.
  const both = made("div", "np-study-both");
  both.append(grid, before);
  root.append(head, both);
  element.replaceChildren(root);

  let scene: MapScene | null = null;
  let disposed = false;
  let open: string | null = null;

  const run = (doing: () => Promise<unknown>): void => {
    void doing().catch((error: unknown) => workbench.notify(reasonOf(error)));
  };

  const button = (className: string, press: () => Promise<unknown>): HTMLButtonElement => {
    const drawn = made("button", className);
    drawn.type = "button";
    drawn.tabIndex = -1;
    drawn.addEventListener("click", () => {
      if (drawn.getAttribute("aria-disabled") !== "true") run(press);
    });
    return drawn;
  };

  /** Hold a button with why it cannot be pressed, or with no reason let it go. */
  const hold = (drawn: HTMLButtonElement, reason: string): void => {
    drawn.title = reason;
    if (reason === "") {
      drawn.removeAttribute("aria-disabled");
      drawn.removeAttribute("aria-description");
      return;
    }
    drawn.setAttribute("aria-disabled", "true");
    drawn.setAttribute("aria-description", reason);
  };

  const actions = made("span", "np-study-actions");
  // Every study not yet run, queued at one press; held until the map is read.
  const all = button("np-study-action", () => workbench.server.write("run-unrun", { root: scene?.context.root ?? "" }));
  if (only === "") {
    const add = button("np-study-action", () => workbench.commands.execute("app:new-study"));
    add.tabIndex = 0;
    add.dataset.action = "new-study";
    add.append(icon("add"), "New study");
    all.tabIndex = 0;
    all.dataset.action = "run-unrun";
    all.textContent = "Run remaining";
    hold(all, "Loading the studies…");
    actions.append(add, all);
    head.append(actions);
  }

  /** Open what a part names: a field of an item, else its tool; the charge map asks first where it must. */
  const show = (part: Part, study: string): Promise<unknown> => {
    if (part.field !== "") {
      const tool = part.tool === "" ? {} : { tool: part.tool };
      return workbench.commands.execute("app:show-field", { item: part.item, path: part.field, ...tool });
    }
    if (part.tool === "meso:charge") return showChargeMap(workbench, study);
    return workbench.commands.execute("app:show-tool", { item: part.item, tool: part.tool });
  };

  const stateOf = ({ state, word, tip }: { state: string; word: string; tip: string }): HTMLElement => {
    const drawn = made("span", "np-study-state", GLYPHS[state] ?? "");
    drawn.dataset.state = state;
    drawn.title = tip || word;
    drawn.setAttribute("aria-hidden", "true");
    return drawn;
  };

  const draw = (cell: Cell, read: MapScene): HTMLElement => {
    const study = read.columns[cell.first].study;
    const model = cell.change !== "";
    const own = cell.stage === "results" ? undefined : cell.tools[0];
    const drawn = made("div", "np-study-cell");
    drawn.dataset.cell = cell.id;
    drawn.dataset.stage = cell.stage;
    drawn.dataset.link = String(cell.link ?? "");
    drawn.style.gridRow = String(read.stages.findIndex(({ id }) => id === cell.stage) + 2);
    drawn.style.gridColumn = `${cell.first + 2} / span ${cell.span}`;

    const over = read.columns.slice(cell.first, cell.first + cell.span).map((each) => each.study);
    const change = (of: string): Promise<unknown> =>
      workbench.commands.execute("library:choose", { study: of, kind: cell.change });
    const top = button("np-study-cellmain", async () => {
      if (cell.stage === "results") return workbench.commands.execute("app:suite-analysis");
      if (!model) return own && show(own, study);
      return cell.item === null ? change(study) : workbench.commands.execute("app:show-item", { item: cell.item });
    });
    top.dataset.main = "";
    const name = made("span", "np-study-celltitle", cell.title);
    name.title = cell.title;
    top.append(name);
    const words = [cell.title];
    if (cell.fork) {
      const mark = made("span", "np-study-mark");
      mark.setAttribute("aria-hidden", "true");
      mark.title = "Linked copy of another model";
      mark.append(icon("fork"));
      top.append(mark);
      words.push("a linked copy");
    }
    if (cell.link !== null) {
      const mark = made("span", "np-study-mark");
      mark.setAttribute("aria-hidden", "true");
      mark.title = `${cell.link} studies use this model`;
      // Drawn by the sheet, so that a voice control's user speaks the name and not the number.
      mark.dataset.count = String(cell.link);
      mark.append(icon("shared"));
      top.append(mark);
      words.push(`used by ${cell.link} studies`);
    }
    if (marked(cell)) {
      top.append(stateOf(cell));
      words.push(cell.word);
    }
    const stage = read.stages.find(({ id }) => id === cell.stage)?.title ?? "";
    top.setAttribute("aria-label", `${stage} of ${inWords(over)}: ${words.join(", ")}`);
    drawn.append(top);

    if (cell.line !== "") {
      const line = made("span", "np-study-line", cell.line);
      line.title = cell.line;
      drawn.append(line);
    }
    const parts = model ? cell.tools : cell.tools.slice(1);
    const row = made("span", "np-study-parts");
    for (const part of parts) {
      const chip = button("np-study-part", () => show(part, study));
      if (part.tool !== "") {
        chip.dataset.tool = part.tool;
        if (marked(part)) chip.append(stateOf(part));
      } else chip.dataset.field = part.field;
      chip.append(made("span", "np-study-partname", part.title));
      chip.title = part.tip || part.word;
      chip.setAttribute("aria-label", part.word === "" ? part.title : `${part.title}, ${part.word}`);
      row.append(chip);
    }
    if (parts.length > 0 || model) drawn.append(row);
    if (model) {
      // The studies under one cell each change their own model, so that each is offered by name.
      for (const each of over) {
        const swap = button("np-study-part np-study-change", () => change(each));
        swap.dataset.action = "change";
        swap.dataset.study = each;
        swap.textContent = over.length === 1 ? "Change…" : `Change in ${each}…`;
        swap.setAttribute("aria-label", `Change in ${each} the ${stage.toLowerCase()}…`);
        row.append(swap);
      }
      const said = reaches(cell, read);
      if (said !== "") top.setAttribute("aria-description", said);
    }
    if (cell.stage === "runs" && cell.state === "empty") {
      const start = button("np-study-action", () =>
        workbench.server.write("set", {
          root: read.context.root,
          item: cell.item,
          tool: "study:overview",
          action: "run",
        }),
      );
      start.dataset.action = "run";
      start.textContent = "Run";
      start.setAttribute("aria-label", `Run ${study}`);
      hold(start, cell.held);
      drawn.append(start);
    }
    return drawn;
  };

  const columnHead = ({ study, headline, tip }: MapScene["columns"][number], at: number): HTMLElement => {
    const drawn = made("div", "np-study-colhead");
    drawn.dataset.study = study;
    drawn.style.gridColumn = String(at + 2);
    const name = button("np-study-cellmain", () =>
      workbench.commands.execute("app:show-tool", { item: `study/${study}`, tool: "study:overview" }),
    );
    name.dataset.main = "";
    const label = made("span", "np-study-celltitle", study);
    label.title = study;
    name.append(label);
    const current = made("span", "np-study-headline", headline ?? "");
    current.title = tip;
    name.append(" ", current);
    const clone = button("np-study-icononly", () => workbench.commands.execute("app:clone-study", { study }));
    clone.dataset.action = "clone-study";
    clone.title = "Duplicate study…";
    clone.setAttribute("aria-label", `Duplicate ${study}…`);
    clone.append(icon("clone"));
    drawn.append(name, clone);
    return drawn;
  };

  // -- before the run ------------------------------------------------------------------------

  const linkTo = (part: Part): HTMLButtonElement => {
    const drawn = button("np-study-part np-study-change", () => show(part, only));
    drawn.tabIndex = 0;
    drawn.dataset.field = part.field;
    drawn.textContent = part.title;
    return drawn;
  };
  const listOf = (lines: [string, string | HTMLElement][]): HTMLElement => {
    const list = made("dl", "np-study-lines");
    for (const [name, said] of lines) {
      const value = made("dd", "");
      value.append(said);
      list.append(made("dt", "", name), value);
    }
    return list;
  };
  const drawBefore = (read: Before | null): void => {
    // A link focused is drawn anew by each read, and keeps the focus.
    const active = document.activeElement;
    const at = active instanceof HTMLElement && before.contains(active) ? active.dataset.field : undefined;
    before.hidden = read === null;
    if (read === null) {
      before.replaceChildren();
      return;
    }
    const title = made("h3", "np-study-beforetitle", read.title);
    before.setAttribute("aria-label", read.title);
    const verdict = made("p", "np-study-verdict");
    verdict.dataset.tone = read.tone;
    const glyph = made("span", "np-study-state", GLYPHS[read.tone === "ok" ? "built" : "blocked"]);
    glyph.dataset.state = read.tone === "ok" ? "built" : "blocked";
    glyph.setAttribute("aria-hidden", "true");
    verdict.append(glyph, made("span", "", read.verdict));
    if (read.link !== null) verdict.append(linkTo(read.link));
    const parts: HTMLElement[] = [title, verdict];
    const lines: [string, string | HTMLElement][] = [...read.lines];
    if (read.own.length > 0) {
      const own = made("span", "np-study-parts");
      own.append(...read.own.map(linkTo));
      lines.push(["Set by the study", own]);
    }
    if (lines.length > 0) parts.push(listOf(lines));
    if (read.physics.length > 0) parts.push(made("h4", "np-study-beforetitle", "Physics"), listOf(read.physics));
    before.replaceChildren(...parts);
    if (at !== undefined)
      [...before.querySelectorAll<HTMLElement>("button")].find((each) => each.dataset.field === at)?.focus();
  };

  // -- the keys ----------------------------------------------------------------------------

  /** The rows of buttons, from the studies' heads down, each in the columns' order. */
  const rows = (): HTMLElement[][] => {
    const cells = [...grid.querySelectorAll<HTMLElement>(".np-study-colhead, .np-study-cell")];
    const found = new Map<string, HTMLElement[]>();
    for (const cell of cells) {
      const key = cell.dataset.stage ?? "";
      found.set(key, [...(found.get(key) ?? []), cell]);
    }
    return [...found.values()];
  };
  const buttonsOf = (cell: HTMLElement): HTMLButtonElement[] => [...cell.querySelectorAll<HTMLButtonElement>("button")];
  const cellOf = (target: EventTarget | null): HTMLElement | null =>
    target instanceof Element ? target.closest<HTMLElement>(".np-study-colhead, .np-study-cell") : null;
  /** The columns a cell stands over, from its first; a head's is its own. */
  const spanOf = (cell: HTMLElement): [number, number] => {
    const [first, span] = cell.style.gridColumn.split("/").map((each) => Number.parseInt(each.replace("span", ""), 10));
    return [first, Number.isNaN(span) || span === undefined ? 1 : span];
  };
  // The column the arrows walk down, kept over a cell that spans several.
  let column = 2;
  let reached = "";

  const keyOf = (target: HTMLButtonElement): string => {
    const cell = cellOf(target);
    if (cell === null) return "";
    return `${cell.dataset.cell ?? `head@${cell.dataset.study}`} ${buttonsOf(cell).indexOf(target)}`;
  };
  /** Make one button the Tab key's: the one named, else the first. */
  const reach = (wanted: HTMLButtonElement | undefined, focus: boolean): void => {
    const all = [...grid.querySelectorAll<HTMLButtonElement>("button")];
    const chosen = wanted ?? all[0];
    for (const each of all) each.tabIndex = each === chosen ? 0 : -1;
    if (chosen === undefined) return;
    reached = keyOf(chosen);
    if (focus) {
      chosen.focus({ preventScroll: true });
      chosen.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  };

  grid.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.altKey || event.metaKey || event.shiftKey) return;
    const target = event.target as HTMLButtonElement;
    const cell = cellOf(target);
    if (cell === null) return;
    const lines = rows();
    const at = lines.findIndex((line) => line.includes(cell));
    const along = lines[at].flatMap(buttonsOf);
    const index = along.indexOf(target);
    let next: HTMLButtonElement | undefined;
    if (event.key === "ArrowRight") next = along[index + 1];
    else if (event.key === "ArrowLeft") next = along[index - 1];
    else if (event.key === "Home") next = along[0];
    else if (event.key === "End") next = along.at(-1);
    else if (event.key === "ArrowUp" || event.key === "ArrowDown") {
      const line = lines[at + (event.key === "ArrowUp" ? -1 : 1)];
      const over = line?.find((each) => {
        const [first, span] = spanOf(each);
        return first <= column && column < first + span;
      });
      next = over && buttonsOf(over)[0];
      event.preventDefault();
      if (next !== undefined) reach(next, true);
      return;
    } else return;
    event.preventDefault();
    if (next === undefined) return;
    column = spanOf(cellOf(next) ?? cell)[0];
    reach(next, true);
  });

  // -- what an edit reaches ------------------------------------------------------------------

  const light = (cell: HTMLElement | null): void => {
    const from = scene?.cells.find(({ id }) => id === cell?.dataset.cell);
    const lit = new Set(from?.downstream);
    for (const each of grid.querySelectorAll<HTMLElement>(".np-study-cell"))
      each.toggleAttribute("data-lit", lit.has(each.dataset.cell ?? ""));
  };
  grid.addEventListener("pointerover", (event) => light(cellOf(event.target)));
  grid.addEventListener("pointerleave", () => light(cellOf(document.activeElement)));
  grid.addEventListener("focusin", (event) => {
    const cell = cellOf(event.target);
    if (cell === null) return;
    const [first, span] = spanOf(cell);
    if (column < first || column >= first + span) column = first;
    reach(event.target as HTMLButtonElement, false);
    light(cell);
  });
  grid.addEventListener("focusout", (event) => {
    if (!grid.contains(event.relatedTarget as Node | null)) light(null);
  });

  // -- the study unfolded in the tree --------------------------------------------------------

  /** Bring the open study's column into view, past the stages' names at the left edge. */
  const bring = (): void => {
    for (const each of grid.querySelectorAll<HTMLElement>(".np-study-colhead"))
      each.toggleAttribute("data-open", each.dataset.study === open);
    const column = grid.querySelector<HTMLElement>("[data-open]");
    if (column === null || root.clientWidth === 0) return;
    const names = grid.querySelector<HTMLElement>(".np-study-stage")?.offsetWidth ?? 0;
    const [left, right] = [column.offsetLeft - names, column.offsetLeft + column.offsetWidth];
    if (left < root.scrollLeft) root.scrollLeft = left;
    else if (right > root.scrollLeft + root.clientWidth) root.scrollLeft = right - root.clientWidth;
  };
  const findOpen = async (): Promise<void> => {
    if (only !== "") return;
    const study = (await workbench.commands.execute("app:open-study")) as string | null;
    if (disposed || study === open) return;
    open = study;
    bring();
  };

  // -- the read ------------------------------------------------------------------------------

  const redraw = (read: MapScene): void => {
    const focused = grid.contains(document.activeElement);
    scene = read;
    hint.textContent = read.columns.length === 0 ? NONE : HINT;
    // A map with no study holds one button, which makes the first; its head's own come with the first column.
    actions.hidden = read.columns.length === 0;
    const focus = nextHeld(head);
    head.querySelector("[data-next]")?.remove();
    const next = nextButton(
      (id, args) => workbench.commands.execute(id, args),
      (text) => workbench.notify(text),
      read.next,
    );
    if (next !== null) hint.after(next);
    focus();
    grid.style.gridTemplateColumns = `110px repeat(${read.columns.length}, 200px)`;
    const corner = made("div", "np-study-stage np-study-corner");
    const names = read.stages.map(({ title }, at) => {
      const name = made("div", "np-study-stage", title);
      name.style.gridRow = String(at + 2);
      return name;
    });
    grid.replaceChildren(
      ...(read.columns.length === 0
        ? []
        : [corner, ...read.columns.map(columnHead), ...names, ...read.cells.map((cell) => draw(cell, read))]),
    );
    const last = [...grid.querySelectorAll<HTMLButtonElement>("button")].find((each) => keyOf(each) === reached);
    reach(last, focused);
    hold(all, read.unrun_held);
    drawBefore(read.before);
    bring();
    workbench.drawn(context.id);
  };

  const unfollow = workbench.state.on("state", () => void findOpen());
  void findOpen();
  const stop = follow<MapScene>(workbench, context.id, "map", { study: only }, redraw);

  return {
    resize: bring,
    probe: () => ({
      columns: scene?.columns.length ?? 0,
      cells: scene?.cells.length ?? 0,
      lit: grid.querySelectorAll("[data-lit]").length,
      open,
      unrun: scene?.unrun ?? 0,
      before: scene?.before?.verdict ?? null,
    }),
    dispose() {
      disposed = true;
      unfollow();
      stop();
      element.replaceChildren();
    },
  };
}
