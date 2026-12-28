// The model's equations, as the registry writes them, each part and factor under a name that switches it. The text is
// typeset once and a switch changes its look alone, so that a part that is off can be read and switched on again.
import { katex } from "./katex.mjs";
import { hue, terms } from "./terms.mjs";
import { capital, el, lower, phrased, plain, svg } from "./words.mjs";

/**
 * @typedef {import("./study.mjs").Explainer} Explainer
 * @typedef {import("./study.mjs").Mark} Mark
 * @typedef {import("./study.mjs").Equation} Equation
 */

/** The room of a name's button, and of a fixed part's reason under its name, in the name's own type size. */
const ROOM = "\\rule[-0.75em]{0pt}{2.1em}\\kern0.8em";
const REASON = "\\rule{0pt}{4.1em}\\kern2.4em";

/** A page this narrow has a line for each term of a flux. */
const NARROW = "(max-width: 700px)";
/** An equation that explains more symbols than this stands in a row of its own. */
const MANY = 6;
/** How `nanopnp.physics.equations` writes a new line of an equation, and the start of a named part that joins one. */
const NEW_LINE = "\\\\[1.3em] &\\qquad ";
const JOINED = / ([+-]) (\\overbrace\{\\htmlData\{part=)/g;

/** The equations with a part to switch, under what their buttons mean. @param {Explainer} explainer */
export default async function equations(explainer) {
  const factors = Object.entries(explainer.index.factors).flatMap(([label, meaning], at) => [
    at > 0 ? ", and one labelled " : " A factor labelled ",
    el("strong", {}, label),
    at > 0 ? ` ${meaning}` : ` describes ${meaning}`,
  ]);
  const hint = el(
    "p",
    { class: "np-x-hint" },
    "Select a name, or the corresponding part of an equation, to switch it off or on.",
    ...factors,
    factors.length > 0 ? "." : null,
  );
  return el("div", {}, hint, await written(explainer, true));
}

/** The equations that nothing here switches, for a place after the maps. @param {Explainer} explainer */
export async function others(explainer) {
  const title = el("h4", { class: "np-x-late-title" }, "Supporting equations");
  const box = el("div", {}, title, await written(explainer, false));
  explainer.watch(() => {
    box.hidden = explainer.equations().every((line) => switches(explainer, line));
  });
  return box;
}

/** Whether an equation has a part with a switch. @param {Explainer} explainer @param {Equation} line */
function switches(explainer, line) {
  return line.marks.some((mark) => switchOf(explainer, mark) >= 0);
}

/** @param {Explainer} explainer @param {boolean} switching Whether to write the equations with a switch, or the rest. */
async function written(explainer, switching) {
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
  const narrow = matchMedia(NARROW);
  /** @type {Equation[] | undefined} */
  let drawn;
  let folded = false;
  /** @type {(() => void)[]} */
  let marked = [];
  const draw = () => {
    if (drawn !== explainer.equations() || folded !== narrow.matches) {
      drawn = explainer.equations();
      folded = narrow.matches;
      const lines = drawn
        .filter((line) => switches(explainer, line) === switching)
        .map((line) => equation(explainer, folded ? { ...line, equation: fold(line.equation) } : line, math, colours));
      box.replaceChildren(...lines.map((each) => each.block));
      marked = lines.map((each) => each.mark);
    }
    for (const mark of marked) mark();
  };
  explainer.watch(draw);
  narrow.addEventListener("change", draw);
  return box;
}

/** An equation of several lines, with each named part that joins it on a line of its own. @param {string} text */
function fold(text) {
  if (!text.includes("\\begin{aligned}")) return text;
  return text.replaceAll(NEW_LINE, "").replace(JOINED, (_, sign, part) => ` \\\\[1.3em] &\\; ${sign} ${part}`);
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
  // Why parts have gone idle stands beside the switch that caused it, and under the parts where that is elsewhere.
  const note = el("p", { class: "np-x-idle", id: `np-x-idle-${slug(line.title)}`, hidden: true });
  /** @param {Mark} mark @param {string} shown */
  const named = (mark, shown) => {
    const key = switchOf(explainer, mark);
    const colour = colours.get(mark.name);
    const style = colour ? `--np-x-hue: ${colour}` : null;
    if (key < 0) return el("span", { class: "np-x-name np-x-still", style }, shown);
    const name = plain(mark.name);
    const button = el(
      "button",
      { type: "button", class: "np-x-name", style, "aria-label": name, title: name === shown ? null : name },
      shown,
    );
    button.onclick = () => explainer.press(key);
    buttons.push({ key, button });
    return button;
  };

  // Each place where a part stands, in reading order, with the place that the text reserves for its name there.
  /** @type {Map<string, number>} */
  const met = new Map();
  /** @type {{mark: Mark, name: HTMLElement, over: HTMLElement, part: HTMLElement}[]} */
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
    name.classList.add(mark.place === "above" ? "np-x-over" : "np-x-under");
    if (reasoned.includes(mark)) {
      name.classList.add("np-x-reasoned");
      name.append(el("small", {}, mark.why));
    }
    body.append(name);
    placed.push({ mark, name, over, part });
  }
  body.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target.closest("[data-part]") : null;
    const mark = marks.get(/** @type {HTMLElement | null} */ (target)?.dataset.part ?? "");
    const key = mark === undefined ? -1 : switchOf(explainer, mark);
    if (key >= 0) explainer.press(key);
  });

  const title = line.marks.find((mark) => mark.place === "title");
  const heads = title !== undefined && switchOf(explainer, title) >= 0;
  const clause = explainer.links.get(line.clause);
  const sentences = [...about(title), ...line.notes, ...reasons(line, reasoned)].map((each) => sentence(each, math));
  const block = el(
    "section",
    { class: line.symbols.length > MANY ? "np-x-equation np-x-many" : "np-x-equation", "aria-label": line.title },
    el(
      "div",
      { class: "np-x-title" },
      el("h4", {}, title ? named(title, title.label) : line.title),
      clause ? el("a", { href: clause }, line.clause) : null,
    ),
    heads ? note : null,
    body,
    heads ? null : note,
    ...sentences,
    line.symbols.length > 0 ? meanings(line.symbols, math) : null,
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
    // Aslant, so that no line lies along a fraction's or through a minus. An equation that is off as a whole is struck
    // at its title, and what a part defines on another line is grey.
    // A part that is on and without effect has a dotted frame, and is not struck.
    /** @param {typeof placed[number]} each @returns {SVGElement[]} */
    const over = ({ mark, name, part }) => {
      const key = switchOf(explainer, mark);
      if (key >= 0 && explainer.idle(key) && !name.classList.contains("np-x-inside")) {
        const frame = explainer.causes(key).length > 0 ? extent(part) : null;
        if (frame === null) return [];
        return [
          svg("rect", {
            x: frame.left + left - 5,
            y: frame.top + top - 4,
            width: frame.width + 10,
            height: frame.bottom - frame.top + 8,
            rx: 4,
          }),
        ];
      }
      const box = isOff(mark) ? extent(part) : null;
      if (box === null) return [];
      const [y1, y2] = [box.bottom + top + 1, box.top + top - 1];
      return [svg("line", { x1: box.left + left - 2, x2: box.right + left + 2, y1, y2 })];
    };
    strikes.replaceChildren(...placed.flatMap(over));
  };
  new ResizeObserver(place).observe(body);
  document.fonts.ready.then(place);

  /** Why parts here have no effect, or leave others so, each reason once. */
  const said = () => {
    /** @type {string[]} */
    const found = [];
    /** @type {Set<number>} */
    const told = new Set();
    const keys = [...new Set(line.marks.map((each) => switchOf(explainer, each)))].filter((key) => key >= 0);
    for (const key of keys) {
      if (explainer.isOn(key)) continue;
      // One switch may stand at two equations, and the first says what follows. A narrow page folds a copy of each.
      const first = explainer.equations().find((each) => each.marks.some((one) => switchOf(explainer, one) === key));
      if (first?.title !== line.title) {
        if (heads && title)
          found.push(
            `${capital(phrased([title]).text)} is switched off together with ${explainer.phrase([key]).text}.`,
          );
        continue;
      }
      if (explainer.effect(key)) found.push(explainer.effect(key));
      for (const each of explainer.quiets(key)) told.add(each);
    }
    /** @type {Map<string, {idle: Mark[], causes: number[]}>} */
    const rest = new Map();
    for (const key of keys) {
      if (!explainer.idle(key) || told.has(key)) continue;
      const causes = explainer.causes(key);
      const held = rest.get(causes.join()) ?? { idle: [], causes };
      // One switch may have another name here than at the equation where it stands first.
      const own = line.marks.filter((each) => switchOf(explainer, each) === key);
      held.idle.push(...new Map(own.map((each) => [each.name, each])).values());
      rest.set(causes.join(), held);
    }
    for (const { idle, causes } of rest.values()) found.push(explainer.idling(phrased(idle), causes));
    return [...found, ...lasting()].join(" ");
  };

  /** Which factors of a part that is off still act on another that is on. */
  const lasting = () => {
    /** @type {Map<string, {factors: Mark[], off: Mark[], on: Mark[]}>} */
    const found = new Map();
    for (const factor of line.marks) {
      const key = switchOf(explainer, factor);
      if (key < 0 || !explainer.isOn(key) || explainer.idle(key)) continue;
      const holders = factor.within.flatMap((id) => marks.get(id) ?? []);
      const [off, on] = [holders.filter(isOff), holders.filter((each) => !isOff(each))];
      if (off.length === 0 || on.length === 0) continue;
      const held = found.get(factor.within.join()) ?? { factors: [], off, on };
      held.factors.push(factor);
      found.set(factor.within.join(), held);
    }
    return Array.from(found.values(), ({ factors, off, on }) => {
      const [what, gone] = [phrased(factors), phrased(off)];
      const still = `${capital(what.text)} still ${what.many ? "affect" : "affects"} ${phrased(on).text}`;
      return `${still}, although ${gone.text} ${gone.many ? "are" : "is"} switched off.`;
    });
  };

  const mark = () => {
    for (const { key, button } of buttons) {
      const idle = explainer.idle(key);
      button.setAttribute("aria-pressed", String(explainer.isOn(key)));
      button.classList.toggle("np-x-idles", idle);
      button.querySelector("small")?.remove();
      if (idle) button.append(el("small", {}, "no effect"));
      if (idle) button.setAttribute("aria-describedby", note.id);
      else button.removeAttribute("aria-describedby");
    }
    // An equation that is off, or that needs one which is, stands grey, and what it says of being on is hidden.
    const whole = title ? [title] : line.marks.filter((each) => each.place === "above");
    const unmet = whole.map((each) => (switchOf(explainer, each) < 0 ? explainer.unmet(each) : []));
    const moot = unmet.length > 0 && unmet.every((each) => each.length > 0);
    const rests = moot || (title !== undefined && isOff(title));
    block.classList.toggle("np-x-rest", rests);
    for (const each of sentences) each.hidden = rests;
    note.textContent = moot
      ? explainer.idling({ text: `the ${lower(line.title)} equation`, many: false }, [...new Set(unmet.flat())])
      : said();
    note.hidden = note.textContent === "";
    for (const each of line.marks) {
      const key = switchOf(explainer, each);
      for (const part of parts(each.id)) {
        part.classList.toggle("np-x-off", isOff(each) || (key >= 0 && explainer.idle(key)));
        part.classList.toggle("np-x-switches", key >= 0);
      }
    }
    // A factor may stand in a part that is off and in another that is on: the first of its names is quiet.
    for (const { name, part } of placed) {
      const holder = /** @type {HTMLElement | null | undefined} */ (part.parentElement?.closest("[data-part]"));
      const held = marks.get(holder?.dataset.part ?? "");
      name.classList.toggle("np-x-inside", held !== undefined && isOff(held));
    }
    place();
  };
  return { block, mark };
}

