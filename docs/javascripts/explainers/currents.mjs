// The current of the present state: the one number that every switch is read by.
import { placed, without } from "./controls.mjs";
import { species } from "./terms.mjs";
import { capital, compared, el, ion, NONE_A, pA } from "./words.mjs";

/** With more switches off than this, their number stands for their names. */
const NAMES = 3;

/** @param {import("./study.mjs").Explainer} explainer */
export default function currents(explainer) {
  const which = el("p", { class: "np-x-which" });
  const total = el("p", { class: "np-x-total" });
  const change = el("p", { class: "np-x-change" });
  change.hidden = explainer.index.switches.length === 0;
  const ions = el("dl", { class: "np-x-ions" });
  // On a narrow page the current stays in sight and the reasons beside it do not, so it names them.
  const why = el("button", { type: "button", class: "np-x-why" }, "Reason");
  // The maps stand below the equations, so a press there moves what the reader cannot see.
  const below = el("button", { type: "button", class: "np-x-below" }, "Maps");
  below.hidden = !explainer.index.page.includes("maps");
  below.onclick = () => explainer.figure.querySelector(".np-x-maps")?.scrollIntoView({ block: "start" });
  why.onclick = () => explainer.figure.querySelector(".np-x-notes")?.scrollIntoView({ block: "center" });
  explainer.watch(() => {
    why.hidden = explainer.index.couplings.every((each) => explainer.isOn(each.switch));
    const state = explainer.state();
    const off = explainer.off().length;
    const switches = explainer.index.switches.length;
    which.textContent = capital(
      switches === 0
        ? placed(explainer)
        : off === 0
          ? "the full model"
          : off <= NAMES
            ? without(explainer)
            : `without ${off} of ${switches} parts`,
    );
    const solved = state.status === "solved" && state.current_A !== null;
    const current = solved && state.driven ? state.current_A : 0;
    total.replaceChildren(solved ? pA(current ?? 0) : "No result", ...towards(current ?? 0));
    change.textContent =
      solved && state.current_A !== null && off > 0
        ? state.driven
          ? capital(compared(state.current_A, explainer.state(0).current_A))
          : "Neither ion carries a net current."
        : "";
    ions.hidden = !solved;
    ions.replaceChildren(
      ...species(explainer)
        .filter((name) => name in state.currents_A)
        .map((name) =>
          el(
            "div",
            { class: name.endsWith("-") ? "np-x-anion" : "np-x-cation" },
            el("dt", {}, ion(name)),
            el("dd", {}, pA(state.driven ? state.currents_A[name] : 0)),
          ),
        ),
    );
  });
  return el("div", { class: "np-x-current" }, which, total, change, ions, el("p", { class: "np-x-go" }, why, below));
}

/** Which way positive charge goes: a positive current flows from trans to cis (NUM-24). @param {number} amperes */
function towards(amperes) {
  if (Math.abs(amperes) < NONE_A) return [];
  return [" ", el("small", {}, `towards ${amperes > 0 ? "cis" : "trans"}`)];
}
