// The current over the longest axis, one line for each point of the axis before it, with the present state marked. It is
// drawn at the width it has, so that its lettering keeps one size on every page.
import { above, abreast, clear, ended, opened, regular, spacing } from "./axes.mjs";
import { capital, el, measured, number, pA, svg, valued } from "./words.mjs";

const WIDEST = 720;
const NARROWEST = 280;
/** How near a press must be to a point, and how near two points' marks lie that a press cannot tell apart, in pixels. */
const REACH = 12;
const SAME = 3;
/** The least room between two values of the current's axis, and the width of page under which the lettering is smaller, in pixels. */
const APART = 28;
const SMALL = 480;
/** How far from the end of a line its name stands, and an axis with its ticks from the ends of its labels, in pixels. */
const NAME = 12;
const TICKED = 18;

/** @param {import("./study.mjs").Explainer} explainer */
export default function curve(explainer) {
  const { index } = explainer;
  const along = index.axes.reduce((best, axis, at) => (axis.length > index.axes[best].length ? at : best), 0);
  const across = index.axes.findIndex((_, at) => at !== along);
  const axis = explainer.axis(along);
  const xs = axis.values.map(Number);
  const shown = xs.map((each) => measured(axis, each).amount);
  const { unit } = measured(axis, xs[0]);
  const drawing = svg("svg", { role: "group", "aria-label": `Current over the ${axis.title}` });
  const box = el(
    "div",
    { class: "np-x-curve" },
    drawing,
    el("p", { class: "np-x-note" }, "Select a point on a curve to show the corresponding state."),
  );
  let width = 640;
  /** Every point of the drawing. @type {{x: number, y: number, at: number[], own: boolean, mark: SVGGElement}[]} */
  let spots = [];

  /** The width of the widest of some texts, in the font that the page has now. @param {string[]} texts @param {string | null} [kind] */
  const widest = (texts, kind = null) => {
    const probes = texts.map((each) => svg("text", { class: kind }, each));
    drawing.replaceChildren(...probes);
    return Math.max(0, ...probes.map((each) => each.getComputedTextLength()));
  };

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
    const size = width < SMALL ? 13 : 14;
    const room =
      width < SMALL ? { left: 61, right: 60, top: 36, bottom: 50 } : { left: 70, right: 60, top: 36, bottom: 50 };
    drawing.style.setProperty("--np-x-letters", `${size}px`);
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
    const known = lines.flatMap((each) => each.points.flatMap(({ state }) => net(state) ?? []));
    const [left, right] = [Math.min(...xs), Math.max(...xs)];
    // The current's axis, in pA: its range takes in no current and ends on a tick at both ends.
    const rise = height - room.top - room.bottom;
    const amps = opened(
      Math.min(0, ...known) * 1e12,
      Math.max(0, ...known) * 1e12,
      rise,
      (values, per) => (values[1] - values[0]) * per >= APART,
    );
    const [low, high] = [amps.from * 1e-12, amps.to * 1e-12];
    const y = (/** @type {number} */ value) => room.top + ((high - value) / (high - low)) * rise;
    const signed = (/** @type {number} */ value) => String(value).replace("-", "\u2212");
    // Past a thousand the last digit would widen the margin of a phone's page for nothing to be read by.
    const written = (/** @type {number} */ value) => number(value * 1e12, Math.abs(value) >= 1e-9 ? 0 : 1);
    /** @param {number} line */
    const named = (line) => (across < 0 ? "" : valued(explainer.axis(across), explainer.axis(across).values[line]));
    // A font wider than the page's own takes more room at each side.
    room.left = Math.max(
      room.left,
      Math.ceil(TICKED + widest([amps.from, amps.to, ...amps.ticks].map(signed))),
      Math.ceil(TICKED + widest(known.map(written), "np-x-chosen")),
    );
    const names = lines.map(({ line }) => named(line));
    room.right = Math.max(room.right, Math.ceil(NAME + widest(names, "np-x-chosen")));
    if (document.fonts.status === "loading") document.fonts.ready.then(draw);
    const x = (/** @type {number} */ value) =>
      room.left + ((value - left) / (right - left || 1)) * (width - room.left - room.right);
    // The names of the lines stand at their ends, moved apart where two ends meet.
    /** @type {Map<number, number>} */
    const labels = new Map();
    let taken = Number.NEGATIVE_INFINITY;
    for (const { line, points } of lines.toSorted((a, b) => end(b.points) - end(a.points))) {
      taken = Math.max(y(end(points)) + 5, taken + 17);
      labels.set(line, taken);
    }
    const chosen = across < 0 ? 0 : places[across];
    const now = explainer.state();
    const present = now.current_A === null ? null : (net(now) ?? 0);
    spots = [];
    const [floor, side] = [height - room.bottom + 6, room.left - 8];
    /** The place of a value as the axis shows it. @param {number} value */
    const along_x = (value) =>
      room.left + ((value - shown[0]) / (shown[shown.length - 1] - shown[0] || 1)) * (width - room.left - room.right);
    const volts = regular(
      Math.min(...shown),
      Math.max(...shown),
      (values) =>
        clear(
          values.map((each) => ({ at: along_x(each), text: signed(each) })),
          size,
        ),
      spacing(shown),
    );
    // The ends of an axis have their values where the round ones leave room, and the present state's value on each
    // axis takes the place of any that it comes too near.
    const under = (/** @type {number} */ value) => ({ value, at: along_x(value), text: signed(value) });
    const beside = (/** @type {number} */ value) => ({ value, at: y(value * 1e-12), text: signed(value) });
    const rounds = [volts.map(under), amps.ticks.map(beside)];
    const extremes = [
      [shown[0], shown[shown.length - 1]].filter((each) => !volts.includes(each)),
      [amps.from, amps.to].filter((each) => !amps.ticks.includes(each)),
    ];
    const here = under(shown[places[along]]);
    const across_x = [
      ...rounds[0],
      ...ended(rounds[0], extremes[0].map(under), (one, other) => abreast(one, other, size)),
    ].filter((each) => abreast(each, here, size));
    const up = [
      ...rounds[1],
      ...ended(rounds[1], extremes[1].map(beside), (one, other) => above(one, other, size)),
    ].filter((each) => present === null || above(each, { at: y(present), text: "" }, size));
    drawing.replaceChildren(
      // No current and, where the axis passes through it, no voltage: what a curve is read against.
      svg("path", { class: "np-x-zero", d: `M${x(left)} ${y(0)}H${x(right)}` }),
      left < 0 && right > 0 ? svg("path", { class: "np-x-zero", d: `M${x(0)} ${y(low)}V${y(high)}` }) : "",
      svg("path", { class: "np-x-spine", d: `M${x(left)} ${floor}H${x(right)}M${side} ${y(low)}V${y(high)}` }),
      // Each value of the sweep and each division of the current, with a longer tick at each round one and at each end.
      ...shown.map((each) =>
        svg("path", { class: "np-x-tick", "data-solved": each, d: `M${along_x(each)} ${floor}v4` }),
      ),
      ...volts.map((each) => svg("path", { class: "np-x-tick", "data-x": each, d: `M${along_x(each)} ${floor}v7` })),
      ...extremes[0].map((each) =>
        svg("path", { class: "np-x-tick", "data-end": each, d: `M${along_x(each)} ${floor}v7` }),
      ),
      ...amps.minor.map((each) =>
        svg("path", { class: "np-x-tick", "data-part": each, d: `M${side} ${y(each * 1e-12)}h-4` }),
      ),
      ...amps.ticks.map((each) =>
        svg("path", { class: "np-x-tick", "data-y": each, d: `M${side} ${y(each * 1e-12)}h-7` }),
      ),
      ...extremes[1].map((each) =>
        svg("path", { class: "np-x-tick", "data-end": each, d: `M${side} ${y(each * 1e-12)}h-7` }),
      ),
      ...across_x.map(({ at, text }) => svg("text", { x: at, y: floor + 21, "text-anchor": "middle" }, text)),
      svg("text", { x: here.at, y: floor + 21, "text-anchor": "middle", class: "np-x-chosen" }, here.text),
      ...up.map(({ at, text }) => svg("text", { x: side - 10, y: at + 5, "text-anchor": "end" }, text)),
      present === null
        ? ""
        : svg(
            "text",
            { x: side - 10, y: y(present) + 5, "text-anchor": "end", class: "np-x-chosen" },
            written(present),
          ),
      svg("text", { x: 0, y: 14, class: "np-x-quiet" }, "Current, pA"),
      // The present line last, so that it lies on top.
      ...lines
        .toSorted((a, b) => Number(a.line === chosen) - Number(b.line === chosen))
        .flatMap(({ line, points }) => {
          const solved = points.filter(({ state }) => state.current_A !== null);
          const last = solved.at(-1);
          const name = named(line);
          return [
            svg("polyline", {
              class: line === chosen ? "np-x-line np-x-chosen" : "np-x-line",
              points: solved.map(({ place, state }) => `${x(xs[place])},${y(net(state) ?? 0)}`).join(" "),
            }),
            last === undefined
              ? null
              : svg(
                  "text",
                  {
                    x: x(xs[last.place]) + NAME,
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
                cy: y(net(state) ?? 0),
                r: present ? 6 : 3,
                class: `${present ? "np-x-present" : "np-x-spot"}${state.current_A === null ? " np-x-none" : ""}`,
              });
              // A wide ring takes the pointer; the axes' own controls take the keyboard.
              const ring = svg("circle", {
                cx: x(xs[place]),
                cy: y(net(state) ?? 0),
                r: REACH,
                class: "np-x-ring",
              });
              ring.append(
                svg(
                  "title",
                  {},
                  `${valued(axis, xs[place])}${name ? `, ${name}` : ""}: ${state.current_A === null ? "no result" : pA(net(state) ?? 0)}`,
                ),
              );
              const mark = svg("g", {}, spot, ring);
              spots.push({ x: x(xs[place]), y: y(net(state) ?? 0), at, own: line === chosen, mark });
              return mark;
            }),
          ].filter((each) => each !== null);
        }),
      svg(
        "text",
        { x: (x(left) + x(right)) / 2, y: height - 4, "text-anchor": "middle", class: "np-x-quiet" },
        `${capital(axis.title)}${unit ? `, ${unit}` : ""}`,
      ),
      // Dotted to each axis, where the present state's value stands.
      present === null
        ? ""
        : svg("path", {
            class: "np-x-drop",
            d: `M${x(xs[places[along]])} ${y(present) + 8}V${floor}M${x(xs[places[along]]) - 8} ${y(present)}H${side}`,
          }),
      present === null ? "" : svg("path", { class: "np-x-tick np-x-here", d: `M${side} ${y(present)}h-7` }),
      svg("path", { class: "np-x-tick np-x-here", d: `M${x(xs[places[along]])} ${floor}v7` }),
    );
  };
  explainer.watch(draw);
  new ResizeObserver(() => {
    const found = Math.round(Math.min(Math.max(box.clientWidth, NARROWEST), WIDEST));
    if (box.clientWidth === 0 || found === width) return;
    width = found;
    // Drawn in the next frame, since the drawing's own height changes what is observed.
    requestAnimationFrame(draw);
  }).observe(box);
  return box;
}

/** A state's current, which is round-off where nothing drives an ion. @param {import("./study.mjs").State} state */
const net = (state) => (state.current_A === null || state.driven ? state.current_A : 0);

/** The last current of a line. @param {{state: import("./study.mjs").State}[]} points */
const end = (points) => points.map(({ state }) => net(state)).findLast((each) => each !== null) ?? 0;
