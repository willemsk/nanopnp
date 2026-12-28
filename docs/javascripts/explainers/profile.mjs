// Each term's current over the height of the pore, for the states whose profile the index holds. A term's own current
// changes from height to height; their sum, the ion's, does not.

import { above, abreast, clear, ended, opened } from "./axes.mjs";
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
    // Where no term has a current, the axis still has a scale.
    const largest = (Math.max(...every.map(Math.abs)) || 1e-12) * 1e12;
    const [wide, tall] = [WIDTH - ROOM.left - ROOM.right, HEIGHT - ROOM.top - ROOM.bottom];
    const signed = (/** @type {number} */ value) => String(value).replace("-", "\u2212");
    // Each axis ends on a tick at both ends; the currents' is as long on either side of no current.
    const amps = opened(-largest, largest, wide, (values, per) =>
      clear(
        values.map((each) => ({ at: each * per, text: signed(each) })),
        LETTERS,
      ),
    );
    const heights = opened(
      held.z_nm[0],
      held.z_nm[held.z_nm.length - 1],
      tall,
      (values, per) => (values[1] - values[0]) * per >= APART,
    );
    const [low, high] = [heights.from, heights.to];
    const x = (/** @type {number} */ value) => ROOM.left + ((value * 1e12 - amps.from) / (amps.to - amps.from)) * wide;
    const y = (/** @type {number} */ value) => ROOM.top + ((high - value) / (high - low)) * tall;
    const [floor, side] = [HEIGHT - ROOM.bottom + 6, ROOM.left - 8];
    const under = (/** @type {number} */ value) => ({ at: x(value * 1e-12), text: signed(value) });
    const beside = (/** @type {number} */ value) => ({ at: y(value), text: signed(value) });
    const extremes = [
      [amps.from, amps.to].filter((each) => !amps.ticks.includes(each)),
      [low, high].filter((each) => !heights.ticks.includes(each)),
    ];
    const across = [
      ...amps.ticks.map(under),
      ...ended(amps.ticks.map(under), extremes[0].map(under), (one, other) => abreast(one, other, LETTERS)),
    ];
    const up = [
      ...heights.ticks.map(beside),
      ...ended(heights.ticks.map(beside), extremes[1].map(beside), (one, other) => above(one, other, LETTERS)),
    ];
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
              d: `M${side} ${y(low)}V${y(high)}M${x(amps.from * 1e-12)} ${floor}H${x(amps.to * 1e-12)}`,
            }),
            ...heights.minor.map((each) =>
              svg("path", { class: "np-x-tick", "data-part": each, d: `M${side} ${y(each)}h-4` }),
            ),
            ...[...heights.ticks, ...extremes[1]].map((each) =>
              svg("path", { class: "np-x-tick", "data-y": each, d: `M${side} ${y(each)}h-7` }),
            ),
            ...up.map(({ at, text }) => svg("text", { x: side - 10, y: at + 5, "text-anchor": "end" }, text)),
            ...amps.minor.map((each) =>
              svg("path", { class: "np-x-tick", "data-part": each, d: `M${x(each * 1e-12)} ${floor}v4` }),
            ),
            ...[...amps.ticks, ...extremes[0]].map((each) =>
              svg("path", { class: "np-x-tick", "data-x": each, d: `M${x(each * 1e-12)} ${floor}v7` }),
            ),
            ...across.map(({ at, text }) => svg("text", { x: at, y: floor + 21, "text-anchor": "middle" }, text)),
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
