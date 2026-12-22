// A glossary marker, as LaTeX's \gls marks a use (WB-72): the term as the text reads it, with a dotted underline,
// its meaning on hover, and the help's glossary opened at its entry on a press. A marker names a term by its id,
// and the frame's test refuses an id the glossary does not list.

import { Fragment, type ReactNode } from "react";
import { broken } from "./breaks";
import { store, useFrame } from "./store";

/** Open the help's glossary, at the term `id` where one is given. */
export function openGlossary(id = ""): void {
  store.set({ dialog: "help", opening: `glossary#${id}` });
}

/** Draw a marker for the term `id` as a plain-DOM element, for a plugin's view (`WorkbenchApi.term`). */
export function termElement(id: string, text?: string): HTMLElement {
  const marker = document.createElement("button");
  marker.type = "button";
  marker.className = "np-Term";
  marker.dataset.term = id;
  const term = store.get().glossary.find((each) => each.id === id);
  marker.textContent = text ?? term?.name.toLowerCase() ?? id;
  if (term) marker.title = term.meaning;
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
      title={term?.meaning}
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
 * whatever its case, a settings' description naming its terms by id.
 */
export function Marked({ text, ids }: { text: string; ids: readonly string[] }) {
  const { glossary } = useFrame();
  const found: { at: number; end: number; id: string }[] = [];
  for (const id of ids) {
    const name = glossary.find((each) => each.id === id)?.name ?? id.replace(/-/g, " ");
    const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const match = new RegExp(`\\b${escaped}\\w*`, "i").exec(text);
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
