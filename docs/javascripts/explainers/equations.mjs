// The model's equations, as the registry writes them, each part and factor under a name that switches it. The text is
// typeset once and a switch changes its look alone, so that a part that is off can be read and switched on again.
import { katex } from "./katex.mjs";
import { hue, terms } from "./terms.mjs";
import { el, listed, plain, svg } from "./words.mjs";

/**
 * @typedef {import("./study.mjs").Explainer} Explainer
 * @typedef {import("./study.mjs").Mark} Mark
 * @typedef {import("./study.mjs").Equation} Equation
 */

/** The room of a name's button, and of a fixed part's reason under its name, in the name's own type size. */
const ROOM = "\\rule[-0.75em]{0pt}{2.1em}\\kern0.8em";
const REASON = "\\rule{0pt}{4.1em}\\kern2.4em";

/** @param {Explainer} explainer */
export default async function equations(explainer) {
  const { renderToString } = await katex();
  /** @param {string} text @param {boolean} displayMode */
  const math = (text, displayMode) =>
    // `\htmlData` alone is let through: the text is the index's, and no address or style may stand in it.
    renderToString(text, {
      displayMode,
      throwOnError: false,
      strict: false,
      trust: (/** @type {{command: string}} */ { command }) => command === "\\htmlData",
    });
  const colours = new Map(terms(explainer).map((name, at) => [name, hue(at)]));
  const box = el("div", { class: "np-x-equations" });
  /** @type {Equation[] | undefined} */
  let drawn;
  /** @type {(() => void)[]} */
  let marked = [];
  explainer.watch(() => {
    if (drawn !== explainer.equations()) {
      drawn = explainer.equations();
      const lines = drawn.map((line) => equation(explainer, line, math, colours));
      box.replaceChildren(...lines.map((each) => each.block));
      marked = lines.map((each) => each.mark);
    }
    for (const mark of marked) mark();
  });
  return box;
}

/** The switch that a mark stands for, or -1 for one that the study does not vary. @param {Explainer} explainer @param {Mark} mark */
function switchOf({ index }, mark) {
  return mark.kind === "switch" || mark.kind === "factor"
    ? index.switches.findIndex((each) => each.marks.includes(mark.id))
    : -1;
}

/**
 * @param {Explainer} explainer @param {Equation} line @param {(text: string, display: boolean) => string} math
 * @param {Map<string, string>} colours
 */
