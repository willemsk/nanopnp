// The equations: the workbench's mathematics writes each block of the scene, the LaTeX of the model's terms in
// force, as HTML with MathML beside it for a reader that cannot see it (D8). A block's notes are sentences whose
// mathematics stands between `$` signs. *Copy LaTeX* copies each block's LaTeX, a blank line between two (WB-112).
// The model stands at the right, a card for each equation with the chips of its terms and of its switches, and the
// terms that can be added in a column at the left, or above where the view is narrow (WB-156, WB-157). A press sends
// what the server named for it, or leads to the control that sets it; the page decides nothing of a term itself.

import type { EquationBlock, EquationsScene, EquationTerm, TermOffer } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { copyText, frame, readout, rules, strip, svgOf, tipped } from "../chrome";
import { ICONS } from "../icons";
import { sentence } from "../sentence";
import { Source } from "../source";
import { inWords, reasonOf } from "../words";

const RULES = `
.np-views-equations-body { container: equations / inline-size; overflow: hidden; }
.np-views-composer { display: grid; grid-template-columns: 300px minmax(0, 1fr); height: 100%; }
.np-views-composer[data-alone] { grid-template-columns: minmax(0, 1fr); }
.np-views-cards, .np-views-offers { min-height: 0; overflow: auto; padding: var(--gap); }
.np-views-offers { border-inline-end: 1px solid var(--line); }
@container equations (width < 640px) {
  .np-views-composer { grid-template-columns: minmax(0, 1fr); overflow: auto; align-content: start; }
  .np-views-composer .np-views-cards, .np-views-composer .np-views-offers { min-height: auto; overflow: visible; }
  .np-views-offers { border-inline-end: 0; border-block-end: 1px solid var(--line); }
}
.np-views-cards:focus-visible, .np-views-offers:focus-visible,
.np-views-equation-math:focus-visible, .np-views-offer-math:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-equation, .np-views-offer {
  margin: 0 0 var(--gap); border: 1px solid var(--line); border-radius: var(--radius); background: var(--panel);
}
.np-views-equation { padding: var(--gap) var(--pad); }
.np-views-equation-math { overflow-x: auto; overflow-y: hidden; }
.np-views-equations-part { padding: var(--gap) var(--pad); border-bottom: 1px solid var(--line); }
.np-views-equation h3, .np-views-equations-part h3, .np-views-offers h3 { margin: 0; font-size: var(--text-md); }
.np-views-offers h4 { margin: var(--gap) 0; color: var(--muted); font-size: var(--text-sm, 13px); font-weight: 600; }
.np-views-offers ul { margin: 0; padding: 0; list-style: none; }
.np-views-offer { padding: var(--gap); scroll-margin: 6px; }
.np-views-offer-head { display: flex; flex-wrap: wrap; align-items: center; gap: 4px var(--gap); font-weight: 600; }
.np-views-offer-head > button { margin-inline-start: auto; }
.np-views-offer-math { overflow-x: auto; overflow-y: hidden; padding: 4px 0; }
.np-views-offer p, .np-views-offers > p { margin: 0; color: var(--muted); font-size: var(--text-sm, 13px); }
.np-views-offer-verified { color: var(--muted); font-size: var(--text-xs); font-weight: 400; }
.np-views-equation-note { margin: var(--gap) 0 0; color: var(--muted); }
.np-views-equation-unverified {
  margin-inline-start: var(--gap); padding: 0 6px; border: 1px solid var(--warn); border-radius: var(--radius);
  color: var(--warn); font-size: var(--text-xs); font-weight: 600; vertical-align: middle; cursor: help;
}
.np-views-equation-math [data-term][data-marked], .np-views-equation-math[data-marked] {
  background: var(--sel); border-radius: var(--radius-compact, 3px);
}
.np-views-terms { display: flex; flex-wrap: wrap; gap: var(--gap); margin: var(--gap) 0 0; }
.np-views-term-slot { display: inline-flex; align-items: center; gap: 2px; }
.np-views-term-word { color: var(--muted); }
.np-views-term-changed { color: var(--changed); font-size: var(--text-xs); }
.np-views-term.np-views-term-reset { padding: 2px 4px; border-color: transparent; background: none; }
.np-views-term-note { margin: var(--gap) 0 0; color: var(--muted); }
.np-views-term-note[data-tone="blocks"] { color: var(--error); }
.np-views-term-note[data-tone="preview"] { color: var(--warn); }
.np-views-term {
  display: inline-flex; align-items: center; gap: 4px; min-height: var(--target-min, 24px); padding: 2px 8px;
  border: 1px solid var(--control-edge); border-radius: var(--radius); background: var(--panel); color: var(--ink);
  font: inherit; font-size: var(--text-sm, 13px); cursor: pointer; scroll-margin: 6px;
}
.np-views-term svg { flex: none; width: 14px; height: 14px; }
.np-views-term[aria-pressed="true"] { background: var(--sel); box-shadow: inset 0 -2px 0 var(--accent); }
.np-views-term[aria-pressed="false"] { border-style: dashed; }
.np-views-term[aria-disabled="true"] { border-color: transparent; padding-inline: 0; background: none; color: var(--muted); cursor: default; }
.np-views-term:hover:not([aria-disabled="true"]) { border-color: var(--accent); }
.np-views-term[aria-busy="true"] { cursor: progress; }
.np-views-term:focus-visible, .np-views-offer:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
.np-views-term-unverified { color: var(--warn); font-size: var(--text-xs); font-weight: 600; }
.np-views-equation-list ul { margin: var(--gap) 0 0; padding-inline-start: 1.25em; }
.np-views-equation-table table { border-collapse: collapse; }
.np-views-equation-table caption { text-align: start; font-weight: 600; padding-bottom: var(--gap); }
.np-views-equation-table th, .np-views-equation-table td {
  padding: 2px var(--pad) 2px 0; text-align: start; border-bottom: 1px solid var(--line);
}
`;

