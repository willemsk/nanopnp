// The equations: the workbench's mathematics writes each block of the scene, the LaTeX of the model's terms in
// force, as HTML with MathML beside it for a reader that cannot see it (D8). A block's notes are sentences whose
// mathematics stands between `$` signs. *Copy LaTeX* copies each block's LaTeX, a blank line between two (WB-112).
// Each term is a chip, in its block where it is in force and in a list below where it is not. A press sends what the
// server named for it, or leads to the field that sets it; the page decides nothing of a term itself.

import type { EquationBlock, EquationsScene, EquationTerm } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { copyText, frame, readout, rules, strip, svgOf, tipped } from "../chrome";
import { ICONS } from "../icons";
import { sentence } from "../sentence";
import { Source } from "../source";
import { inWords, reasonOf } from "../words";

const RULES = `
.np-views-equations-body { overflow: auto; }
.np-views-equations-body:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-equation, .np-views-equations-part { padding: var(--gap) var(--pad); border-bottom: 1px solid var(--line); }
.np-views-equation h3, .np-views-equations-part h3 { margin: 0; font-size: var(--text-md); }
.np-views-equation-note { margin: var(--gap) 0 0; color: var(--muted); }
.np-views-equation-unverified {
  margin-inline-start: var(--gap); padding: 0 6px; border: 1px solid var(--warn); border-radius: var(--radius);
  color: var(--warn); font-size: var(--text-xs); font-weight: 600; vertical-align: middle; cursor: help;
}
.np-views-equation-math [data-term][data-marked], .np-views-equation-math[data-marked] {
  background: var(--sel); border-radius: var(--radius-compact, 3px);
}
.np-views-terms { display: flex; flex-wrap: wrap; gap: var(--gap); margin: var(--gap) 0 0; }
.np-views-terms-out { display: grid; gap: var(--gap); margin: var(--gap) 0 0; padding: 0; list-style: none; }
.np-views-terms-out li { display: flex; flex-wrap: wrap; align-items: center; gap: var(--gap) var(--pad); }
.np-views-terms-out p { margin: 0; color: var(--muted); }
.np-views-term {
  display: inline-flex; align-items: center; gap: 4px; min-height: var(--target-min, 24px); padding: 2px 8px;
  border: 1px solid var(--control-edge); border-radius: var(--radius); background: var(--panel); color: var(--ink);
  font: inherit; font-size: var(--text-sm, 13px); cursor: pointer;
}
.np-views-term svg { flex: none; width: 14px; height: 14px; }
.np-views-term[aria-pressed="true"] { background: var(--sel); box-shadow: inset 0 -2px 0 var(--accent); }
.np-views-term[aria-pressed="false"] { border-style: dashed; }
.np-views-term[aria-disabled="true"] { border-color: transparent; padding-inline: 0; background: none; color: var(--muted); cursor: default; }
.np-views-term:hover:not([aria-disabled="true"]) { border-color: var(--accent); }
.np-views-term[aria-busy="true"] { cursor: progress; }
.np-views-term:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
.np-views-term-unverified { color: var(--warn); font-size: var(--text-xs); font-weight: 600; }
.np-views-equation-list ul { margin: var(--gap) 0 0; padding-inline-start: 1.25em; }
.np-views-equation-table table { border-collapse: collapse; }
.np-views-equation-table caption { text-align: start; font-weight: 600; padding-bottom: var(--gap); }
.np-views-equation-table th, .np-views-equation-table td {
  padding: 2px var(--pad) 2px 0; text-align: start; border-bottom: 1px solid var(--line);
}
`;

/** A sentence in a new element of `tag`, its mathematics set inline. */
function said(workbench: WorkbenchApi, text: string, className: string, tag = "p"): Promise<HTMLElement> {
  const element = document.createElement(tag);
  if (className) element.className = className;
  return sentence(workbench, element, text);
}

