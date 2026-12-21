// The equations: the workbench's mathematics writes each block of the scene, the LaTeX of the model's terms in
// force, as HTML with MathML beside it for a reader that cannot see it (D8). A block's notes are sentences whose
// mathematics stands between `$` signs. *Copy LaTeX* copies each block's LaTeX, a blank line between two (WB-112).

import type { EquationBlock, EquationsScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { copyText, frame, readout, rules, strip } from "../chrome";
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

/** A display formula in a new element of `className`. */
async function formula(workbench: WorkbenchApi, latex: string, className: string): Promise<HTMLElement> {
  const element = document.createElement("div");
  element.className = className;
  element.append(await workbench.math(latex, true));
  return element;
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

/** One block: its title, marked where a term of it is unverified, its equation, what it defines, and its notes. */
async function block(workbench: WorkbenchApi, each: EquationBlock): Promise<HTMLElement> {
  const section = document.createElement("section");
  section.className = "np-views-equation";
  section.dataset.block = each.id;
  const title = document.createElement("h3");
  title.textContent = each.title;
  if ((each.unverified ?? []).length > 0) title.append(unverified(each.unverified ?? []));
  const [equation, defined, notes] = await Promise.all([
    formula(workbench, each.latex, "np-views-equation-math"),
    Promise.all(each.defines.map((define) => formula(workbench, define, "np-views-equation-define"))),
    Promise.all(each.notes.map((note) => said(workbench, note, "np-views-equation-note"))),
  ]);
  section.append(title, equation, ...defined, ...notes);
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
  // A scene read while an earlier one is still being set waits its turn, so the last read is the one drawn.
  let drawing = Promise.resolve();
  const draw = async (scene: EquationsScene): Promise<void> => {
    const parts = await Promise.all([
      ...scene.blocks.map((each) => block(workbench, each)),
      ...(scene.lists ?? []).map((each) => listed(workbench, each.title, each.items)),
      ...(scene.tables ?? []).map((each) => tabled(workbench, each)),
    ]);
    list.replaceChildren(...parts);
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
