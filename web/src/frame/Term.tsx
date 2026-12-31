// A glossary marker, as LaTeX's \gls marks a use (WB-72): the term as the text reads it, with a dotted underline,
// its meaning on hover, and the help's glossary opened at its entry on a press. A marker names a term by its id,
// and the frame's test refuses an id the glossary does not list.

import { Fragment, type ReactNode } from "react";
import { broken, mathParts } from "./breaks";
import { store, useFrame } from "./store";

/** Open the help's glossary, at the term `id` where one is given. */
export function openGlossary(id = ""): void {
  store.set({ dialog: "help", opening: `glossary#${id}` });
}

// The few commands of a meaning's formulas, as plain text writes them.
const plain = (latex: string): string =>
  latex
    .replace(/\\gamma/g, "\u03b3")
    .replace(/\\mathrm\{([^{}]*)\}/g, "$1")
    .replace(/_\{([^{}]*)\}/g, "_$1");

/** A meaning as a hover title says it, which draws no mathematics: each formula as plain text, without its `$` signs. */
const titled = (meaning: string): string =>
  mathParts(meaning)
    .map((part, index) => (index % 2 === 0 ? part : plain(part)))
    .join("");

/** Draw a marker for the term `id` as a plain-DOM element, for a plugin's view (`WorkbenchApi.term`). */
export function termElement(id: string, text?: string): HTMLElement {
  const marker = document.createElement("button");
  marker.type = "button";
  marker.className = "np-Term";
  marker.dataset.term = id;
  const term = store.get().glossary.find((each) => each.id === id);
  marker.textContent = text ?? term?.name.toLowerCase() ?? id;
  if (term) marker.title = titled(term.meaning);
  marker.addEventListener("click", (event) => {
    event.preventDefault();
    event.stopPropagation();
    openGlossary(id);
  });
  return marker;
}

/** The term `id`, shown as `children` or as its name, marked and linked to its entry. */
export function Term({ id, children }: { id: string; children?: ReactNode }) {
  const { glossary } = useFrame();
  const term = glossary.find((each) => each.id === id);
  return (
    <button
      type="button"
      className="np-Term"
      data-term={id}
      title={term && titled(term.meaning)}
      onPointerDown={(event) => event.stopPropagation()}
      onClick={(event) => {
        event.preventDefault();
        event.stopPropagation();
        openGlossary(id);
      }}
    >
      {children ?? term?.name.toLowerCase() ?? id}
    </button>
  );
}

/**
 * Text from the server with the terms `ids` marked: the first word of the text that starts with each term's name,
 * whatever its case, a settings' description naming its terms by id. A term that a text of `after` names, which stands
 * before this one, is marked there.
 */
export function Marked({ text, ids, after = [] }: { text: string; ids: readonly string[]; after?: readonly string[] }) {
  const { glossary } = useFrame();
  const found: { at: number; end: number; id: string }[] = [];
  for (const id of ids) {
    const name = glossary.find((each) => each.id === id)?.name ?? id.replace(/-/g, " ");
    const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const word = new RegExp(`\\b${escaped}\\w*`, "i");
    const match = after.some((each) => word.test(each)) ? null : word.exec(text);
    if (match) found.push({ at: match.index, end: match.index + match[0].length, id });
  }
  found.sort((a, b) => a.at - b.at);
  const parts: ReactNode[] = [];
  let from = 0;
  for (const { at, end, id } of found) {
    if (at < from) continue;
    parts.push(<Fragment key={from}>{broken(text.slice(from, at))}</Fragment>);
    parts.push(
      <Term key={id} id={id}>
        {text.slice(at, end)}
      </Term>,
    );
    from = end;
  }
  parts.push(<Fragment key={from}>{broken(text.slice(from))}</Fragment>);
  return <>{parts}</>;
}
