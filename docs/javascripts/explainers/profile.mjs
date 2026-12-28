// Each term's current over the height of the pore, for the states whose profile the index holds. A term's own current
// changes from height to height; their sum, the ion's, does not.
import { hue, patterned, terms } from "./terms.mjs";
import { el, ion, number, pA, svg } from "./words.mjs";

const WIDTH = 460;
const HEIGHT = 340;
const ROOM = { left: 76, right: 12, top: 30, bottom: 34 };

/** @param {import("./study.mjs").Explainer} explainer */
export default function profile(explainer) {
  const names = terms(explainer);
  const box = el("div", { class: "np-x-profile" });
  explainer.watch(() => {
    const held = explainer.index.profiles[explainer.state().id];
    if (held === undefined) {
      const presets = Object.keys(explainer.index.presets).join(" and ");
      box.replaceChildren(
        el("p", { class: "np-x-note" }, `The currents over the pore\u2019s height are held for ${presets} alone.`),
      );
      return;
    }
    const every = Object.values(held.terms_A).flatMap((each) => Object.values(each).flat());
    const reach = Math.max(...every.map(Math.abs), Number.MIN_VALUE);
    const [low, high] = [held.z_nm[0], held.z_nm[held.z_nm.length - 1]];
    const x = (/** @type {number} */ value) => ROOM.left + ((value / reach + 1) / 2) * (WIDTH - ROOM.left - ROOM.right);
    const y = (/** @type {number} */ value) =>
      ROOM.top + ((high - value) / (high - low || 1)) * (HEIGHT - ROOM.top - ROOM.bottom);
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
              d: `M${ROOM.left - 8} ${y(low)}V${y(high)}M${x(-reach)} ${HEIGHT - ROOM.bottom + 6}H${x(reach)}`,
            }),
            ...[low, high].map((value) =>
              svg(
                "text",
                { x: ROOM.left - 14, y: y(value) + 5, "text-anchor": "end" },
                `${number(value, 1)}${value === high ? " nm" : ""}`,
              ),
            ),
            ...[-reach, 0, reach].map((value) =>
              svg(
                "text",
                { x: x(value), y: HEIGHT - 8, "text-anchor": value === 0 ? "middle" : value < 0 ? "start" : "end" },
                value === 0 ? "0" : pA(value),
              ),
            ),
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
            el("span", {}, "their sum"),
          ),
        );
      }),
      el(
        "p",
        { class: "np-x-note" },
        `Each value is a mean over ${number(Math.min(...held.half_nm) * 2, 2)} to ${number(Math.max(...held.half_nm) * 2, 2)} nm of height. The mesh moves the sum by up to ${pA(held.departure_A)}.`,
      ),
    );
  });
  return box;
}
