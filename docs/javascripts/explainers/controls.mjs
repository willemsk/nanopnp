// What the reader sets besides the equations: a point on each axis, and the presets.
import { capital, el, listed, valued } from "./words.mjs";

/** An axis of up to this many points has a button for each; a longer one has a slider. */
const BUTTONS = 5;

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
  return el("label", { class: "np-x-choice np-x-slide" }, el("span", {}, name), slider, shown);
}

/** Where the present state stands: "at a bias of −150 mV". @param {import("./study.mjs").Explainer} explainer */
export function placed(explainer) {
  const at = explainer.places().map((place, number) => {
    const { title, unit, values } = explainer.axis(number);
    return `a ${title} of ${valued({ unit }, values[place])}`;
  });
  return at.length > 0 ? `at ${listed(at)}` : "";
}

/** The switches that are off: "without Advection and Mobility, wall". @param {import("./study.mjs").Explainer} explainer */
export function without(explainer) {
  const names = explainer.off().map((key) => explainer.named(key));
  // A name may hold a comma of its own, as a factor's does.
  return names.length > 0 ? `without ${listed(names.map((name) => name.replace(/, (\w+)$/, " ($1)")))}` : "";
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
  return `${place}: ${state.driven ? `a current of ${(state.current_A * 1e12).toFixed(1).replace("-", "minus ")} picoamperes` : "no current"}.`;
}
