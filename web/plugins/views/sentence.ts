// A sentence a scene holds: its text, and its mathematics between `$` signs, which the workbench sets
// with its KaTeX, inline. A view that writes sentences, as the table does, reads them through here.

import type { WorkbenchApi } from "../../src/workbench-api";

/** Fill `element` with a sentence: each part between `$` signs set as mathematics, the rest as text. */
export async function sentence(workbench: WorkbenchApi, element: HTMLElement, text: string): Promise<HTMLElement> {
  const parts = text.split("$");
  const made = await Promise.all(
    parts.map((part, index) => (index % 2 === 1 && part ? workbench.math(part, false) : Promise.resolve(part))),
  );
  element.replaceChildren(...made.filter((part) => part !== ""));
  return element;
}
