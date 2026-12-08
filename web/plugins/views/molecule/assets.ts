// A vendored library's files, loaded once for the page at a view's first mount: its script by one
// script element, its style sheet by one link. The molecule's Mol* and the equations' KaTeX use it, so
// a page that opens neither view asks for neither (VER-103 (a)).

const scripts = new Map<string, Promise<void>>();

/** Load the script at `url` once; resolves when it has run, rejects naming it where it fails. */
export function script(url: string): Promise<void> {
  const found = scripts.get(url);
  if (found) return found;
  const loading = new Promise<void>((done, fail) => {
    const element = document.createElement("script");
    element.src = url;
    element.async = true;
    element.addEventListener("load", () => done());
    element.addEventListener("error", () => {
      scripts.delete(url);
      fail(new Error(`The view's library ${url} did not load.`));
    });
    document.head.append(element);
  });
  scripts.set(url, loading);
  return loading;
}

/** Link the style sheet at `url` once. */
export function sheet(url: string): void {
  const linked = [...document.querySelectorAll<HTMLLinkElement>("link[rel='stylesheet']")];
  if (linked.some((link) => link.getAttribute("href") === url)) return;
  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = url;
  document.head.append(link);
}

/**
 * Add a view's own rules to the page once, under `name`: the rules of a view whose renderer is loaded
 * at its first mount, so that a page that opens none holds none.
 */
export function rules(name: string, css: string): void {
  if (document.head.querySelector(`style[data-np-views="${name}"]`)) return;
  const element = document.createElement("style");
  element.dataset.npViews = name;
  element.textContent = css;
  document.head.append(element);
}
