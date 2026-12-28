// What the numbers are worth: always beside them, and written from the index alone.
import { el, number } from "./words.mjs";

/** @param {import("./study.mjs").Explainer} explainer */
export default function label({ index }) {
  const { computed, confirmed, pins, mesh_check: check } = index;
  const count = (/** @type {number} */ elements) => elements.toLocaleString("en-GB");
  const moved = check.moved;
  const finer =
    moved === null || moved === undefined
      ? "No other mesh has checked it yet."
      : `On ${count(pins.check.elements)} triangles the current moves by ${
          moved < 0.0005 ? "less than 0.1%" : `up to ${number(moved * 100, moved < 0.01 ? 2 : 1)}%`
        }.`;
  const when = confirmed
    ? `Computed with ${computed.version}, checked against ${confirmed.version}.`
    : `Computed with nanopnp ${computed.version}.`;
  return el(
    "p",
    { class: "np-x-label" },
    el("strong", {}, "Illustration, not a prediction."),
    ` Solved on a mesh of ${count(pins.mesh.elements)} triangles. ${finer} ${when}`,
    computed.by === "trial" ? " These are trial data, to be replaced before publication." : null,
  );
}