function equation(explainer, line, math, colours) {
  const marks = new Map(line.marks.map((mark) => [mark.id, mark]));
  const reasoned = line.marks.filter((mark) => mark.kind === "fixed" && mark.place === "above");
  /** @param {string} text */
  const roomy = (text) =>
    line.marks.reduce((all, mark) => {
      const room = reasoned.includes(mark) ? REASON : switchOf(explainer, mark) < 0 ? "" : ROOM;
      return all.replace(
        new RegExp(`(\\\\htmlData\\{name=${mark.id}\\})\\{(\\\\;\\\\text\\{.*?\\}\\\\;)\\}`, "g"),
        (_, name, label) => `${name}{${room}${label}${room}}`,
      );
    }, text);
  const body = el("div", { class: "np-x-math" });
  body.innerHTML = [line.equation, ...line.defines].map((each) => math(roomy(each), true)).join("");
  const strikes = svg("svg", { class: "np-x-strikes", "aria-hidden": "true" });
  body.append(strikes);

  /** @type {{key: number, button: HTMLButtonElement}[]} */
  const buttons = [];
  const note = el("p", { class: "np-x-idle", id: `np-x-idle-${slug(line.title)}`, hidden: true });
  /** @param {Mark} mark @param {string} shown */
  const named = (mark, shown) => {
    const key = switchOf(explainer, mark);
    const colour = colours.get(mark.name);
    const style = colour ? `--np-x-hue: ${colour}` : null;
    if (key < 0) return el("span", { class: "np-x-name np-x-still", style }, shown);
    const button = el("button", { type: "button", class: "np-x-name", style, "aria-label": plain(mark.name) }, shown);
    button.onclick = () => explainer.press(key);
    buttons.push({ key, button });
    return button;
  };

  // Each place where a part stands, in reading order, with the place that the text reserves for its name there.
  /** @type {Map<string, number>} */
  const met = new Map();
  /** @type {{name: HTMLElement, over: HTMLElement, part: HTMLElement}[]} */
  const placed = [];
  for (const part of /** @type {NodeListOf<HTMLElement>} */ (body.querySelectorAll(".katex-html [data-part]"))) {
    const mark = marks.get(part.dataset.part ?? "");
    if (mark === undefined || mark.place === "title") continue;
    const at = met.get(mark.id) ?? 0;
    met.set(mark.id, at + 1);
    const over = /** @type {HTMLElement | undefined} */ (
      body.querySelectorAll(`.katex-html [data-name="${mark.id}"]`)[at]
    );
    if (over === undefined) continue;
    const name = named(mark, mark.label);
    if (reasoned.includes(mark)) {
      name.classList.add("np-x-reasoned");
      name.append(el("small", {}, mark.why));
    }
    body.append(name);
    placed.push({ name, over, part });
  }
  body.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target.closest("[data-part]") : null;
    const mark = marks.get(/** @type {HTMLElement | null} */ (target)?.dataset.part ?? "");
    const key = mark === undefined ? -1 : switchOf(explainer, mark);
    if (key >= 0) explainer.press(key);
  });

  const title = line.marks.find((mark) => mark.place === "title");
  const clause = explainer.links.get(line.clause);
  const block = el(
    "section",
    { class: "np-x-equation", "aria-label": line.title },
    el(
      "div",
      { class: "np-x-title" },
      el("h4", {}, title ? named(title, title.label) : line.title),
      clause ? el("a", { href: clause }, line.clause) : null,
    ),
    body,
    ...[...line.notes, ...reasons(line, reasoned)].map((each) => sentence(each, math)),
    note,
  );

  /** @param {string} id */
  const parts = (id) =>
    /** @type {NodeListOf<HTMLElement>} */ (body.querySelectorAll(`.katex-html [data-part="${id}"]`));
  /** @param {Mark} mark */
  const isOff = (mark) => {
    const key = switchOf(explainer, mark);
    return key >= 0 && !explainer.isOn(key);
  };

  // An equation wider than its room fades where more of it follows.
  const more = () => {
    body.classList.toggle("np-x-more", body.scrollWidth - body.scrollLeft - body.clientWidth > 4);
  };
  body.addEventListener("scroll", more, { passive: true });

  const place = () => {
    const from = body.getBoundingClientRect();
    if (from.width === 0) return;
    const left = body.scrollLeft - from.left;
    const top = body.scrollTop - from.top;
    for (const { name, over, part } of placed) {
      const box = (name.classList.contains("np-x-reasoned") ? extent(part) : over.getBoundingClientRect()) ?? from;
      const line = over.getBoundingClientRect();
      name.style.left = `${box.left + box.width / 2 + left}px`;
      name.style.top = `${(name.classList.contains("np-x-reasoned") ? line.bottom : line.top + line.height / 2) + top}px`;
      if (name.classList.contains("np-x-reasoned")) name.style.width = `${box.width}px`;
    }
    more();
    strikes.setAttribute("width", String(body.scrollWidth));
    strikes.setAttribute("height", String(body.scrollHeight));
    strikes.replaceChildren(
      ...line.marks.filter(isOff).flatMap((mark) =>
        Array.from(parts(mark.id)).flatMap((part) => {
          const box = extent(part);
          if (box === null) return [];
          const middle = (box.top + box.bottom) / 2 + top;
          return [svg("line", { x1: box.left + left - 2, x2: box.right + left + 2, y1: middle, y2: middle })];
        }),
      ),
    );
  };
  new ResizeObserver(place).observe(body);
  document.fonts.ready.then(place);

  const mark = () => {
    /** @type {Map<string, string[]>} */
    const idle = new Map();
    for (const { key, button } of buttons) {
      const on = explainer.isOn(key);
      const why = explainer.idle(key);
      button.setAttribute("aria-pressed", String(on));
      button.classList.toggle("np-x-idles", why !== "");
      if (why) button.setAttribute("aria-describedby", note.id);
      else button.removeAttribute("aria-describedby");
      if (why) idle.set(why, [...new Set([...(idle.get(why) ?? []), explainer.named(key)])]);
    }
    note.hidden = idle.size === 0;
    note.textContent = [...idle].map(([why, names]) => `${listed(names)}: ${lower(why)}`).join(" ");
    for (const each of line.marks) {
      const key = switchOf(explainer, each);
      for (const part of parts(each.id)) {
        part.classList.toggle("np-x-off", isOff(each) || (key >= 0 && explainer.idle(key) !== ""));
        part.classList.toggle("np-x-switches", key >= 0);
      }
    }
    place();
  };
  return { block, mark };
}

/** Why the parts without a switch have none, each reason once. @param {Equation} line @param {Mark[]} reasoned */
function reasons(line, reasoned) {
  /** @type {Map<string, string[]>} */
  const found = new Map();
  for (const mark of line.marks) {
    if (mark.why && !reasoned.includes(mark)) found.set(mark.why, [...(found.get(mark.why) ?? []), plain(mark.name)]);
  }
  return [...found].map(([why, names]) => `${listed(names)}: ${lower(why)}`);
}

/** A sentence with its mathematics between $ signs. @param {string} text @param {(text: string, display: boolean) => string} math */
function sentence(text, math) {
  const line = el("p", { class: "np-x-note" });
  text.split("$").forEach((each, at) => {
    if (at % 2 === 0) line.append(each);
    else line.append(Object.assign(document.createElement("span"), { innerHTML: math(each, false) }));
  });
  return line;
}

/** The box of what a part of the mathematics draws: an inline box of its own is as tall as its font. @param {HTMLElement} part */
function extent(part) {
  const boxes = Array.from(part.querySelectorAll("*"))
    .filter(
      (each) =>
        // KaTeX props some of its lines up with a blank of no width, which is no sign of the text's.
        each.childElementCount === 0 && !/^[\s\u200b]*$/.test(each.textContent ?? "") && !each.closest("[data-name]"),
    )
    .map((each) => each.getBoundingClientRect())
    .filter((each) => each.width > 0);
  if (boxes.length === 0) return null;
  const left = Math.min(...boxes.map((each) => each.left));
  const right = Math.max(...boxes.map((each) => each.right));
  const top = Math.min(...boxes.map((each) => each.top));
  const bottom = Math.max(...boxes.map((each) => each.bottom));
  return { left, right, top, bottom, width: right - left };
}

/** @param {string} text */
const lower = (text) => text.charAt(0).toLowerCase() + text.slice(1);

/** @param {string} text */
const slug = (text) => text.toLowerCase().replace(/[^a-z0-9]+/g, "-");
