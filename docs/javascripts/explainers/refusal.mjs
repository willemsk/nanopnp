// A state without a solution: why, in the words of the check that refused it, and the solved states one press away.
import { el, pA } from "./words.mjs";

/** @param {import("./study.mjs").Explainer} explainer */
export default function refusal(explainer) {
  const box = el("div", { class: "np-x-refusal", hidden: true });
  explainer.watch(() => {
    const state = explainer.state();
    box.hidden = state.status === "solved";
    if (box.hidden) return box.replaceChildren();
    const checked = explainer.index.mesh_check.states[state.id];
    const elements = explainer.index.pins.check.elements.toLocaleString("en-GB");
    const said = [state.refusal?.text ?? state.why];
    if (state.refusal) said.push("The solver checks every result and gives none that fails.");
    if (checked?.status === "solved" && checked.current_A !== null)
      said.push(`A mesh of ${elements} triangles does solve it: ${pA(checked.current_A)}.`);
    box.replaceChildren(
      el("h4", {}, state.status === "refused" ? "This combination has no result" : "This combination was not computed"),
      ...said.map((each) => el("p", {}, each)),
      ...near(explainer),
    );
  });
  return box;
}

/** A button for each solved state that one press reaches. @param {import("./study.mjs").Explainer} explainer */
function near(explainer) {
  const buttons = explainer.index.switches.flatMap((_, key) => {
    const to = explainer.pressed(key);
    const state = explainer.state(to);
    if (state.status !== "solved" || state.current_A === null) return [];
    const turned = explainer.isOn(key) ? "off" : "on";
    const button = el(
      "button",
      { type: "button" },
      `Turn ${explainer.named(key)} ${turned}`,
      el("span", {}, pA(state.current_A)),
    );
    button.onclick = () => explainer.choose(to);
    return [button];
  });
  if (buttons.length === 0) return [];
  return [el("p", {}, "One change gives a result:"), el("div", { class: "np-x-near" }, ...buttons)];
}
