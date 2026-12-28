// A state without a solution: why, in plain words with the solver's own behind them, and the solved states one press away.
import { el, number, pA } from "./words.mjs";

const TITLES = { refused: "Refused result", "not converged": "Unfinished solve", "not computed": "Not computed" };

/** @param {import("./study.mjs").Explainer} explainer */
export default function refusal(explainer) {
  const box = el("div", { class: "np-x-refusal", hidden: true });
  explainer.watch(() => {
    const state = explainer.state();
    box.hidden = state.status === "solved";
    if (state.status === "solved") return box.replaceChildren();
    const checked = explainer.index.mesh_check.states[state.id];
    const elements = explainer.index.pins.check.elements.toLocaleString("en-GB");
    const { said, message } = reason(explainer, state);
    if (checked?.status === "solved" && checked.current_A !== null)
      said.push(`A mesh of ${elements} triangles does solve it: ${pA(checked.current_A)}.`);
    box.replaceChildren(
      el("h4", {}, TITLES[state.status]),
      ...said.map((each) => el("p", {}, each)),
      ...(message ? [el("details", {}, el("summary", {}, "Solver\u2019s message"), el("p", {}, message))] : []),
      ...near(explainer),
    );
  });
  return box;
}

/**
 * Why the state has no result, and the solver's own words where the page has plainer ones.
 * @param {import("./study.mjs").Explainer} explainer @param {import("./study.mjs").State} state
 */
function reason(explainer, state) {
  if (state.status === "not converged")
    return {
      said: ["The solver came to no solution from any start that it tried. No check refused one."],
      message: state.why,
    };
  if (state.refusal === null) return { said: [state.why], message: "" };
  const { text, said } = state.refusal;
  return {
    said: [
      said || text,
      ...place(explainer, state.refusal),
      "The solver checks every result and gives none that fails.",
    ],
    message: said ? text : "",
  };
}

/** Where the check failed. @param {import("./study.mjs").Explainer} explainer @param {import("./study.mjs").Refusal} refusal */
function place({ index }, { r_nm: r, z_nm: z }) {
  if (r === null || z === null) return [];
  const at = `r = ${number(r, 1)} nm, z = ${number(z, 1)} nm`;
  const { step_nm: grid, r_nm: out, z_nm: up } = index.grid;
  const seen = r <= out[0] + grid * (out[1] - 1) && z >= up[0] && z <= up[0] + grid * (up[1] - 1);
  return [
    index.page.includes("maps") && seen
      ? `The rings on the maps mark the place: ${at}.`
      : `The place is at ${at}${index.page.includes("maps") ? ", outside the maps" : ""}.`,
  ];
}

/** A button for each solved state that one press reaches. @param {import("./study.mjs").Explainer} explainer */
function near(explainer) {
  const every = explainer.index.switches.flatMap((_, key) => {
    const state = explainer.state(explainer.pressed(key));
    return state.status === "solved" && state.current_A !== null ? [{ key, state, current: state.current_A }] : [];
  });
  // Where nothing moves there is little to go to, so such a state is offered only if no other is.
  const moving = every.filter(({ state }) => state.driven);
  const buttons = (moving.length > 0 ? moving : every).map(({ key, state, current }) => {
    const button = el(
      "button",
      { type: "button" },
      `Turn ${explainer.named(key)} ${explainer.isOn(key) ? "off" : "on"}`,
      el("span", {}, pA(state.driven ? current : 0)),
    );
    button.onclick = () => explainer.press(key);
    return button;
  });
  if (buttons.length === 0) return [];
  return [el("p", {}, "One change gives a result:"), el("div", { class: "np-x-near" }, ...buttons)];
}