/** The equations that scroll sideways where they are wider than their card or their column. */
const SCROLLING = ".np-views-equation-math, .np-views-offer-math";

/**
 * Make each equation wider than its box a stop of the Tab key, named, which the arrow keys then scroll, and leave one
 * that fits none (WCAG 2.2 2.1.1). One that holds the focus keeps its stop, or the focus would fall to the page.
 */
function stops(within: HTMLElement): void {
  for (const box of within.querySelectorAll<HTMLElement>(SCROLLING)) {
    if (box.scrollWidth > box.clientWidth) {
      box.tabIndex = 0;
      box.setAttribute("role", "group");
      box.setAttribute("aria-label", box.dataset.name ?? "Equation");
    } else if (box !== document.activeElement) {
      for (const each of ["tabindex", "role", "aria-label"]) box.removeAttribute(each);
    }
  }
}

/** A sentence in a new element of `tag`, its mathematics set inline. */
function said(workbench: WorkbenchApi, text: string, className: string, tag = "p"): Promise<HTMLElement> {
  const element = document.createElement(tag);
  if (className) element.className = className;
  return sentence(workbench, element, text);
}

/**
 * A display formula in a new element of `className`, set from `marked` where its parts are marked. A part that holds
 * an alignment cannot be set in the group that marks it: the equation is then set without its marks.
 */
async function formula(
  workbench: WorkbenchApi,
  latex: string,
  className: string,
  marked = latex,
): Promise<HTMLElement> {
  const element = document.createElement("div");
  element.className = className;
  let set = await workbench.math(marked || latex, true);
  if (set.dataset.error !== undefined && (marked || latex) !== latex) set = await workbench.math(latex, true);
  // What the element says it holds is the equation, without the marks.
  if (set.dataset.latex !== undefined) set.dataset.latex = latex;
  element.append(set);
  return element;
}

/** What a chip or a button pressed does: sends its write or leads to its control, or says why it does neither. */
type Press = (term: EquationTerm, from: HTMLElement) => void;

/** What a press on a chip does, in words, after why its term is out of force. */
function pressSaid(term: EquationTerm): string {
  if (term.state === "fixed") return "";
  if (term.leads !== null) return `Press to go to ${term.leads.label}, which sets it.`;
  if (term.write === null) return "";
  if (term.switch !== null) return `Press to switch it ${term.state === "on" ? "off" : "on"}.`;
  return term.state === "on" ? "Press to leave the term out." : "Press to bring the term in.";
}

