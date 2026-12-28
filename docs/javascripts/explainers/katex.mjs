// KaTeX as the site keeps it, loaded once.
import { ASSETS } from "./assets.mjs";

/** @typedef {{renderToString(text: string, options: object): string}} Katex */

/** @type {Promise<Katex> | undefined} */
let loading;

export function katex() {
  loading ??= (async () => {
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = new URL("katex/katex.min.css", ASSETS).href;
    const styled = new Promise((done) => {
      link.onload = link.onerror = done;
    });
    document.head.append(link);
    await Promise.all([styled, import(new URL("katex/katex.min.js", ASSETS).href)]);
    return /** @type {any} */ (globalThis).katex;
  })();
  return loading;
}
