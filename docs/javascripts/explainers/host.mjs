// The host of the explainers: every page of the site loads this module alone. Where a page holds a
// figure.np-explainer, it reads the study's index through the figure's ordinary link and mounts the parts that the
// index names. A figure that cannot be mounted keeps what it shows without JavaScript.

import { ASSETS } from "./assets.mjs";

/** @typedef {import("./study.mjs").Explainer} Explainer */
/** @typedef {(explainer: Explainer) => HTMLElement | Promise<HTMLElement>} Mount */

/** The parts by the name that a study's `page:` gives them, and the place of each in the figure. */
const PARTS = {
  equations: { place: "main", load: () => import("./equations.mjs") },
  curve: { place: "main", load: () => import("./curve.mjs") },
  currents: { place: "side", load: () => import("./currents.mjs") },
  shares: { place: "side", load: () => import("./shares.mjs") },
  maps: { place: "wide", load: () => import("./maps.mjs") },
  profile: { place: "wide", load: () => import("./profile.mjs") },
  table: { place: "foot", load: () => import("./table.mjs") },
};
const PLACES = ["head", "main", "side", "wide", "late", "foot"];

/** @param {string} href */
function style(href) {
  if (document.querySelector(`link[href="${href}"]`)) return Promise.resolve();
  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = href;
  const loaded = new Promise((done) => {
    // A style that is missing leaves a plain page, which still tells the truth.
    link.onload = link.onerror = () => done(undefined);
  });
  document.head.append(link);
  return loaded;
}

/** @type {WeakMap<HTMLElement, Promise<void>>} */
const mounted = new WeakMap();

/** Mount a figure, once however often it is asked. @param {HTMLElement} figure */
export function mount(figure) {
  const done = mounted.get(figure) ?? drawn(figure);
  mounted.set(figure, done);
  return done;
}

/** @param {HTMLElement} figure */
async function drawn(figure) {
  const source = /** @type {HTMLAnchorElement | null} */ (figure.querySelector("a[href$='.json']"));
  try {
    if (source === null) throw new Error("It does not say where its data are.");
    const [{ read, Explainer }, { el }] = await Promise.all([import("./study.mjs"), import("./words.mjs")]);
    const answer = await fetch(source.href);
    if (!answer.ok) throw new Error(`The data could not be loaded (${answer.status}).`);
    const body = await answer.json();
    const styles = [style(new URL("palette.css", ASSETS).href), style(new URL("explainers.css", import.meta.url).href)];
    // The validation page's figure is no study: its data are the numbers that were compared.
    if (String(body?.schema).startsWith("nanopnp/comparison-page/")) {
      const { default: comparison } = await import("./comparison.mjs");
      await Promise.all([...styles, style(new URL("comparison.css", import.meta.url).href)]);
      comparison(body, figure);
      return;
    }
    const explainer = new Explainer(read(body), figure);
    await Promise.all(styles);

    /** @type {Record<string, HTMLElement>} */
    const places = Object.fromEntries(PLACES.map((each) => [each, el("div", { class: `np-x-${each}` })]));
    /** @param {string} place @param {{default: Mount}} part */
    const add = async (place, part) => places[place].append(await part.default(explainer));
    await add("head", await import("./controls.mjs"));
    // What the reader meets whatever the study's page names: why a state has no result, what the numbers are worth,
    // and the same numbers as text.
    const named = [...new Set([...explainer.index.page, "table"])];
    const beside = [await import("./refusal.mjs"), await import("./notes.mjs")];
    const label = await import("./label.mjs");
    const loaded = await Promise.all(named.map((name) => PARTS[/** @type {keyof typeof PARTS} */ (name)]?.load()));
    if (!named.includes("currents")) await add("side", beside[0]);
    for (const [at, name] of named.entries()) {
      const part = PARTS[/** @type {keyof typeof PARTS} */ (name)];
      if (part === undefined) places.foot.append(el("p", {}, `This page cannot draw the part ${name}.`));
      else await add(part.place, loaded[at]);
      // Why there is no result stands in the current's place. The label comes before the reasons, which come and go.
      if (name === "currents") await add("side", beside[0]);
      if (name === "equations") await add("late", { default: (await import("./equations.mjs")).others });
    }
    await add("side", label);
    await add("side", beside[1]);
    const root = el(
      "div",
      { class: "np-x" },
      ...PLACES.map((each) => (each === "side" ? el("div", {}, places[each]) : places[each])),
    );
    if (places.main.childElementCount === 0) root.classList.add("np-x-no-main");
    figure.append(root);
    figure.classList.add("np-x-on");
    explainer.start();
  } catch (error) {
    figure.classList.remove("np-x-on");
    figure.querySelector(".np-x")?.remove();
    const note = document.createElement("p");
    note.className = "np-x-failed";
    note.textContent = `The interactive figure could not be loaded. ${error instanceof Error ? error.message : error}`;
    figure.append(note);
  }
}

/** Mount every explainer under `root`. @param {ParentNode} root */
export async function mountAll(root = document) {
  await Promise.all(
    Array.from(root.querySelectorAll("figure.np-explainer"), (each) => mount(/** @type {HTMLElement} */ (each))),
  );
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => mountAll());
else mountAll();
