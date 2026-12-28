// What the reader sets besides the equations: a point on each axis, and the presets.
import { abreast, clear, ended, regular, spacing } from "./axes.mjs";
import { capital, el, listed, measured, number, valued } from "./words.mjs";

/** An axis of up to this many points has a button for each; a longer one has a slider. */
const BUTTONS = 5;
/** The width of a slider and of its handle, and the size of its scale's lettering, in pixels, as the style has them. */
const SLIDER = 280;
const HANDLE = 16;
const LETTERS = 12;

/** @param {import("./study.mjs").Explainer} explainer */
export default function controls(explainer) {
  const groups = explainer.index.axes.map((_, at) => axis(explainer, at));
  const presets = Object.entries(explainer.index.presets).sort(([, a], [, b]) => a - b);
  if (presets.length > 1) {
    const buttons = presets.map(([name, combination]) => {
      const button = el("button", { type: "button" }, capital(name));
      button.onclick = () => explainer.choose(combination);
      explainer.watch(() => button.setAttribute("aria-pressed", String(explainer.combination === combination)));
      return button;
    });
    groups.push(
      el("div", { class: "np-x-choice", role: "group", "aria-label": "Model" }, el("span", {}, "Model"), ...buttons),
    );
  }
  // The state in one sentence, which a screen reader says at each change.
  const spoken = el("p", { class: "np-x-spoken", role: "status" });
  explainer.watch(() => {
    spoken.textContent = said(explainer);
  });
  return el("div", { class: "np-x-controls" }, ...groups, spoken);
}

/** @param {import("./study.mjs").Explainer} explainer @param {number} at */
function axis(explainer, at) {
  const { title, unit, values } = explainer.axis(at);
  const words = values.map((each) => valued({ unit }, each));
  const name = capital(title);
  if (values.length <= BUTTONS) {
    const buttons = words.map((word, place) => {
      const button = el("button", { type: "button" }, word);
      button.onclick = () => explainer.move(at, place);
      explainer.watch(() => button.setAttribute("aria-pressed", String(explainer.places()[at] === place)));
      return button;
    });
    return el("div", { class: "np-x-choice", role: "group", "aria-label": name }, el("span", {}, name), ...buttons);
  }
  const slider = el("input", { type: "range", min: 0, max: values.length - 1, step: 1, "aria-label": name });
  const shown = el("output", {});
  slider.oninput = () => explainer.move(at, Number(slider.value));
  explainer.watch(() => {
    const place = explainer.places()[at];
    slider.value = String(place);
    slider.setAttribute("aria-valuetext", words[place]);
    shown.textContent = words[place];
  });
  const range = el("span", { class: "np-x-range" }, slider, scale(explainer.axis(at)));
  return el("label", { class: "np-x-choice np-x-slide" }, el("span", {}, name), range, shown);
}

/** The scale under a slider: a tick at each value that it stops at, with a label at every one or, where those lack room, at round ones and at the ends. @param {{unit: string, values: unknown[]}} axis */
function scale(axis) {
  const amounts = axis.values.map((each) => (typeof each === "number" ? measured(axis, each).amount : Number.NaN));
  /** Where a value stands: the handle's middle stops half its width short of each end. @param {number} place */
  const along = (place) => HANDLE / 2 + (place / (amounts.length - 1)) * (SLIDER - HANDLE);
  const signed = (/** @type {number} */ value) => String(value).replace("-", "\u2212");
  const numbers = amounts.every((each) => !Number.isNaN(each));
  /** @param {number[]} values */
  const placed = (values) => values.map((each) => ({ at: along(amounts.indexOf(each)), text: signed(each) }));
  /** @param {number[]} values */
  const fits = (values) => clear(placed(values), LETTERS);
  /** @returns {number[]} */
  const labelled = () => {
    if (!numbers) return [];
    if (fits(amounts)) return amounts;
    // A slider stops at its values alone, so a round value between two of them has no place on it.
    const stops = (/** @type {number[]} */ values) => values.every((each) => amounts.includes(each)) && fits(values);
    const rounds = regular(Math.min(...amounts), Math.max(...amounts), stops, spacing(amounts));
    const extremes = [amounts[0], amounts[amounts.length - 1]].filter((each) => !rounds.includes(each));
    const fit = ended(placed(rounds), placed(extremes), (one, other) => abreast(one, other, LETTERS));
    return [...rounds, ...extremes.filter((each) => fit.some(({ text }) => text === signed(each)))];
  };
  const named = labelled();
  // An end of the axis has as long a tick as a named value, whether its own value has room or not.
  const long = (/** @type {number} */ place) => place === 0 || place === amounts.length - 1;
  return el(
    "span",
    { class: "np-x-stops", "aria-hidden": "true" },
    ...amounts.map((each, place) =>
      el(
        "span",
        {
          class: named.includes(each) ? "np-x-named" : long(place) ? "np-x-end" : null,
          style: `left: ${along(place).toFixed(1)}px`,
        },
        named.includes(each) ? signed(each) : "",
      ),
    ),
  );
}

/** Where the present state stands: "at a bias of −150 mV". @param {import("./study.mjs").Explainer} explainer */
export function placed(explainer) {
  const at = explainer.places().map((place, number) => {
    const { title, unit, values } = explainer.axis(number);
    return `a ${title} of ${valued({ unit }, values[place])}`;
  });
  return at.length > 0 ? `at ${listed(at)}` : "";
}

/** The switches that are off: "without advection and the wall factor of the mobility". @param {import("./study.mjs").Explainer} explainer */
export function without(explainer) {
  const off = explainer.off();
  return off.length > 0 ? `without ${explainer.phrase(off).text}` : "";
}

/** @param {import("./study.mjs").Explainer} explainer */
function said(explainer) {
  const state = explainer.state();
  const which = [
    without(explainer) || (explainer.index.switches.length > 0 ? "the full model" : ""),
    placed(explainer),
  ];
  const place = capital(which.filter(Boolean).join(" "));
  if (state.status !== "solved" || state.current_A === null) return `${place}: no result.`;
  const quiet = explainer.off().flatMap((key) => explainer.effect(key) || []);
  return `${place}: ${state.driven ? `a current of ${number(state.current_A * 1e12, 1).replace("\u2212", "minus ")} picoamperes` : "no current"}.${quiet.map((each) => ` ${each}`).join("")}`;
}
