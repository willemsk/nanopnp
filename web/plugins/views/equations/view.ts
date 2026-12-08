// The equations: the vendored KaTeX writes each block of the scene, the LaTeX of the model's terms in
// force, as HTML with MathML beside it for a reader that cannot see it (D8). A block's notes are
// sentences whose mathematics stands between `$` signs.

import type { EquationBlock, EquationsScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { frame, readout } from "../chrome";
import { rules, script, sheet } from "../molecule/assets";
import { Source } from "../source";

interface Katex {
  render(latex: string, element: HTMLElement, options: Record<string, unknown>): void;
}

const OPTIONS = { output: "htmlAndMathml", throwOnError: false };

const RULES = `
.np-views-equations-body { overflow: auto; }
.np-views-equations-body:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-equation { padding: var(--gap) var(--pad); border-bottom: 1px solid var(--line); }
.np-views-equation h3 { margin: 0; font-size: var(--text-md); }
.np-views-equation-note { margin: var(--gap) 0 0; color: var(--muted); }
`;

/** A block's sentence: its text, and its mathematics between `$` signs written inline. */
function sentence(katex: Katex, text: string, className: string): HTMLElement {
  const element = document.createElement("p");
  element.className = className;
  text.split("$").forEach((part, index) => {
    if (index % 2 === 0) {
      if (part) element.append(part);
      return;
    }
    const math = document.createElement("span");
    katex.render(part, math, { ...OPTIONS, displayMode: false });
    element.append(math);
  });
  return element;
}

/** One block: its title, its equation, what it defines, and its notes. */
function block(katex: Katex, each: EquationBlock): HTMLElement {
  const section = document.createElement("section");
  section.className = "np-views-equation";
  section.dataset.block = each.id;
  const title = document.createElement("h3");
  title.textContent = each.title;
  const equation = document.createElement("div");
  equation.className = "np-views-equation-math";
  katex.render(each.latex, equation, { ...OPTIONS, displayMode: true });
  section.append(title, equation);
  for (const define of each.defines) {
    const defined = document.createElement("div");
    defined.className = "np-views-equation-define";
    katex.render(define, defined, { ...OPTIONS, displayMode: true });
    section.append(defined);
  }
  for (const note of each.notes) section.append(sentence(katex, note, "np-views-equation-note"));
  return section;
}

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, bottom } = frame(element, "equations");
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
  sheet(workbench.plugin.asset("katex/katex.min.css"));
  await script(workbench.plugin.asset("katex/katex.min.js"));
  const katex = (window as unknown as { katex?: Katex }).katex;
  if (!katex) throw new Error("KaTeX loaded but did not start: the view cannot write the equations.");

  let blocks = 0;
  const source = new Source<"read", EquationsScene>(workbench, context, "read", (scene) => {
    list.replaceChildren(...scene.blocks.map((each) => block(katex, each)));
    blocks = scene.blocks.length;
    line.set(`${blocks} ${blocks === 1 ? "equation" : "equations"}`);
    workbench.drawn(context.id);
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
