// The figure of a page of the documentation, over the index of the small study that `just web-answers explainers`
// records (VER-132), or over that index as a test alters it.

import { onTestFinished } from "vitest";

const HOST = "/javascripts/explainers/host.mjs";
const INDEX = "/tests/explainers/data/small.json";

// biome-ignore lint/suspicious/noExplicitAny: an altered index is any JSON.
export type Json = any;

/** The recorded index, as it is. */
export async function recorded(): Promise<Json> {
  return (await fetch(INDEX)).json();
}

/** Answer each request for a path that begins with `path` until the test ends. */
export function answered(path: string, answer: (path: string) => Response | Promise<Response>): void {
  const { fetch: real } = window;
  window.fetch = async (input, init) => {
    const { pathname } = new URL(input instanceof Request ? input.url : input, location.href);
    return pathname.startsWith(path) ? answer(pathname) : real(input, init);
  };
  onTestFinished(() => {
    window.fetch = real;
  });
}

/** Mount the figure at an address whose query is `query`; `alter` changes the index first. */
export async function figure({
  alter,
  query = "",
  state = "",
}: {
  alter?: (index: Json) => void;
  query?: string;
  state?: string;
} = {}): Promise<HTMLElement> {
  const { href } = location;
  history.replaceState(null, "", query === "" ? location.pathname : `${location.pathname}?${query}`);
  document.body.setAttribute("data-md-color-scheme", "default");
  document.body.innerHTML = `<figure class="np-explainer" data-state="${state}">
    <p class="np-x-static"><a href="${INDEX}">The data</a> <a href="https://example.org/#phy-04">PHY-04</a></p>
  </figure>`;
  if (alter) {
    const index = await recorded();
    alter(index);
    answered(INDEX, () => new Response(JSON.stringify(index)));
  }
  onTestFinished(() => {
    document.body.innerHTML = "";
    history.replaceState(null, "", href);
  });
  const found = document.querySelector("figure") as HTMLElement;
  const { mount } = (await import(/* @vite-ignore */ HOST)) as { mount(figure: HTMLElement): Promise<void> };
  await mount(found);
  return found;
}

/** The text of the first element that a selector finds, its spaces as one. */
export function text(within: Element, selector: string): string {
  return within.querySelector(selector)?.textContent?.replace(/\s+/g, " ").trim() ?? "";
}

/** The button whose whole name is `name`. */
export function button(within: Element, name: string): HTMLButtonElement {
  const found = Array.from(within.querySelectorAll("button")).find(
    // A number and its unit stand with a no-break space between them.
    (each) => (each.getAttribute("aria-label") ?? each.textContent)?.replace(/\s+/g, " ").trim() === name,
  );
  if (found === undefined) throw new Error(`no button is named ${name}`);
  return found;
}