/** Name on a term's slot the path that its press writes, by which `app:show-field` finds it. */
function controlled(slot: HTMLElement, term: EquationTerm, item: string): void {
  const control = term.switch?.field ?? term.write?.field;
  if (control !== undefined) Object.assign(slot.dataset, { control, item });
}

/** The word of a switch's changed mark, as a form's field has it. */
const CHANGED = { value: "changed from its default", override: "overrides its model's value" } as const;

/** The mark that no analytic case verifies a term, in its chip or beside its name. */
function unverifiedMark(): HTMLElement {
  const mark = document.createElement("span");
  mark.className = "np-views-term-unverified";
  mark.textContent = "Unverified";
  return mark;
}

/**
 * A chip in its slot: a button named by its term and state, its reason and what a press does its description. A chip
 * that sets a switch says on or off, wears the mark of a changed value, and has its reset beside it. `solved` is
 * whether its equation is, which says whether a fixed term is in force.
 */
function chipOf(term: EquationTerm, item: string, solved: boolean, press: Press, reset: Press): HTMLElement {
  const slot = document.createElement("span");
  slot.className = "np-views-term-slot";
  const chip = document.createElement("button");
  chip.type = "button";
  chip.className = "np-views-term";
  chip.dataset.chip = term.name;
  chip.dataset.state = term.state;
  const set = term.switch;
  const on = term.state === "on" || (term.state === "fixed" && (set === null ? solved : set.on));
  slot.dataset.slot = term.name;
  controlled(slot, term, item);
  // A term out that leads to another control has nothing to add by a press: its arrow alone says so.
  if (term.state !== "off" || term.leads === null) chip.append(svgOf(ICONS[`term-${term.state}`]));
  chip.append(term.name);
  // The button's name begins with the words it shows, in their order (WCAG 2.2 2.5.3).
  let shown = term.name;
  if (set !== null) {
    const word = document.createElement("span");
    word.className = "np-views-term-word";
    word.textContent = on ? "on" : "off";
    chip.append(" ", word);
    shown += ` ${word.textContent}`;
  }
  if (!term.verified) {
    chip.append(" ", unverifiedMark());
    shown += " Unverified";
  }
  if (term.leads !== null) chip.append(svgOf(ICONS["term-leads"]));
  const words = set === null ? [on ? "in force" : "not in force"] : [];
  if (term.state === "fixed") {
    words.push("fixed");
    chip.setAttribute("aria-disabled", "true");
  } else chip.setAttribute("aria-pressed", String(term.state === "on"));
  if (set?.changed) {
    const mark = document.createElement("span");
    mark.className = "np-views-term-changed";
    mark.dataset.changed = set.changed;
    mark.setAttribute("aria-hidden", "true");
    mark.textContent = set.changed === "override" ? "◇" : "◆";
    chip.append(mark);
    words.push(CHANGED[set.changed]);
  }
  chip.setAttribute("aria-label", [shown, ...words].join(", "));
  const said = [
    term.why,
    term.verified ? null : `No analytic case verifies ${term.name}.`,
    set?.help,
    set?.changed ? `${term.name} ${CHANGED[set.changed]}.` : null,
    pressSaid(term),
  ]
    .filter(Boolean)
    .join(" ");
  chip.setAttribute("aria-description", said);
  tipped(chip, said);
  chip.addEventListener("click", () => press(term, chip));
  slot.append(chip);
  if (set?.resets) {
    const back = document.createElement("button");
    back.type = "button";
    back.className = "np-views-term np-views-term-reset";
    back.dataset.reset = set.field;
    back.setAttribute("aria-label", `Reset ${term.name}`);
    back.append(svgOf(ICONS["term-reset"]));
    tipped(back, `Reset ${term.name}`);
    back.addEventListener("click", () => reset(term, back));
    slot.append(back);
  }
  return slot;
}

