// Each term's current over the height of the pore, for the states whose profile the index holds. A term's own current
// changes from height to height; their sum, the ion's, does not.

import { clear, regular } from "./axes.mjs";
import { hue, patterned, terms } from "./terms.mjs";
import { el, ion, number, pA, svg } from "./words.mjs";

const WIDTH = 460;
const HEIGHT = 340;
const ROOM = { left: 60, right: 22, top: 44, bottom: 50 };
const LETTERS = 14;
/** The least room between two heights, in units. */
const APART = 34;

/** @param {import("./study.mjs").Explainer} explainer */
export default function profile(explainer) {
  const names = terms(explainer);
  const box = el("div", { class: "np-x-profile" });
  explainer.watch(() => {
    const held = explainer.index.profiles[explainer.state().id];
    if (held === undefined) {
      const presets = Object.keys(explainer.index.presets).join(" and ");
      box.replaceChildren(
        el("p", { class: "np-x-note" }, `The currents along the pore are available for ${presets} alone.`),
      );
      return;
    }
    const every = Object.values(held.terms_A).flatMap((each) => Object.values(each).flat());
    const reach = Math.max(...every.map(Math.abs), Number.MIN_VALUE);
    const [low, high] = [held.z_nm[0], held.z_nm[held.z_nm.length - 1]];
    const x = (/** @type {number} */ value) => ROOM.left + ((value / reach + 1) / 2) * (WIDTH - ROOM.left - ROOM.right);
    const y = (/** @type {number} */ value) =>
      ROOM.top + ((high - value) / (high - low || 1)) * (HEIGHT - ROOM.top - ROOM.bottom);
    const signed = (/** @type {number} */ value) => String(value).replace("-", "\u2212");
    const heights = regular(low, high, (values) => y(values[0]) - y(values[1]) >= APART);
    const amps = regular(-reach * 1e12, reach * 1e12, (values) =>
      clear(
        values.map((each) => ({ at: x(each * 1e-12), text: signed(each) })),
        LETTERS,
      ),
    );
    const [floor, side] = [HEIGHT - ROOM.bottom + 6, ROOM.left - 8];
    box.replaceChildren(
      ...Object.entries(held.terms_A).map(([species, parts]) => {
        /** @param {number[]} values */
        const line = (values) => values.map((value, at) => `${x(value)},${y(held.z_nm[at])}`).join(" ");
        const drawn = names.filter((name) => parts[name] !== undefined);
        return el(
          "figure",
          {},
          svg(
            "svg",
            {
              viewBox: `0 0 ${WIDTH} ${HEIGHT}`,
              role: "img",
              "aria-label": `Each term's current of ${ion(species)} over the height of the pore`,
            },
            svg("path", { class: "np-x-zero", d: `M${x(0)} ${y(low)}V${y(high)}` }),
            svg("path", {
              class: "np-x-spine",
              d: `M${side} ${y(low)}V${y(high)}M${x(-reach)} ${floor}H${x(reach)}`,
            }),
            ...heights.flatMap((each) => [
              svg("path", { class: "np-x-tick", "data-y": each, d: `M${side} ${y(each)}h-7` }),
              svg("text", { x: side - 10, y: y(each) + 5, "text-anchor": "end" }, signed(each)),
            ]),
            ...amps.flatMap((each) => [
              svg("path", { class: "np-x-tick", "data-x": each, d: `M${x(each * 1e-12)} ${floor}v7` }),
              svg("text", { x: x(each * 1e-12), y: floor + 21, "text-anchor": "middle" }, signed(each)),
            ]),
            svg("text", { x: 0, y: ROOM.top - 18 }, svg("tspan", { class: "np-x-letter" }, "z"), ", nm"),
            svg("text", { x: x(0), y: HEIGHT - 4, "text-anchor": "middle" }, "Current, pA"),
            ...drawn.map((name) => {
              const at = names.indexOf(name);
              return svg("polyline", {
                class: patterned(at) ? "np-x-line np-x-dashed" : "np-x-line",
                style: `stroke: ${hue(at)}`,
                points: line(parts[name]),
              });
            }),
            svg("polyline", { class: "np-x-line np-x-chosen", points: line(held.currents_A[species]) }),
            svg(
              "text",
              { x: x(0), y: 16, "text-anchor": "middle", class: "np-x-chosen" },
              `${ion(species)}, ${pA(held.currents_A[species][0])}`,
            ),
          ),
          el(
            "figcaption",
            {},
            ...drawn.map((name) =>
              el("span", { class: "np-x-term-name", style: `--np-x-hue: ${hue(names.indexOf(name))}` }, name),
            ),
            el("span", {}, "sum"),
          ),
        );
      }),
      el(
        "p",
        { class: "np-x-note" },
        `Each value is an average over ${number(Math.min(...held.half_nm) * 2, 2)} to ${number(Math.max(...held.half_nm) * 2, 2)} nm along the axis. Because the mesh is finite, the sum varies by up to ${pA(held.departure_A)} along the pore.`,
      ),
    );
  });
  return box;
}
