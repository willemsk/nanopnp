// The current over the longest axis, one line for each point of the axis before it, with the present state marked.
import { capital, el, pA, svg, valued } from "./words.mjs";

const WIDTH = 640;
const HEIGHT = 360;
const ROOM = { left: 100, right: 86, top: 18, bottom: 46 };

/** @param {import("./study.mjs").Explainer} explainer */
export default function curve(explainer) {
  const { index } = explainer;
  const along = index.axes.reduce((best, axis, at) => (axis.length > index.axes[best].length ? at : best), 0);
  const across = index.axes.findIndex((_, at) => at !== along);
  const axis = explainer.axis(along);
  const xs = axis.values.map(Number);
  const drawing = svg("svg", {
    viewBox: `0 0 ${WIDTH} ${HEIGHT}`,
    role: "group",
    "aria-label": `Current over the ${axis.title}`,
  });
  explainer.watch(() => {
    const places = explainer.places();
    const lines = (across < 0 ? [0] : index.axes[across].map((_, at) => at)).map((line) => {
      const points = xs.map((_, place) => {
        const at = places.slice();
        at[along] = place;
        if (across >= 0) at[across] = line;
        const point = explainer.pointAt(at);
        return { place, state: explainer.state(explainer.combination, point) };
      });
      return { line, points };
    });
    const known = lines.flatMap((each) => each.points.flatMap(({ state }) => state.current_A ?? []));
    const [left, right] = [Math.min(...xs), Math.max(...xs)];
    const [low, high] = [Math.min(0, ...known), Math.max(0, ...known)];
    const x = (/** @type {number} */ value) =>
      ROOM.left + ((value - left) / (right - left || 1)) * (WIDTH - ROOM.left - ROOM.right);
    const y = (/** @type {number} */ value) =>
      ROOM.top + ((high - value) / (high - low || 1)) * (HEIGHT - ROOM.top - ROOM.bottom);
    // The names of the lines stand at their ends, moved apart where two ends meet.
    /** @type {Map<number, number>} */
    const labels = new Map();
    let above = Number.NEGATIVE_INFINITY;
    for (const { line, points } of lines.toSorted((a, b) => end(b.points) - end(a.points))) {
      above = Math.max(y(end(points)) + 5, above + 17);
      labels.set(line, above);
    }
    const chosen = across < 0 ? 0 : places[across];
    const now = explainer.state();
    /** @param {number} value */
    const tick = (value) =>
      svg("text", { x: x(value), y: HEIGHT - ROOM.bottom + 24, "text-anchor": "middle" }, valued(axis, value));
    const ends = [...new Set([left, ...(left < 0 && right > 0 ? [0] : []), right])];
    drawing.replaceChildren(
      svg("path", {
        class: "np-x-spine",
        d: `M${x(left)} ${HEIGHT - ROOM.bottom + 6}H${x(right)}M${ROOM.left - 8} ${y(low)}V${y(high)}`,
      }),
      svg("path", { class: "np-x-zero", d: `M${x(left)} ${y(0)}H${x(right)}` }),
      ...ends.map(tick),
      ...[...new Set([low, 0, high])].map((value) =>
        svg("text", { x: ROOM.left - 14, y: y(value) + 5, "text-anchor": "end" }, value === 0 ? "0" : pA(value)),
      ),
      ...lines.flatMap(({ line, points }) => {
        const solved = points.filter(({ state }) => state.current_A !== null);
        const last = solved.at(-1);
        const name = across < 0 ? "" : valued(explainer.axis(across), explainer.axis(across).values[line]);
        return [
          svg("polyline", {
            class: line === chosen ? "np-x-line np-x-chosen" : "np-x-line",
            points: solved.map(({ place, state }) => `${x(xs[place])},${y(state.current_A ?? 0)}`).join(" "),
          }),
          last === undefined
            ? null
            : svg(
                "text",
                {
                  x: x(xs[last.place]) + 12,
                  y: labels.get(line),
                  class: line === chosen ? "np-x-chosen" : null,
                },
                name,
              ),
          ...points.map(({ place, state }) => {
            const at = places.slice();
            at[along] = place;
            if (across >= 0) at[across] = line;
            const present = explainer.pointAt(at) === explainer.point;
            const spot = svg("circle", {
              cx: x(xs[place]),
              cy: y(state.current_A ?? 0),
              r: present ? 6 : 3,
              class: `${present ? "np-x-present" : "np-x-spot"}${state.current_A === null ? " np-x-none" : ""}`,
            });
            // A wide ring takes the pointer; the axes' own controls take the keyboard.
            const ring = svg("circle", { cx: x(xs[place]), cy: y(state.current_A ?? 0), r: 12, class: "np-x-ring" });
            ring.append(
              svg(
                "title",
                {},
                `${valued(axis, xs[place])}${name ? `, ${name}` : ""}: ${state.current_A === null ? "no result" : pA(state.current_A)}`,
              ),
            );
            ring.addEventListener("click", () => explainer.go(at));
            return svg("g", {}, spot, ring);
          }),
        ].filter((each) => each !== null);
      }),
      svg(
        "text",
        { x: (x(left) + x(right)) / 2, y: HEIGHT - 4, "text-anchor": "middle", class: "np-x-quiet" },
        capital(axis.title),
      ),
      now.current_A === null
        ? ""
        : svg("path", {
            class: "np-x-drop",
            d: `M${x(xs[places[along]])} ${y(now.current_A) + 8}V${HEIGHT - ROOM.bottom + 6}`,
          }),
    );
  });
  return el("div", { class: "np-x-curve" }, drawing);
}

/** The last current of a line. @param {{state: import("./study.mjs").State}[]} points */
const end = (points) => points.findLast(({ state }) => state.current_A !== null)?.state.current_A ?? 0;