/** Make the buttons of a row one stop of the Tab key, the arrow keys, Home and End moving among them. */
function oneStop(row: HTMLElement): void {
  const buttons = [...row.querySelectorAll<HTMLButtonElement>("button")];
  const stop = (at: HTMLElement): void => {
    for (const each of buttons) each.tabIndex = each === at ? 0 : -1;
  };
  if (buttons.length > 0) stop(buttons[0]);
  row.addEventListener("focusin", (event) => stop(event.target as HTMLElement));
  row.addEventListener("keydown", (event) => {
    const at = buttons.indexOf(event.target as HTMLButtonElement);
    const last = buttons.length - 1;
    const to = {
      ArrowRight: at === last ? 0 : at + 1,
      ArrowLeft: at === 0 ? last : at - 1,
      Home: 0,
      End: last,
    }[event.key];
    if (at < 0 || to === undefined || event.ctrlKey || event.altKey || event.metaKey) return;
    event.preventDefault();
    buttons[to].focus();
  });
}

/** The row of a block's chips. A chip focused or pointed at marks its term's place in the block's equation. */
function chipsOf(
  each: EquationBlock,
  equation: HTMLElement | null,
  item: string,
  press: Press,
  reset: Press,
): HTMLElement[] {
  const switches = each.switches ?? [];
  const own = each.terms?.[0];
  // The switches to press stand first, and those the model locks last.
  const terms = [
    ...switches.filter(({ state }) => state !== "fixed"),
    ...(each.terms ?? []),
    ...switches.filter(({ state }) => state === "fixed"),
  ];
  if (terms.length === 0) return [];
  const row = document.createElement("div");
  row.className = "np-views-terms";
  row.setAttribute("role", "toolbar");
  row.setAttribute("aria-label", `Terms of ${each.title}`);
  const places = new Map<HTMLElement, Element | null>();
  let pointed: HTMLElement | null = null;
  const mark = (): void => {
    const at = pointed ?? (row.contains(document.activeElement) ? (document.activeElement as HTMLElement) : null);
    for (const [chip, place] of places) if (chip !== at) place?.removeAttribute("data-marked");
    if (at !== null) places.get(at)?.setAttribute("data-marked", "");
  };
  for (const term of terms) {
    const slot = chipOf(term, item, each.latex !== "", press, reset);
    const chip = slot.querySelector("button") as HTMLButtonElement;
    // The block's own term has the whole equation; a switch, and a term out of force, have no place in it.
    const whole = term === own && term.state !== "off" ? equation : null;
    const place = term.mark === null ? null : `[data-term="${term.mark}"]`;
    places.set(chip, place === null ? whole : (equation?.querySelector(place) ?? null));
    chip.addEventListener("focus", mark);
    chip.addEventListener("blur", mark);
    chip.addEventListener("pointerenter", () => {
      pointed = chip;
      mark();
    });
    chip.addEventListener("pointerleave", () => {
      pointed = null;
      mark();
    });
    row.append(slot);
  }
  oneStop(row);
  const notes = terms.flatMap(({ switch: set }) =>
    (set?.notes ?? []).map((text) => {
      const note = document.createElement("p");
      note.className = "np-views-term-note";
      if (set?.tone) note.dataset.tone = set.tone;
      note.textContent = text;
      return note;
    }),
  );
  return [row, ...notes];
}

/** One term that can be added: its name, whether a case verifies it, its equation, where it goes and its button. */
async function offerOf(
  workbench: WorkbenchApi,
  { term, latex, goes, drops }: TermOffer,
  item: string,
  press: Press,
): Promise<HTMLElement> {
  const row = document.createElement("li");
  row.className = "np-views-offer";
  row.dataset.slot = term.name;
  row.dataset.offer = term.name;
  controlled(row, term, item);
  const head = document.createElement("div");
  head.className = "np-views-offer-head";
  const name = document.createElement("span");
  name.textContent = term.name;
  let verified = unverifiedMark();
  if (term.verified) {
    verified = document.createElement("span");
    verified.className = "np-views-offer-verified";
    verified.textContent = "Verified";
  }
  verified.title = term.verified ? "An analytic case verifies this term." : "No analytic case verifies this term.";
  head.append(name, verified);
  if (term.write !== null || term.leads !== null) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "np-views-term";
    button.dataset.chip = term.name;
    let words = drops ? "Remove" : "Add";
    let said = drops ? `Remove ${term.name} from the model's list` : `Add ${term.name}`;
    if (term.leads !== null) {
      words = `Go to ${term.leads.label}`;
      said = `${words}, for ${term.name}`;
      button.append(words, svgOf(ICONS["term-leads"]));
    } else if (drops) button.append(words);
    else button.append(svgOf(ICONS["term-off"]), words);
    button.setAttribute("aria-label", said);
    button.addEventListener("click", () => press(term, button));
    head.append(button);
  }
  const text = document.createElement("p");
  const why = term.write === null || drops ? term.why : null;
  text.textContent = [goes, why].filter(Boolean).join(" ");
  const equation = await formula(workbench, latex, "np-views-offer-math");
  equation.dataset.name = `${term.name} equation`;
  row.append(head, equation, text);
  return row;
}

