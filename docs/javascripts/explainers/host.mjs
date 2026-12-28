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
const PLACES = ["head", "main", "side", "wide", "foot"];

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
    if (source === null) throw new Error("The figure names no data.");
    const [{ read, Explainer }, { el }] = await Promise.all([import("./study.mjs"), import("./words.mjs")]);
    const answer = await fetch(source.href);
    if (!answer.ok) throw new Error(`The data could not be loaded (${answer.status}).`);
    const explainer = new Explainer(read(await answer.json()), figure);
    await Promise.all([
      style(new URL("palette.css", ASSETS).href),
      style(new URL("explainers.css", import.meta.url).href),
    ]);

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
    if (!named.includes("currents")) for (const each of beside) await add("side", each);
    for (const [at, name] of named.entries()) {
      const part = PARTS[/** @type {keyof typeof PARTS} */ (name)];
      if (part === undefined) places.foot.append(el("p", {}, `This page cannot draw the part ${name}.`));
      else await add(part.place, loaded[at]);
      if (name === "currents") for (const each of beside) await add("side", each);
    }
    await add("side", label);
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
    note.textContent = `This figure cannot be operated. ${error instanceof Error ? error.message : error}`;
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
