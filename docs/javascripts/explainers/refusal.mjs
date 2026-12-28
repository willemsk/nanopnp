// A state without a solution: why, in plain words with the solver's own behind them, and the solved states one press away.
import { el, number, pA } from "./words.mjs";

const TITLES = {
  refused: "This result was rejected",
  "not converged": "The solver did not converge",
  "not computed": "This state was not computed",
};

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
      said.push(
        `On a mesh of ${elements} triangles the same state passes every check, with a current of ${pA(checked.current_A)}.`,
      );
    box.replaceChildren(
      el("h4", {}, TITLES[state.status]),
      ...said.map((each) => el("p", {}, each)),
      ...(message ? [el("details", {}, el("summary", {}, "Message from the solver"), el("p", {}, message))] : []),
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
      said: [
        "The iteration did not converge from any of the initial states that were tried, so there is no solution to check.",
      ],
      message: state.why,
    };
  if (state.refusal === null) return { said: [state.why], message: "" };
  const { text, said } = state.refusal;
  return {
    said: [
      said || text,
      ...place(explainer, state.refusal),
      "The solver tests every solution against such limits and discards any that does not meet them.",
    ],
    message: said ? text : "",
  };
}

/** Where the check failed. @param {import("./study.mjs").Explainer} explainer @param {import("./study.mjs").Refusal} refusal */
function place({ index }, { r_nm: r, z_nm: z }) {
  if (r === null || z === null) return [];
  // No line ends within a coordinate.
  const at = `r = ${number(r, 1)} nm, z = ${number(z, 1)} nm`.replace(/ (?!z)/g, "\u00a0");
  const { step_nm: grid, r_nm: out, z_nm: up } = index.grid;
  const seen = r <= out[0] + grid * (out[1] - 1) && z >= up[0] && z <= up[0] + grid * (up[1] - 1);
  return [
    index.page.includes("maps") && seen
      ? `The rings on the maps mark the position, ${at}.`
      : `The position is ${at}${index.page.includes("maps") ? ", outside the region of the maps" : ""}.`,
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
      `Switch ${explainer.isOn(key) ? "off" : "on"} ${explainer.phrase([key]).text}`,
      el("span", {}, pA(state.driven ? current : 0)),
    );
    button.onclick = () => explainer.press(key);
    return button;
  });
  if (buttons.length === 0) return [];
  return [
    el("p", {}, "Each of these changes leads to a state with a result:"),
    el("div", { class: "np-x-near" }, ...buttons),
  ];
}