/**
 * Let the row of a term with no button hold the focus, out of the Tab key's order, named by its term and described by
 * its text. Only the row that the view focuses is made so: a click on another's text focuses its column.
 */
function holding(row: HTMLElement): HTMLElement {
  row.tabIndex = -1;
  row.setAttribute("aria-label", row.dataset.offer ?? "");
  row.setAttribute("aria-description", row.querySelector(":scope > p")?.textContent ?? "");
  return row;
}

/** The column of the terms that can be added, each package's under its name. */
async function offersOf(
  workbench: WorkbenchApi,
  offers: TermOffer[],
  item: string,
  press: Press,
): Promise<HTMLElement[]> {
  const head = document.createElement("h3");
  head.textContent = "Terms you can add";
  const found: HTMLElement[] = [head];
  if (offers.length === 0) {
    const none = document.createElement("p");
    none.textContent = "The model has every term that it can take.";
    found.push(none);
  }
  const rows = await Promise.all(offers.map((each) => offerOf(workbench, each, item, press)));
  let list: HTMLElement | null = null;
  offers.forEach((each, k) => {
    if (list === null || each.package !== offers[k - 1].package) {
      const title = document.createElement("h4");
      title.textContent = each.package;
      list = document.createElement("ul");
      found.push(title, list);
    }
    list.append(rows[k]);
  });
  return found;
}

/** The mark beside a block's title that no analytic case verifies the terms it names: its sentence its name. */
function unverified(names: string[]): HTMLElement {
  const mark = document.createElement("span");
  const words = `No analytic case verifies ${inWords(names)}.`;
  mark.className = "np-views-equation-unverified";
  mark.dataset.tone = "warning";
  mark.dataset.unverified = "";
  mark.setAttribute("role", "note");
  mark.setAttribute("aria-label", words);
  mark.title = words;
  mark.textContent = "Unverified";
  return mark;
}

/** One card: its title, marked where a term of it is unverified, its equation, its chips, definitions and notes. */
async function block(
  workbench: WorkbenchApi,
  each: EquationBlock,
  item: string,
  press: Press,
  reset: Press,
): Promise<HTMLElement> {
  const section = document.createElement("section");
  section.className = "np-views-equation";
  section.dataset.block = each.id;
  const title = document.createElement("h3");
  title.textContent = each.title;
  if ((each.unverified ?? []).length > 0) title.append(unverified(each.unverified ?? []));
  const [equation, defined, notes] = await Promise.all([
    each.latex === "" ? null : formula(workbench, each.latex, "np-views-equation-math", each.marked),
    Promise.all(each.defines.map((define) => formula(workbench, define, "np-views-equation-define"))),
    Promise.all(each.notes.map((note) => said(workbench, note, "np-views-equation-note"))),
  ]);
  if (equation !== null) equation.dataset.name = `${each.title} equation`;
  const chips = chipsOf(each, equation, item, press, reset);
  // Why an equation is not solved stands in its place, above its chips.
  section.append(title, ...(equation === null ? notes : [equation]), ...chips, ...defined);
  if (equation !== null) section.append(...notes);
  return section;
}