/** A display formula in a new element of `className`, set from `marked` where its parts are marked. */
async function formula(
  workbench: WorkbenchApi,
  latex: string,
  className: string,
  marked = latex,
): Promise<HTMLElement> {
  const element = document.createElement("div");
  element.className = className;
  const set = await workbench.math(marked || latex, true);
  // What the element says it holds is the equation, without the marks.
  if (set.dataset.latex !== undefined) set.dataset.latex = latex;
  element.append(set);
  return element;
}

/** What a chip pressed does: sends its write or leads to its field, or says why it does neither. */
type Press = (term: EquationTerm, chip: HTMLElement) => void;

/** What a press on a chip does, in words, after why its term is out of force. */
function pressSaid(term: EquationTerm): string {
  if (term.state === "fixed") return "";
  if (term.write !== null) return term.state === "on" ? "Press to leave the term out." : "Press to bring the term in.";
  return term.leads === null ? "" : "Press to go to the field that sets it.";
}

/** A term's chip: a button named by its term and state, its reason and what a press does its description. */
function chipOf(term: EquationTerm, inForce: boolean, press: Press): HTMLButtonElement {
  const chip = document.createElement("button");
  chip.type = "button";
  chip.className = "np-views-term";
  chip.dataset.chip = term.name;
  chip.dataset.state = term.state;
  // A term out that leads to another control has nothing to add by a press: its arrow alone says so.
  if (term.state !== "off" || term.leads === null) chip.append(svgOf(ICONS[`term-${term.state}`]));
  chip.append(term.name);
  // The button's name begins with the words it shows, in their order (WCAG 2.2 2.5.3).
  const shown = term.verified ? term.name : `${term.name} Unverified`;
  if (!term.verified) {
    chip.append(" ");
    const mark = document.createElement("span");
    mark.className = "np-views-term-unverified";
    mark.textContent = "Unverified";
    chip.append(mark);
  }
  if (term.leads !== null) chip.append(svgOf(ICONS["term-leads"]));
  const words = [inForce ? "in force" : "not in force"];
  if (term.state === "fixed") {
    words.push("fixed");
    chip.setAttribute("aria-disabled", "true");
  } else chip.setAttribute("aria-pressed", String(term.state === "on"));
  chip.setAttribute("aria-label", `${shown}, ${words.join(", ")}`);
  const said = [term.why, term.verified ? null : `No analytic case verifies ${term.name}.`, pressSaid(term)]
    .filter(Boolean)
    .join(" ");
  chip.setAttribute("aria-description", said);
  tipped(chip, said);
  chip.addEventListener("click", () => press(term, chip));
  return chip;
}

/** The row of a block's chips. A chip focused or pointed at marks its term's place in the block's equation. */
function chipsOf(each: EquationBlock, equation: HTMLElement, press: Press): HTMLElement | null {
  const terms = each.terms ?? [];
  if (terms.length === 0) return null;
  const row = document.createElement("div");
  row.className = "np-views-terms";
  row.setAttribute("role", "group");
  row.setAttribute("aria-label", `Terms of ${each.title}`);
  const places = new Map<HTMLElement, Element | null>();
  let pointed: HTMLElement | null = null;
  const mark = (): void => {
    const at = pointed ?? (row.contains(document.activeElement) ? (document.activeElement as HTMLElement) : null);
    for (const [chip, place] of places) place?.toggleAttribute("data-marked", chip === at);
  };
  for (const term of terms) {
    const chip = chipOf(term, true, press);
    places.set(chip, term.mark === null ? equation : equation.querySelector(`[data-term="${term.mark}"]`));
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
    row.append(chip);
  }
  return row;
}

