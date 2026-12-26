// The host's mathematics: KaTeX, which the build copies beside the page, loaded once at the first formula and
// writing each as HTML with MathML beside it for a reader that cannot see it. A sentence holds its mathematics
// between `$` signs; a sentence with none loads nothing.

import { useEffect, useRef } from "react";
import { broken } from "./breaks";
import { Marked } from "./Term";

interface Katex {
  render(latex: string, element: HTMLElement, options: Record<string, unknown>): void;
}

const OPTIONS = {
  output: "htmlAndMathml",
  throwOnError: true,
  strict: "ignore",
  // A part of a formula may carry a mark, as the equations' parts do: a `data-` attribute, and no other command.
  trust: (context: { command: string }): boolean => context.command === "\\htmlData",
};

let loading: Promise<Katex> | null = null;

// KaTeX's script and its style sheet, once for the page; a failed load is tried again at the next formula.
function katex(): Promise<Katex> {
  if (loading) return loading;
  const address = (path: string): string => new URL(`katex/${path}`, document.baseURI).href;
  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = address("katex.min.css");
  document.head.append(link);
  loading = new Promise<Katex>((done, fail) => {
    const script = document.createElement("script");
    script.src = address("katex.min.js");
    script.async = true;
    script.addEventListener("load", () => {
      const found = (window as unknown as { katex?: Katex }).katex;
      if (found) done(found);
      else fail(new Error("KaTeX loaded but did not start"));
    });
    script.addEventListener("error", () => {
      loading = null;
      link.remove();
      fail(new Error("KaTeX did not load"));
    });
    document.head.append(script);
  });
  return loading;
}

/**
 * Set `latex` as HTML and MathML, inline or as a `display` block. A formula KaTeX cannot read is drawn as its
 * source, marked as an error.
 */
export async function typeset(latex: string, display = false): Promise<HTMLElement> {
  const element = document.createElement(display ? "div" : "span");
  element.className = "np-Math";
  element.dataset.latex = latex;
  let setter: Katex;
  try {
    setter = await katex();
  } catch (error) {
    console.error("the workbench's mathematics did not load", error);
    element.textContent = latex;
    element.dataset.error = "true";
    return element;
  }
  try {
    setter.render(latex, element, { ...OPTIONS, displayMode: display });
  } catch (error) {
    element.textContent = latex;
    element.dataset.error = "true";
    element.title = error instanceof Error ? error.message : String(error);
  }
  return element;
}

/** Whether a sentence holds mathematics: a pair of `$` signs. */
export const hasMath = (text: string): boolean => text.split("$").length > 2;

// One formula, set into its own element, which React leaves to KaTeX.
function Formula({ latex }: { latex: string }) {
  const at = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    let live = true;
    void typeset(latex).then((element) => {
      if (live) at.current?.replaceChildren(element);
    });
    return () => {
      live = false;
    };
  }, [latex]);
  return <span ref={at} className="np-Formula" data-latex={latex} />;
}

/**
 * A sentence: its words, with the glossary's `terms` marked, and its mathematics between `$` signs set by KaTeX. An
 * odd `$` is kept as it is.
 */
export function Sentence({ text, terms = [] }: { text: string; terms?: readonly string[] }) {
  const words = (part: string) => (terms.length > 0 ? <Marked text={part} ids={terms} /> : broken(part));
  if (!hasMath(text)) return <>{words(text)}</>;
  const parts = text.split("$");
  // An unpaired last `$` is a sign, not the start of a formula.
  const paired = parts.length % 2 === 1 ? parts : [...parts.slice(0, -2), `${parts.at(-2)}$${parts.at(-1)}`];
  return (
    <>
      {paired.map((part, index) =>
        index % 2 === 0 ? (
          // biome-ignore lint/suspicious/noArrayIndexKey: a sentence's parts are its own, in their order
          <span key={index}>{words(part)}</span>
        ) : (
          // biome-ignore lint/suspicious/noArrayIndexKey: a sentence's parts are its own, in their order
          <Formula key={index} latex={part} />
        ),
      )}
    </>
  );
}
