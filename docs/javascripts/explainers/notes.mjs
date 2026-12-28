// What the reader should know of the present state beside its current, each reason in the study's own words.
import { el } from "./words.mjs";

/** @param {import("./study.mjs").Explainer} explainer */
export default function notes(explainer) {
  const box = el("div", { class: "np-x-notes" });
  explainer.watch(() => {
    const { index } = explainer;
    const state = explainer.state();
    const coupled = index.couplings
      .filter((each) => !explainer.isOn(each.switch))
      .map((each) => {
        const [by, taken] = [[each.switch], each.takes].map((keys) => explainer.phrase(keys).text);
        const said = `Switching off ${by} also switches off ${taken}.`;
        return el("p", {}, el("strong", {}, said), " ", each.why);
      });
    const claimed = state.claim === null ? null : el("p", {}, index.claims[state.claim].why);
    box.replaceChildren(...coupled, ...(claimed ? [claimed] : []));
    box.hidden = box.childElementCount === 0;
  });
  return box;
}