/** A titled list of the chips of terms not in force, each with its reason beside it where `reasons` gives one. */
function chipList(
  id: string,
  title: string,
  terms: EquationTerm[],
  press: Press,
  reasons: (term: EquationTerm) => string | null,
): HTMLElement {
  const section = document.createElement("section");
  section.className = "np-views-equations-part";
  section.dataset.terms = id;
  const head = document.createElement("h3");
  head.textContent = title;
  const list = document.createElement("ul");
  list.className = "np-views-terms-out";
  for (const term of terms) {
    const row = document.createElement("li");
    row.append(chipOf(term, false, press));
    const reason = reasons(term);
    if (reason !== null) {
      const said = document.createElement("p");
      said.textContent = reason;
      row.append(said);
    }
    list.append(row);
  }
  section.append(head, list);
  return section;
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

/** One block: its title, marked where a term of it is unverified, its equation, its chips, definitions and notes. */
async function block(workbench: WorkbenchApi, each: EquationBlock, press: Press): Promise<HTMLElement> {
  const section = document.createElement("section");
  section.className = "np-views-equation";
  section.dataset.block = each.id;
  const title = document.createElement("h3");
  title.textContent = each.title;
  if ((each.unverified ?? []).length > 0) title.append(unverified(each.unverified ?? []));
  const [equation, defined, notes] = await Promise.all([
    formula(workbench, each.latex, "np-views-equation-math", each.marked),
    Promise.all(each.defines.map((define) => formula(workbench, define, "np-views-equation-define"))),
    Promise.all(each.notes.map((note) => said(workbench, note, "np-views-equation-note"))),
  ]);
  const chips = chipsOf(each, equation, press);
  section.append(title, equation, ...(chips === null ? [] : [chips]), ...defined, ...notes);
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
  // The list scrolls, and an equation wider than the view scrolls with it: a named region the keys
  // reach and scroll (WCAG 2.2 2.1.1).
  body.tabIndex = 0;
  body.setAttribute("role", "region");
  body.setAttribute("aria-label", "Equations");
  const list = document.createElement("div");
  list.className = "np-views-equations";
  body.append(list);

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
    const name = shown?.writes?.set;
    if (term.write === null || !name) {
      line.set(`${term.name}: ${term.why ?? "nothing switches it here."}`);
      return;
    }
    sending = true;
    chip.setAttribute("aria-busy", "true");
    void workbench.server
      .write(name, { ...(shown?.context ?? {}), ...term.write })
      .then(() => source.again())
      .then(() => drawing)
      .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`))
      .finally(() => {
        sending = false;
        chip.removeAttribute("aria-busy");
      });
  };
  // A scene read while an earlier one is still being set waits its turn, so the last read is the one drawn.
  let drawing = Promise.resolve();
  const draw = async (scene: EquationsScene): Promise<void> => {
    const [out, offered] = [scene.out ?? [], scene.offered ?? []];
    const parts = await Promise.all([
      ...scene.blocks.map((each) => block(workbench, each, press)),
      ...(out.length > 0 ? [chipList("out", "Terms not used", out, press, (term) => term.why)] : []),
      ...(offered.length > 0
        ? [
            chipList("offered", "Terms that can be added", offered, press, (term) =>
              term.write === null ? term.why : null,
            ),
          ]
        : []),
      ...(scene.lists ?? []).map((each) => listed(workbench, each.title, each.items)),
      ...(scene.tables ?? []).map((each) => tabled(workbench, each)),
    ]);
    // The chip that held the focus holds it again, wherever its term now stands, and the view stays where it is.
    const at = document.activeElement;
    const held = at instanceof HTMLElement && list.contains(at) ? at.dataset.chip : undefined;
    list.replaceChildren(...parts);
    shown = scene;
    if (held !== undefined)
      list.querySelector<HTMLElement>(`[data-chip="${CSS.escape(held)}"]`)?.focus({ preventScroll: true });
    blocks = scene.blocks.length;
    latex = scene.blocks.map((each) => each.latex);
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
  await source.read();

  return {
    probe() {
      return { blocks, mathml: list.querySelectorAll(".np-views-equation-math math").length };
    },
    dispose() {
      source.dispose();
    },
  };
}
