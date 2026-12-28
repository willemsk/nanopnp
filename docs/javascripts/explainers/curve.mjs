// The current over the longest axis, one line for each point of the axis before it, with the present state marked. It is
// drawn at the width it has, so that its lettering keeps one size on every page.
import { capital, el, number, pA, svg, valued } from "./words.mjs";

const WIDEST = 720;
const NARROWEST = 280;
/** How near a press must be to a point, and how near two points' marks lie that a press cannot tell apart, in pixels. */
const REACH = 12;
const SAME = 3;

/** @param {import("./study.mjs").Explainer} explainer */
export default function curve(explainer) {
  const { index } = explainer;
  const along = index.axes.reduce((best, axis, at) => (axis.length > index.axes[best].length ? at : best), 0);
  const across = index.axes.findIndex((_, at) => at !== along);
  const axis = explainer.axis(along);
  const xs = axis.values.map(Number);
  const drawing = svg("svg", { role: "group", "aria-label": `Current over the ${axis.title}` });
  const box = el(
    "div",
    { class: "np-x-curve" },
    drawing,
    el("p", { class: "np-x-note" }, "Press a point to go to it."),
  );
  let width = 640;
  /** Every point of the drawing. @type {{x: number, y: number, at: number[], own: boolean, mark: SVGGElement}[]} */
  let spots = [];

  /** The point that a press goes to: the nearest, or the present line's where two lie together. @param {MouseEvent} event */
  const nearest = (event) => {
    const from = drawing.getBoundingClientRect();
    const away = (/** @type {{x: number, y: number}} */ each) =>
      Math.hypot(event.clientX - from.left - each.x, event.clientY - from.top - each.y);
    const [best] = spots.toSorted((a, b) => away(a) - away(b));
    if (best === undefined || away(best) > REACH) return undefined;
    return spots.find((each) => each.own && Math.hypot(each.x - best.x, each.y - best.y) <= SAME) ?? best;
  };
  drawing.addEventListener("click", (event) => {
    const found = nearest(event);
    if (found) explainer.go(found.at);
  });
  // The rings of near points overlap, so the one that a press would take is laid on top with its words.
  drawing.addEventListener("pointermove", (event) => {
    const mark = nearest(event)?.mark;
    if (mark?.nextSibling) drawing.append(mark);
  });

  const draw = () => {
    const height = Math.round(Math.min(Math.max(width * 0.58, 250), 370));
    const room = { left: 78, right: 60, top: 36, bottom: 46 };
    for (const [name, size] of Object.entries({ width, height })) drawing.setAttribute(name, String(size));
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
      room.left + ((value - left) / (right - left || 1)) * (width - room.left - room.right);
    const y = (/** @type {number} */ value) =>
      room.top + ((high - value) / (high - low || 1)) * (height - room.top - room.bottom);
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
    spots = [];
    const ends = [...new Set([left, ...(left < 0 && right > 0 ? [0] : []), right])];
    /** The unit stands on an axis' last tick alone. @param {number} value */
    const tick = (value) => {
      const text = valued(axis, value);
      return svg(
        "text",
        { x: x(value), y: height - room.bottom + 24, "text-anchor": "middle" },
        value === right ? text : text.replace(/ .*$/, ""),
      );
    };
    drawing.replaceChildren(
      svg("path", {
        class: "np-x-spine",
        d: `M${x(left)} ${height - room.bottom + 6}H${x(right)}M${room.left - 8} ${y(low)}V${y(high)}`,
      }),
      svg("path", { class: "np-x-zero", d: `M${x(left)} ${y(0)}H${x(right)}` }),
      ...ends.map(tick),
      svg("text", { x: 0, y: 14, class: "np-x-quiet" }, "Current, pA"),
      ...[...new Set([low, 0, high])].map((value) =>
        svg("text", { x: room.left - 14, y: y(value) + 5, "text-anchor": "end" }, number(value * 1e12, 0)),
      ),
      // The present line last, so that it lies on top.
      ...lines
        .toSorted((a, b) => Number(a.line === chosen) - Number(b.line === chosen))
        .flatMap(({ line, points }) => {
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
              const ring = svg("circle", {
                cx: x(xs[place]),
                cy: y(state.current_A ?? 0),
                r: REACH,
                class: "np-x-ring",
              });
              ring.append(
                svg(
                  "title",
                  {},
                  `${valued(axis, xs[place])}${name ? `, ${name}` : ""}: ${state.current_A === null ? "no result" : pA(state.driven ? state.current_A : 0)}`,
                ),
              );
              const mark = svg("g", {}, spot, ring);
              spots.push({ x: x(xs[place]), y: y(state.current_A ?? 0), at, own: line === chosen, mark });
              return mark;
            }),
          ].filter((each) => each !== null);
        }),
      svg(
        "text",
        { x: (x(left) + x(right)) / 2, y: height - 4, "text-anchor": "middle", class: "np-x-quiet" },
        capital(axis.title),
      ),
      now.current_A === null
        ? ""
        : svg("path", {
            class: "np-x-drop",
            d: `M${x(xs[places[along]])} ${y(now.current_A) + 8}V${height - room.bottom + 6}`,
          }),
    );
  };
  explainer.watch(draw);
  new ResizeObserver(() => {
    const found = Math.round(Math.min(Math.max(box.clientWidth, NARROWEST), WIDEST));
    if (box.clientWidth === 0 || found === width) return;
    width = found;
    draw();
  }).observe(box);
  return box;
}

/** The last current of a line. @param {{state: import("./study.mjs").State}[]} points */
const end = (points) => points.findLast(({ state }) => state.current_A !== null)?.state.current_A ?? 0;
