// The terms of the ions' fluxes, in the order in which the equations write them, and the colour of each.

/** The palette names six; `nanopnp.plot.style` holds them. */
const HUES = 6;

/** Every term that carries a current in some state of the study. @param {import("./study.mjs").Explainer} explainer */
export function terms({ index }) {
  const carried = new Set(
    index.states.flatMap((state) => Object.values(state.terms_A).flatMap((each) => Object.keys(each))),
  );
  const written = index.equations.flat().flatMap((line) => line.marks.map((mark) => mark.name));
  return [...new Set([...written.filter((name) => carried.has(name)), ...carried])];
}

/** The ions of the study, those of positive charge first. @param {import("./study.mjs").Explainer} explainer */
export function species({ index }) {
  const names = [...new Set(index.states.flatMap((state) => Object.keys(state.currents_A)))];
  return names.sort((a, b) => Number(a.endsWith("-")) - Number(b.endsWith("-")));
}

/** The colour of a term by its place among them; one past the palette's is drawn in ink, with a pattern. @param {number} at */
export function hue(at) {
  return at < HUES ? `var(--np-term-${at + 1})` : "var(--np-ink)";
}

/** @param {number} at */
export function patterned(at) {
  return at >= HUES;
}