/** What the reason of an equation without a switch says, which stands first, right under its title. @param {Mark | undefined} title */
function about(title) {
  if (title === undefined || title.kind !== "fixed" || !title.why) return [];
  return [title.why.replace(/^This equation\b/, `The ${title.name} equation`)];
}

/** Why the other parts without a switch have none, each reason once. @param {Equation} line @param {Mark[]} reasoned */
function reasons(line, reasoned) {
  /** A mark may stand at several places of an equation. @param {(mark: Mark) => boolean} wanted */
  const named = (wanted) => {
    const found = line.marks.filter((mark) => mark.why && !reasoned.includes(mark) && wanted(mark));
    return phrased([...new Map(found.map((mark) => [mark.name, mark])).values()]);
  };
  const fixed = line.marks.filter((mark) => mark.kind === "fixed" && mark.place !== "title").map((mark) => mark.why);
  const held = named((mark) => mark.kind === "held");
  return [
    ...[...new Set(fixed)]
      .map((why) => ({ why, what: named((mark) => mark.kind === "fixed" && mark.why === why) }))
      .filter(({ what }) => what.text !== "")
      .map(({ why, what }) => `${capital(what.text)} cannot be switched off. ${why}`),
    ...(held.text
      ? [`${capital(held.text)} ${held.many ? "remain" : "remains"} switched on throughout this page.`]
      : []),
  ];
}

/** What each symbol stands for. @param {[string, string][]} symbols @param {(text: string, display: boolean) => string} math */
function meanings(symbols, math) {
  const line = el("p", { class: "np-x-note np-x-symbols" });
  for (const [tex, meaning] of symbols) {
    line.append(el("span", {}, ...sentence(`$${tex}$ ${meaning}`, math).childNodes), " ");
  }
  return line;
}

/** A sentence with its mathematics between $ signs. @param {string} text @param {(text: string, display: boolean) => string} math */
function sentence(text, math) {
  const line = el("p", { class: "np-x-note" });
  const parts = text.split("$");
  parts.forEach((each, at) => {
    // The mark that follows an expression stays on its line.
    const [mark] = at > 0 ? (/^[.,;:]/.exec(each) ?? [""]) : [""];
    if (at % 2 === 0) line.append(each.slice(mark.length));
    else {
      const [after] = /^[.,;:]/.exec(parts[at + 1] ?? "") ?? [""];
      const own = Object.assign(document.createElement("span"), { innerHTML: math(each, false) });
      line.append(el("span", { class: "np-x-whole" }, own, after));
    }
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
const slug = (text) => text.toLowerCase().replace(/[^a-z0-9]+/g, "-");
