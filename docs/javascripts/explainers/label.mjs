// What the numbers are worth: always beside them, and written from the index alone.
import { el, listed, number, valued } from "./words.mjs";

/** @param {import("./study.mjs").Explainer} explainer */
export default function label(explainer) {
  const { index } = explainer;
  const { computed, confirmed, pins, mesh_check: check } = index;
  // The commit behind a version between two releases is the data's to keep.
  const [version] = computed.version.split("+");
  const count = (/** @type {number} */ elements) => elements.toLocaleString("en-GB");
  const moved = check.moved;
  const finer =
    moved === null || moved === undefined
      ? "The current has not yet been compared with that on a second mesh."
      : `On a mesh of ${count(pins.check.elements)} triangles the current differs by ${
          moved < 0.001 ? "less than 0.1%" : `up to ${bound(moved * 100, moved < 0.01 ? 2 : 1)}%`
        } ${checked(explainer)}.`;
  const when = confirmed
    ? `The results were computed with nanopnp ${version} and confirmed with ${confirmed.version.split("+")[0]}.`
    : `The results were computed with nanopnp ${version}.`;
  return el(
    "p",
    { class: "np-x-label" },
    el("strong", {}, "Illustration, not a prediction."),
    ` The equations were solved on a mesh of ${count(pins.mesh.elements)} triangles. ${finer} ${when}`,
    computed.by === "trial" ? " These are trial data, to be replaced before publication." : null,
  );
}

/** A bound rounded up, so that it is never under what it bounds. @param {number} value @param {number} digits */
function bound(value, digits) {
  const scale = 10 ** digits;
  return number(Math.ceil(value * scale) / scale, digits);
}

/**
 * The states whose currents the other mesh was compared at, with their points where they do not stand at every one.
 * @param {import("./study.mjs").Explainer} explainer
 */
function checked(explainer) {
  const { index } = explainer;
  const solved = index.states.filter(
    (each) => each.current_A !== null && each.driven && typeof index.mesh_check.states[each.id]?.current_A === "number",
  );
  const points = [...new Set(solved.map((each) => each.point))];
  const said = solved.length === 1 ? "in the one state compared" : `in the ${solved.length} states compared`;
  if (points.length === index.points.length) return said;
  const at = points.map((point) =>
    explainer
      .places(point)
      .map((place, number) => valued(explainer.axis(number), explainer.axis(number).values[place]))
      .join(" at "),
  );
  return `${said}, ${listed(at)}`;
}