/** A titled list of sentences after the blocks, such as the terms not in force. */
async function listed(workbench: WorkbenchApi, title: string, items: string[]): Promise<HTMLElement> {
  const section = document.createElement("section");
  section.className = "np-views-equations-part np-views-equation-list";
  const head = document.createElement("h3");
  head.textContent = title;
  const list = document.createElement("ul");
  list.append(...(await Promise.all(items.map((item) => said(workbench, item, "", "li")))));
  section.append(head, list);
  return section;
}

/** A titled table of sentences after the lists, such as the symbols. */
async function tabled(workbench: WorkbenchApi, each: EquationsScene["tables"][number]): Promise<HTMLElement> {
  const section = document.createElement("section");
  section.className = "np-views-equations-part np-views-equation-table";
  section.dataset.table = each.id;
  const table = document.createElement("table");
  const caption = document.createElement("caption");
  caption.textContent = each.title;
  const head = document.createElement("tr");
  for (const column of each.columns) {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.textContent = column;
    head.append(cell);
  }
  const body = document.createElement("tbody");
  const rows = await Promise.all(
    each.rows.map(async (row) => {
      const line = document.createElement("tr");
      line.append(...(await Promise.all(row.map((text) => said(workbench, text, "", "td")))));
      return line;
    }),
  );
  body.append(...rows);
  const thead = document.createElement("thead");
  thead.append(head);
  table.append(caption, thead, body);
  section.append(table);
  return section;
}

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, top, bottom } = frame(element, "equations");
  const line = readout();
  bottom.append(line.element);
  body.classList.add("np-views-equations-body");
  // Each column scrolls, and an equation wider than the view scrolls in its card: a named region each, which the
  // keys reach and scroll (WCAG 2.2 2.1.1).
  const region = (className: string, label: string): HTMLElement => {
    const element = document.createElement("div");
    element.className = className;
    element.tabIndex = 0;
    element.setAttribute("role", "region");
    element.setAttribute("aria-label", label);
    return element;
  };
  const composer = document.createElement("div");
  composer.className = "np-views-composer";
  const list = region("np-views-cards", "Equations");
  const column = region("np-views-offers", "Terms you can add");
  composer.append(column, list);
  body.append(composer);
  // The column stands only where the scene composes a model: another's equations take the whole view.
  const composes = (yes: boolean): void => {
    column.hidden = !yes;
    composer.toggleAttribute("data-alone", !yes);
  };
  composes(false);

  rules("equations", RULES);

  let blocks = 0;
  let latex: string[] = [];
  const tools = strip("Equations tools", [
    {
      id: "copy-latex",
      icon: "copy-latex",
      label: "Copy LaTeX",
      hint: "each equation's LaTeX, a blank line between two",
      run: (button) => void copyText(`${latex.join("\n\n")}\n`, button),
    },
  ]);
  tools.enable(false);
  top.append(tools.element);
  let shown: EquationsScene | null = null;
  // One write at a time: a list of terms is written whole, so that a press on a chip of the scene before the last
  // write's would take the last write back.
  let sending = false;
  const press: Press = (term, chip) => {
    if (sending) return;
    if (term.leads !== null) {
      const { item, field } = term.leads;
      void workbench.commands
        .execute("app:show-field", { item, path: field })
        .catch((error: unknown) => line.set(`Not shown: ${reasonOf(error)}`));
      return;
    }
    if (term.write === null || !shown?.writes?.set) {
      line.set(`${term.name}: ${term.why ?? "nothing switches it here."}`);
      return;
    }
    send(term.write, chip);
  };
  const reset: Press = (term, button) => {
    if (!sending && term.switch !== null) send({ field: term.switch.field, reset: true }, button);
  };
  const send = (write: Record<string, unknown>, from: HTMLElement): void => {
    sending = true;
    from.setAttribute("aria-busy", "true");
    void workbench.server
      .write(shown?.writes?.set ?? "", { ...(shown?.context ?? {}), ...write })
      .then(() => source.again())
      .then(() => drawing)
      .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`))
      .finally(() => {
        sending = false;
        from.removeAttribute("aria-busy");
      });
  };
  // A scene read while an earlier one is still being set waits its turn, so the last read is the one drawn.
  let drawing = Promise.resolve();
  const draw = async (scene: EquationsScene): Promise<void> => {
    const item = scene.context?.item ?? "";
    const [added, ...parts] = await Promise.all([
      offersOf(workbench, scene.offers ?? [], item, press),
      ...scene.blocks.map((each) => block(workbench, each, item, press, reset)),
      ...(scene.lists ?? []).map((each) => listed(workbench, each.title, each.items)),
      ...(scene.tables ?? []).map((each) => tabled(workbench, each)),
    ]);
    // The term whose button held the focus holds it again, wherever it now stands. It keeps its place in the window
    // where what stands above it grew or shrank, as the column does above the equations in a narrow view, and a term
    // that has crossed between the columns is brought into sight. A term left with no button, as one taken off the
    // list that the model can never solve, holds the focus on its row, or it would fall to the page (WCAG 2.2 2.4.3).
    const at = document.activeElement;
    const slot = at instanceof HTMLElement && composer.contains(at) ? at.closest<HTMLElement>("[data-slot]") : null;
    const from = slot !== null && column.contains(slot) ? column : list;
    const stood = slot?.getBoundingClientRect().top ?? 0;
    // An equation that held the focus holds it again: a term's row, above, holds it for its own equation.
    const read = at instanceof HTMLElement && at.matches(".np-views-equation-math") ? at.closest("[data-block]") : null;
    const scrolled = [list, column, composer].map((each) => [each, each.scrollTop] as const);
    list.replaceChildren(...parts);
    column.replaceChildren(...added);
    composes(Boolean(scene.writes?.set) || (scene.offers ?? []).length > 0);
    for (const [each, top] of scrolled) each.scrollTop = top;
    stops(composer);
    if (read instanceof HTMLElement) {
      const again = `[data-block="${CSS.escape(read.dataset.block ?? "")}"] > .np-views-equation-math`;
      const now = list.querySelector<HTMLElement>(again);
      // One that now fits, or is gone, takes no focus: its column holds it.
      (now?.hasAttribute("tabindex") ? now : list).focus({ preventScroll: true });
    }
    shown = scene;
    if (slot?.dataset.slot !== undefined) {
      // A switch and the term it governs may share a name, each at an equation of its own.
      const named = `[data-slot="${CSS.escape(slot.dataset.slot)}"]`;
      const slots = [list, column].flatMap((each) => [...each.querySelectorAll<HTMLElement>(named)]);
      const block = (each: HTMLElement): string | undefined => each.closest<HTMLElement>("[data-block]")?.dataset.block;
      const holders = slots.map((each) => each.querySelector("button") ?? each);
      const held = holders.find((each) => block(each) === block(slot)) ?? holders[0];
      const now = held?.matches("[data-offer]") ? holding(held) : held;
      now?.focus({ preventScroll: true });
      const stands = now?.closest("[data-slot]");
      if (stands && from.contains(stands)) {
        for (const each of [from, composer]) each.scrollTop += stands.getBoundingClientRect().top - stood;
      }
      now?.scrollIntoView({ block: "nearest" });
    }
    latex = scene.blocks.map((each) => each.latex).filter((each) => each !== "");
    blocks = latex.length;
    tools.enable(blocks > 0);
    line.set(`${blocks} ${blocks === 1 ? "equation" : "equations"}`);
    workbench.drawn(context.id);
  };
  const source = new Source<"read", EquationsScene>(workbench, context, "read", (scene) => {
    drawing = drawing
      .then(() => draw(scene))
      .catch((error: unknown) =>
        workbench.views.refused(context.id, `The equations could not be set: ${reasonOf(error)}`),
      );
  });
  // An equation is wider than its box as the view is narrowed, and as its mathematics' fonts arrive.
  const measure = (): void => stops(composer);
  const resized = new ResizeObserver(measure);
  resized.observe(composer);
  document.fonts.addEventListener("loadingdone", measure);
  await source.read();

  return {
    probe() {
      return { blocks, mathml: list.querySelectorAll(".np-views-equation-math math").length };
    },
    dispose() {
      resized.disconnect();
      document.fonts.removeEventListener("loadingdone", measure);
      source.dispose();
    },
  };
}
