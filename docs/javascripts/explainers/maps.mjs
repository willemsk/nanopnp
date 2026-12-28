// The maps of a state in one row: each field in the plane of the pore's axis, the half to the right mirrored. The
// colours keep one range for every state of the page, one height scale serves all, and one probe reads them all.
import { above, abreast, clear, ended, ROUND, regular, width } from "./axes.mjs";
import { contour, round } from "./contours.mjs";
import { fields, margin, value } from "./fields.mjs";
import { capital, held as digits, el, ion, listed, number, svg } from "./words.mjs";

/**
 * @typedef {import("./study.mjs").Explainer} Explainer
 * @typedef {import("./study.mjs").Quantity} Quantity
 * @typedef {Map<string, import("./fields.mjs").Held>} Fields
 * @typedef {{title: string, kind: "scalar" | "vector", halves: Quantity[]}} Panel
 * @typedef {[number, number]} Span The least and the greatest share of its colour bar that a map reaches.
 */

/** Pixels of a picture for each step of the grid, and units of a drawing for each nm. */
const FINE = 6;
const UNIT = 30;
/** The room of the scale of heights, in units. */
const MARGIN = 60;
/** The least room between two heights on it, or two distances from the axis under a map, in units. */
const HEIGHTS = 44;
/** The room under a map for its axis of distances, and the lettering of both axes, in units. */
const RADII = 34;
const FIGURES = 15;
/** The size of a colour bar's lettering, in pixels. */
const LETTERS = 12;
/** How far a label may stand out past the end of its bar, in pixels: half of the gap between two bars. */
const HALF_GAP = 8;
/** Below this width of each map, in CSS pixels, one is shown at a time. */
const NARROW = 220;
/** The distance between two arrows, in nm. */
const ARROWS = 0.9;
/**
 * The share of the page's fastest flow below which no arrow is drawn. It is taken from the pages' data: with no voltage
 * applied, the fastest water at an arrow's place moves at 0.40 mm/s, 0.0035 of the 117 mm/s that the colours reach, so an
 * arrow marks a flow that a voltage drives.
 */
const SLOW = 0.0035;
/** One of the colours of a bar, as a share of it. */
const STEP = 1 / 255;

/**
 * The maps that the study's quantities make: a vector from two components, two ions beside each other, or one field.
 * @param {Explainer} explainer @returns {Panel[]}
 */
function panels({ index }) {
  const named = [...new Set(index.quantities.map((each) => each.field))];
  return named.flatMap((field) => {
    const held = index.quantities.filter((each) => each.field === field);
    const title = capital(field.replaceAll("_", " "));
    const [radial, axial] = [/_r$/, /_z$/].map((end) => held.find((each) => end.test(each.name)));
    if (radial && axial) return [/** @type {Panel} */ ({ title, kind: "vector", halves: [radial, axial] })];
    const by = held[0].over_bulk ? 2 : 1;
    return held.flatMap((_, at) =>
      at % by === 0 ? [/** @type {Panel} */ ({ title, kind: "scalar", halves: held.slice(at, at + by) })] : [],
    );
  });
}

/** The species of a concentration's name, `c_Na+_mol_m3`. @param {Quantity} quantity */
const species = ({ name }) => ion(name.replace(/^c_/, "").replace(/_mol_m3$/, ""));

/** The colours of a quantity from the low end of its range to the high one. @param {Quantity} quantity */
function ramp(quantity) {
  if (quantity.over_bulk) {
    const own = quantity.name.includes("-") ? "anion" : "cation";
    return ["less-deep", "less", "paper", own, `${own}-deep`];
  }
  if (quantity.limits[0] < 0) return ["anion-deep", "anion", "paper", "cation", "cation-deep"];
  return ["paper", "water", "water-deep"];
}
const SPEED = ["paper", "water", "water-deep"];

/** @param {string[]} stops */
const gradient = (stops) => stops.map((each) => `var(--np-x-${each})`).join(", ");

/** @param {Explainer} explainer */
export default function maps(explainer) {
  const { index } = explainer;
  const { step_nm: grid, r_nm: along, z_nm: up } = index.grid;
  const columns = along[1];
  const rows = up[1];
  // Without the round-off of the products, which would put a tick of its own beside one at an end.
  const tidy = (/** @type {number} */ value) => Number(value.toPrecision(12));
  const reach = tidy(along[0] + grid * (columns - 1));
  const [low, high] = [up[0], tidy(up[0] + grid * (rows - 1))];
  const every = panels(explainer);
  const levels = new Map(
    every
      .filter((each) => each.kind === "scalar" && !each.halves[0].over_bulk)
      .map(({ halves: [quantity] }) => {
        const [from, to] = quantity.limits;
        return [quantity.name, round((to - from) / 30)];
      }),
  );
  /** The nearest place that the bytes hold, to which the probe goes: a signed distance from the axis and a height, in nm. */
  const nearby = (/** @type {number} */ r, /** @type {number} */ z) => ({
    r: Math.sign(r) * Math.min(Math.round(Math.abs(r) / grid) * grid, reach),
    z: Math.min(Math.max(low + Math.round((z - low) / grid) * grid, low), high),
  });
  const probe = nearby(0, 0);
  /** @type {Fields} */
  let held = new Map();
  /** The full model's at the same point, to read the present state against. @type {Fields | null} */
  let whole = null;
  /** The water's place, which every state shares: the mesh is one. @type {Float64Array | null} */
  let water = null;
  let outline = "";
  let shown = 0;
  let asked = 0;

  const x = (/** @type {number} */ r) => (r + reach) * UNIT;
  const y = (/** @type {number} */ z) => (high - z) * UNIT;
  const size = { width: 2 * reach * UNIT, height: (high - low) * UNIT };

  /** Under each map, the distances from the pore's axis, to both sides. */
  const radial = () => {
    const rounds = regular(-reach, reach, (values) => x(values[1]) - x(values[0]) >= HEIGHTS);
    const distance = (/** @type {number} */ value) => ({ value, at: x(value), text: String(Math.abs(value)) });
    const labels = rounds.map(distance);
    const extremes = [-reach, reach].filter((each) => !rounds.includes(each));
    const named = [...labels, ...ended(labels, extremes.map(distance), (one, other) => abreast(one, other, FIGURES))];
    return svg(
      "svg",
      { class: "np-x-radius", viewBox: `0 0 ${size.width} ${RADII}`, "aria-hidden": "true" },
      svg("path", { class: "np-x-spine", d: `M0 6H${size.width}` }),
      ...[...rounds, ...extremes].map((value) =>
        svg("path", { class: "np-x-tick", "data-r": value, d: `M${x(value)} 6v8` }),
      ),
      ...named.map(({ at, text }) => svg("text", { x: at, y: 30, "text-anchor": "middle" }, text)),
    );
  };

  const drawn = every.map((panel, at) => {
    const canvas = el("canvas", { width: 2 * (columns - 1) * FINE, height: (rows - 1) * FINE, "aria-hidden": "true" });
    const over = svg("svg", { viewBox: `0 0 ${size.width} ${size.height}`, "aria-hidden": "true" });
    const reading = el("div", { class: "np-x-reading" });
    const bar = key(panel, explainer);
    const tab = el(
      "button",
      { type: "button", "aria-pressed": "false" },
      panel.halves[0].over_bulk ? panel.halves.map(species).join(" and ") : panel.title,
    );
    tab.onclick = () => {
      shown = at;
      choose();
    };
    const picture = el(
      "div",
      { class: "np-x-picture", style: `aspect-ratio: ${size.width} / ${size.height}` },
      canvas,
      over,
    );
    const element = el(
      "section",
      { class: "np-x-map", "aria-label": panel.title, style: `flex: ${size.width} ${size.width} 0` },
      heading(panel),
      picture,
      radial(),
      bar.element,
      reading,
    );
    return { panel, canvas, over, reading, tab, picture, element, scaled: bar.draw, past: bar.past };
  });

  const ticks = regular(low, high, (values) => y(values[0]) - y(values[1]) >= HEIGHTS);
  const height = (/** @type {number} */ value) => ({ value, at: y(value), text: String(value).replace("-", "\u2212") });
  const extremes = [low, high].filter((each) => !ticks.includes(each));
  const heights = [
    ...ticks.map(height),
    ...ended(ticks.map(height), extremes.map(height), (one, other) => above(one, other, FIGURES)),
  ];
  /** What stands beside the scale does so between two of its ticks. @param {number} from @param {number} to */
  const between = (from, to) => y((from + to) / 2) + 5;
  const scale = svg(
    "svg",
    {
      class: "np-x-height",
      viewBox: `0 0 ${MARGIN} ${size.height}`,
      // The same units as the maps beside it, so that one height is one height in all.
      style: `flex: ${MARGIN} ${MARGIN} 0`,
      "aria-hidden": "true",
    },
    svg("path", { class: "np-x-spine", d: `M54 ${y(low)}V${y(high)}` }),
    ...[...ticks, ...extremes].map((z) => svg("path", { class: "np-x-tick", "data-z": z, d: `M46 ${y(z)}H54` })),
    ...heights.map(({ at, text }) => svg("text", { x: 42, y: at + 5, "text-anchor": "end" }, text)),
    svg("text", { x: 54, y: -18, "text-anchor": "end" }, svg("tspan", { class: "np-x-letter" }, "z"), ", nm"),
    svg("text", { x: 42, y: between(ticks[ticks.length - 2], ticks[ticks.length - 1]), "text-anchor": "end" }, "cis"),
    svg("text", { x: 42, y: between(ticks[0], ticks[1]), "text-anchor": "end" }, "trans"),
    // The title of the maps' axes of distances stands on their line of labels, as that of the heights over its axis.
    svg(
      "text",
      { x: 54, y: size.height + 30, "text-anchor": "end" },
      svg("tspan", { class: "np-x-letter" }, "r"),
      ", nm",
    ),
  );
  const tabs = el(
    "div",
    { class: "np-x-choice np-x-tabs", role: "group", "aria-label": "Map" },
    ...drawn.map((each) => each.tab),
  );
  const row = el("div", { class: "np-x-row-of-maps" }, scale, ...drawn.map((each) => each.element));
  const status = el("p", { class: "np-x-status" });
  const [r, z] = [
    { name: "r", value: 0, min: 0, max: reach },
    { name: "z", value: probe.z, min: low, max: high },
  ].map(({ name, ...rest }) => {
    const input = el("input", {
      type: "number",
      step: grid,
      ...rest,
      "aria-label": name === "r" ? "Distance from the axis in nm" : "Height in nm",
    });
    input.value = number(rest.value, 2).replace("\u2212", "-");
    return input;
  });
  const reads = el(
    "p",
    { class: "np-x-probe" },
    el("span", {}, "Select a position on a map to read every map there, or enter the position:"),
    el("label", {}, "distance from the axis, ", el("var", {}, "r"), " ", r, " nm"),
    el("label", {}, "height, ", el("var", {}, "z"), " ", z, " nm"),
  );
  const note = el("ul", { class: "np-x-note np-x-map-notes" });
  /** What the maps need said of them, once the first is here: which fields the body holds too shows in the bytes alone. */
  const explained = () => {
    const pair = every.find(({ halves }) => halves[0].over_bulk && halves.length === 2);
    const through = every.filter(({ halves: [first] }) => {
      const map = held.get(first.name);
      return map !== undefined && !map.codes.includes(0);
    });
    const vector = every.find(({ kind }) => kind === "vector")?.halves[1];
    const [slowest, unit] = vector ? [SLOW * vector.limits[1], vector.unit] : [0, ""];
    // The colours keep their factors of the bulk's concentration, which a study may vary.
    const moves = index.quantities.some(
      ({ name, over_bulk: over }) => over && new Set(index.points.map((each) => each.bulk_M[name])).size > 1,
    );
    const lines = [
      pair
        ? `The left half of the first map shows ${species(pair.halves[0])} and the right half ${species(pair.halves[1])}, because the pore is symmetric about its axis.`
        : "",
      `Grey marks the regions without electrolyte, which are the body of the pore and the membrane.${
        through.length > 0
          ? ` The ${listed(through.map(({ title }) => title.toLowerCase()))} extends through them.`
          : ""
      }`,
      pair
        ? "The map of an ion takes the colour of the page where the concentration equals the bulk value, as it does far from the pore. Its colour scale is logarithmic on either side of that value."
        : "",
      ...[...levels].map(([name, each]) => {
        const { unit, field } = /** @type {Quantity} */ (index.quantities.find((quantity) => quantity.name === name));
        return `The contour lines of the ${field.replaceAll("_", " ")} are ${each}\u00a0${unit} apart.`;
      }),
      every.some(({ kind }) => kind === "vector")
        ? `The arrows show the direction of the flow where it is faster than ${number(slowest, 1)}\u00a0${unit}, and the colour alone gives its speed, on a square-root scale.`
        : "",
      `${
        moves
          ? "The colours of an ion show its concentration relative to the bulk value, so the values on its colour bar change with the salt concentration. The other colour scales are the same for every state."
          : "The colour scales are the same for every state."
      } A colour bar ends in a point where the map holds values beyond its range.`,
      `A reading is uncertain by one in its last digit.${
        index.switches.length > 0
          ? " \u201cNo resolvable difference\u201d means that the stored maps cannot distinguish the value from that of the full model, even where the two readings differ in that digit."
          : ""
      }`,
    ];
    note.replaceChildren(...lines.filter(Boolean).map((each) => el("li", {}, each)));
  };
  const box = el("div", { class: "np-x-maps" }, tabs, status, row, reads, note);

  function choose() {
    drawn.forEach((each, at) => {
      each.element.classList.toggle("np-x-shown", at === shown);
      each.tab.setAttribute("aria-pressed", String(at === shown));
    });
  }

  /** The probe's place in the grid's bytes. */
  const placed = () =>
    Math.round((probe.z - low) / grid) * columns + Math.max(Math.round((Math.abs(probe.r) - along[0]) / grid), 0);

  function read() {
    const at = placed();
    for (const { panel, reading, over } of drawn) {
      reading.replaceChildren(...said(panel, held, whole, at, explainer.state()));
      for (const cross of over.querySelectorAll(".np-x-cross"))
        cross.setAttribute("d", `M${x(probe.r) - 9} ${y(probe.z)}h18M${x(probe.r)} ${y(probe.z) - 9}v18`);
    }
  }

  /** Write the probe's place into its boxes; the one being typed in is the reader's until they leave it. @param {boolean} all */
  function boxes(all) {
    if (all || document.activeElement !== r) r.value = String(Number(Math.abs(probe.r).toFixed(2)));
    if (all || document.activeElement !== z) z.value = String(Number(probe.z.toFixed(2)));
  }

  /** @param {number} at The distance from the axis, below zero on the left half. @param {number} height */
  function point(at, height) {
    Object.assign(probe, nearby(at, height));
    boxes(false);
    read();
  }
  for (const input of [r, z])
    input.oninput = () => {
      if (input.value === "" || !Number.isFinite(input.valueAsNumber)) return;
      // The box holds the distance alone, so the cross stays on its half, also through a 0 typed on the way.
      const side = probe.r < 0 || Object.is(probe.r, -0) ? -1 : 1;
      point(side * Math.abs(r.valueAsNumber || 0), z.valueAsNumber || 0);
    };
  for (const input of [r, z]) input.onchange = () => boxes(true);
  for (const { picture } of drawn) {
    const follow = (/** @type {PointerEvent} */ event) => {
      const from = picture.getBoundingClientRect();
      point(
        ((event.clientX - from.left) / from.width) * 2 * reach - reach,
        high - ((event.clientY - from.top) / from.height) * (high - low),
      );
    };
    picture.addEventListener("pointermove", follow);
    picture.addEventListener("pointerdown", follow);
  }

  function paint() {
    const { refusal } = explainer.state();
    for (const { panel, canvas, over, scaled, past } of drawn) {
      scaled();
      const context = /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d"));
      context.clearRect(0, 0, canvas.width, canvas.height);
      past(held.size > 0 ? picture(panel, context, held, water, explainer) : []);
      const [quantity] = panel.halves;
      const lines = levels.get(quantity.name);
      const map = held.get(quantity.name);
      const inner = `translate(${x(0)} ${y(low)}) scale(${grid * UNIT} ${-grid * UNIT})`;
      const both = (/** @type {string} */ path, /** @type {string} */ kind) =>
        [1, -1].map((side) =>
          svg("path", {
            class: kind,
            d: path,
            transform: `${inner} scale(${side} 1)`,
            "vector-effect": "non-scaling-stroke",
          }),
        );
      over.replaceChildren(
        ...(lines && map ? both(levelled(map, columns, lines), "np-x-level") : []),
        ...(outline ? both(outline, "np-x-outline") : []),
        ...(panel.kind === "vector"
          ? arrows(panel, held, explainer).map(({ from, by }) => arrow(x(from[0]), y(from[1]), by))
          : []),
        svg("path", { class: "np-x-axis", d: `M${x(0)} 0V${size.height}` }),
        ...(refusal && refusal.r_nm !== null && refusal.z_nm !== null ? failed(refusal.r_nm, refusal.z_nm) : []),
        ...(held.size > 0 ? ["np-x-cross np-x-halo", "np-x-cross"].map((each) => svg("path", { class: each })) : []),
      );
    }
    read();
  }

  /** The place where a check failed, on both halves. @param {number} at @param {number} height */
  function failed(at, height) {
    if (at > reach || height < low || height > high) return [];
    return [at, -at].map((side) => svg("circle", { class: "np-x-place", cx: x(side), cy: y(height), r: 9 }));
  }

  explainer.watch(async () => {
    asked += 1;
    const own = asked;
    const state = explainer.state();
    /** @param {string} text */
    const told = (text) => {
      status.textContent = text;
      status.hidden = text === "";
      box.classList.toggle("np-x-empty", text !== "");
    };
    // Whatever stood here is another state's, and goes before the new one is read.
    held = new Map();
    whole = null;
    const late = setTimeout(() => {
      if (own !== asked) return;
      paint();
      told("The maps are loading.");
    }, 120);
    try {
      const found = await fields(explainer, state);
      // Of water at rest and of a state without a result there is nothing to compare.
      const full = explainer.combination === 0 || found.size === 0 ? null : explainer.state(0);
      const base = full?.map ? await fields(explainer, full).catch(() => null) : null;
      if (own !== asked) return;
      held = found;
      whole = base;
      if (water === null) {
        water = wet(found.size > 0 ? found : await fields(explainer, explainer.state(0)), columns);
        outline = water === null ? "" : contour(water, columns, 0.5);
      }
      if (own !== asked) return;
      if (held.size > 0) explained();
      told(state.status === "solved" ? "" : "There are no maps of this state, because it has no accepted solution.");
    } catch (error) {
      if (own !== asked) return;
      held = new Map();
      told(
        `The maps could not be loaded, so only the numbers are shown. ${error instanceof Error ? error.message : error}`,
      );
    } finally {
      clearTimeout(late);
    }
    paint();
    ahead();
  });

  /** Ask for the maps that one press would need, once the page has nothing else to do. */
  function ahead() {
    const own = asked;
    setTimeout(() => {
      if (own !== asked) return;
      const next = index.switches.map((_, each) => explainer.state(explainer.pressed(each)));
      for (const state of next) if (state.map) fields(explainer, state).catch(() => {});
    }, 400);
  }

  new ResizeObserver(() => {
    const width = box.clientWidth;
    if (width > 0) box.classList.toggle("np-x-one", (width - 60) / drawn.length < NARROW + 16);
  }).observe(box);
  // The colours of a picture are the theme's, which the reader may change.
  new MutationObserver(paint).observe(document.body, { attributeFilter: ["data-md-color-scheme"] });
  choose();
  return box;
}

/** What a map shows, with the unit of its colour bar, whose numbers then stand alone. @param {Panel} panel */
function heading({ title, halves }) {
  const unit = (/** @type {Quantity} */ { unit }) => el("span", { class: "np-x-unit" }, `, ${unit}`);
  if (!halves[0].over_bulk) return el("h4", {}, title, unit(halves[0]));
  return el(
    "h4",
    { class: "np-x-two" },
    ...halves.map((each) =>
      el("span", { class: each.name.includes("-") ? "np-x-anion" : "np-x-cation" }, species(each), unit(each)),
    ),
  );
}

/**
 * The colours of a map with values where they stand along them. An ion's colours keep their factors of the bulk's
 * concentration, so its values move with the salt.
 * @param {Panel} panel @param {Explainer} explainer
 */
function key({ kind, halves }, explainer) {
  /**
   * A bar of colours over its ticks, which are placed again wherever its width changes. It has a tick at each end too,
   * with that end's value where it has room.
   * @param {string[]} stops @param {(room: number) => Tick[]} ticks @param {() => number[]} limits
   */
  const bar = (stops, ticks, limits) => {
    const marks = el("span", {});
    const ends = `--np-x-low: var(--np-x-${stops[0]}); --np-x-high: var(--np-x-${stops.at(-1)})`;
    const colours = el("i", { style: `background: linear-gradient(to right, ${gradient(stops)}); ${ends}` });
    /** Mark each end that the map's values go past. @param {Span | undefined} span */
    const past = (span) => {
      colours.classList.toggle("np-x-below", span !== undefined && span[0] < -STEP);
      colours.classList.toggle("np-x-beyond", span !== undefined && span[1] > 1 + STEP);
    };
    const draw = () => {
      // A map that is out of sight has no width, and its ticks come with it.
      if (marks.clientWidth === 0) return;
      const found = ticks(marks.clientWidth);
      marks.replaceChildren(
        ...[...found, ...capped(marks.clientWidth, found, limits())].map(
          ({ at, value, text, bulk, besides, end, inward }) =>
            el(
              "span",
              {
                class: bulk ? "np-x-bulk" : inward ? `np-x-${inward}` : null,
                [besides ? "data-besides" : end ? "data-end" : "data-value"]: value,
                style: `left: ${(at * 100).toFixed(2)}%`,
              },
              text,
            ),
        ),
      );
    };
    new ResizeObserver(draw).observe(marks);
    return { draw, past, element: el("div", { class: "np-x-key" }, colours, marks) };
  };
  /**
   * Round values along a bar.
   * @param {number} room @param {number} from @param {number} to @param {(value: number) => number} place
   */
  const even = (room, from, to, place) => {
    /** @param {number[]} values */
    const labelled = (values) =>
      values.map((value) => ({ value, at: place(value), text: String(value).replace("-", "\u2212") }));
    return labelled(
      regular(from, to, (values) =>
        fitting(
          labelled(values).map(({ at, text }) => ({ at: at * room, text })),
          room,
        ),
      ),
    );
  };
  if (kind === "vector") {
    const [, most] = halves[1].limits;
    // The colour grows as the root of the speed, so half of the bar lies below its first round value.
    const { draw, past, element } = bar(
      SPEED,
      (room) => {
        const place = (/** @type {number} */ value) => Math.sqrt(value / most);
        const ticks = even(room, 0, most, place);
        const value = within(ticks[1].value);
        const low = { value, at: place(value), text: String(value), besides: true };
        const labels = [...ticks, low].map(({ at, text }) => ({ at: at * room, text }));
        return [...ticks, fitting(labels, room) ? low : { ...low, text: "" }];
      },
      () => [0, most],
    );
    return { element, draw, past: (/** @type {Span[]} */ [span]) => past(span) };
  }
  const bars = halves.map((quantity) => {
    const [from, to] = range(quantity);
    const { unit, over_bulk: over, name } = quantity;
    const bulked = () => explainer.index.points[explainer.point].bulk_M[name] ?? 1;
    const limits = () => (over ? [from * bulked(), to * bulked()] : [from, to]);
    return bar(
      ramp(quantity),
      (room) => {
        if (!over) return even(room, from, to, (value) => (value - from) / (to - from));
        const bulk = bulked();
        const place = (/** @type {number} */ value) => turned(value / bulk, from, to);
        return [
          ...(decades(room, place) ?? even(room, from * bulk, to * bulk, place)),
          { value: bulk, at: place(bulk), text: `bulk ${bulk} ${unit}`, bulk: true },
        ];
      },
      limits,
    );
  });
  return {
    element: el("div", { class: "np-x-keys" }, ...bars.map(({ element }) => element)),
    draw: () => {
      for (const each of bars) each.draw();
    },
    past: (/** @type {Span[]} */ spans) => {
      for (const [at, each] of bars.entries()) each.past(spans[at]);
    },
  };
}

/**
 * @typedef {{at: number, value: number, text: string, bulk?: boolean, besides?: boolean, end?: boolean,
 *   inward?: "low" | "high" | null}} Tick Its share of the bar's length and its label, whether it stands besides the
 *   regular ones or at an end, and which way an end's label runs from it where it cannot stand about it.
 */

/** Whether a value is zero or, of either sign, one that a step is made of times a power of ten. @param {number} value */
function plain(value) {
  const size = Number(Math.abs(value).toPrecision(12));
  if (size === 0) return true;
  const mantissa = size / 10 ** Math.floor(Math.log10(size));
  return ROUND.some((each) => Math.abs(mantissa - each) < 1e-9 * each);
}

/**
 * The ticks at the ends of a bar that has none there. A round value stands about its tick or, failing that, beside it
 * towards the middle; any other, and one that has room in neither way, is left out.
 * @param {number} room @param {Tick[]} ticks @param {number[]} ends The values at the bar's two ends.
 * @returns {Tick[]}
 */
function capped(room, ticks, ends) {
  const labels = ticks
    .filter(({ bulk, text }) => !bulk && text !== "")
    .map(({ at, text }) => ({ at: at * room, text }));
  return ends.flatMap((value, place) => {
    if (ticks.some(({ at, bulk }) => !bulk && Math.abs(at - place) * room < 0.5)) return [];
    const text = String(Number(value.toPrecision(3))).replace("-", "\u2212");
    const half = width(text, LETTERS) / 2;
    const tick = { at: place, value, text: "", end: true, inward: /** @type {Tick["inward"]} */ (null) };
    const stands = /** @type {const} */ ([
      [place * room, null],
      [place === 0 ? half : room - half, place === 0 ? "low" : "high"],
    ]);
    for (const [middle, inward] of plain(value) ? stands : []) {
      if (!fitting([...labels, { at: middle, text }], room)) continue;
      labels.push({ at: middle, text });
      return [{ ...tick, text, inward }];
    }
    return [tick];
  });
}

/** The greatest round value up to a quarter of another, which a square-root scale has at half of its place or less. @param {number} value */
function within(value) {
  const power = 10 ** Math.floor(Math.log10(value / 4));
  return Number(((ROUND.findLast((each) => each * power <= value / 4) ?? 1) * power).toPrecision(12));
}

/** Whether labels leave each other room and stay by their bar. @param {{at: number, text: string}[]} labels @param {number} room */
function fitting(labels, room) {
  const inside = labels.every(({ at, text }) => {
    const half = width(text, LETTERS) / 2;
    return at - half > -HALF_GAP && at + half < room + HALF_GAP;
  });
  return inside && clear(labels, LETTERS);
}

/**
 * The ticks of a logarithmic bar: each power of ten, those named whose labels have room; null where the bar reaches
 * over fewer than two.
 * @param {number} room @param {(value: number) => number} place @returns {Tick[] | null}
 */
function decades(room, place) {
  const tens = Array.from({ length: 13 }, (_, each) => Number(`1e${each - 9}`)).filter(
    (each) => place(each) >= 0 && place(each) <= 1,
  );
  if (tens.length < 2) return null;
  /** @type {{at: number, text: string}[]} */
  const named = [];
  // From the top down, where an ion gathers.
  const ticks = tens.toReversed().map((value) => {
    const label = { at: place(value) * room, text: String(value) };
    const has = fitting([...named, label], room);
    if (has) named.push(label);
    return { value, at: place(value), text: has ? label.text : "" };
  });
  return ticks.toReversed();
}

/** Where a concentration over its bulk stands in the colours of a range, which turn at the bulk's. @param {number} found @param {number} from @param {number} to */
function turned(found, from, to) {
  const decades = Math.log(found);
  return 0.5 + (0.5 * decades) / ((decades < 0 ? -Math.log(from) : Math.log(to)) || 1);
}

/** The range of a quantity's colours: one with values of both signs is even about zero. @param {Quantity} quantity @returns {[number, number]} */
function range({ limits: [from, to] }) {
  if (from >= 0) return [from, to];
  const most = Math.max(-from, to);
  return [-most, most];
}

/** @param {Uint8Array} codes @param {(code: number) => number} read */
const mapped = (codes, read) => {
  const table = Float64Array.from({ length: 256 }, (_, code) => read(code));
  return Float64Array.from(codes, (code) => table[code]);
};

/** The bytes of the quantities that the water alone holds. @param {Fields} held */
const masked = (held) => [...held.values()].flatMap(({ codes }) => (codes.includes(0) ? [codes] : []));

/**
 * How much of the water stands about each point of the grid, 0 to 1, so that its edge at a half is a smooth line; null
 * where the maps tell no water from the rest. A point in the water may lack one ion's value.
 * @param {Fields} held @param {number} columns
 */
function wet(held, columns) {
  const some = masked(held);
  if (some.length === 0) return null;
  const rows = some[0].length / columns;
  return Float64Array.from(some[0], (_, at) => {
    const [row, column] = [Math.floor(at / columns), at % columns];
    let sum = 0;
    for (let dy = -1; dy <= 1; dy += 1) {
      for (let dx = -1; dx <= 1; dx += 1) {
        // The axis mirrors the grid, and its other edges go on as they are.
        const y = Math.min(Math.max(row + dy, 0), rows - 1);
        const x = Math.min(Math.abs(column + dx), columns - 1);
        if (some.some((codes) => codes[y * columns + x] !== 0)) sum += (dx === 0 ? 2 : 1) * (dy === 0 ? 2 : 1);
      }
    }
    return sum / 16;
  });
}

/** @param {import("./fields.mjs").Held} map @param {number} columns @param {number} apart */
function levelled({ codes, scale }, columns, apart) {
  const values = mapped(codes, (code) => value(code, scale));
  const known = values.filter((each) => !Number.isNaN(each));
  const [from, to] = known.reduce(
    ([a, b], each) => [Math.min(a, each), Math.max(b, each)],
    [Number.POSITIVE_INFINITY, Number.NEGATIVE_INFINITY],
  );
  let path = "";
  for (let level = Math.ceil(from / apart); level * apart <= to; level += 1)
    path += contour(values, columns, level * apart);
  return path;
}

/** Where each value stands in the range of its colours, 0 to 1, NaN for none. @param {Quantity} quantity @param {Fields} held @param {number} bulk */
function shares(quantity, held, bulk) {
  const map = held.get(quantity.name);
  if (map === undefined) return null;
  const [from, to] = range(quantity);
  return mapped(map.codes, (code) => {
    const found = value(code, map.scale);
    if (!quantity.over_bulk) return (found - from) / (to - from);
    return turned(found / bulk, from, to);
  });
}

/**
 * Draw a panel's colours: each pixel from the four points of the grid about it, those that hold no value left out.
 * @param {Panel} panel @param {CanvasRenderingContext2D} context @param {Fields} held
 * @param {Float64Array | null} water @param {Explainer} explainer
 * @returns {Span[]} What each half reaches of its bar, a whole one at least.
 */
function picture({ kind, halves }, context, held, water, { index, point }) {
  const { width, height } = context.canvas;
  const columns = index.grid.r_nm[1];
  const rows = index.grid.z_nm[1];
  /** @type {(Float64Array | null)[]} */
  let sides;
  let ramps = halves.map(ramp);
  if (kind === "vector") {
    const [radial, axial] = halves.map((each) => held.get(each.name));
    const most = halves[1].limits[1] || 1;
    const speed =
      radial && axial
        ? mapped(radial.codes, (code) => value(code, radial.scale)).map((each, at) =>
            Math.sqrt(Math.hypot(each, value(axial.codes[at], axial.scale)) / most),
          )
        : null;
    sides = [speed, speed];
    ramps = [SPEED, SPEED];
  } else {
    const own = halves.map((each) => shares(each, held, index.points[point].bulk_M[each.name] ?? 1));
    sides = [own[0], own.at(-1) ?? null];
    ramps = [ramps[0], ramps.at(-1) ?? ramps[0]];
  }
  const image = context.createImageData(width, height);
  const colours = ramps.map((each) => painted(each, context.canvas));
  // A field that the body holds too, as the potential, is drawn through it.
  const cut = sides.map((each) => (each?.some(Number.isNaN) ? water : null));
  const solid = painted(["solid", "solid"], context.canvas);
  const middle = width / 2;
  for (let py = 0; py < height; py += 1) {
    const up = (height - 1 - py + 0.5) / FINE;
    const row = Math.min(Math.floor(up), rows - 2);
    const dz = up - row;
    for (let px = 0; px < width; px += 1) {
      const side = px < middle ? 0 : 1;
      const values = sides[side];
      const out = (side === 0 ? middle - 1 - px + 0.5 : px - middle + 0.5) / FINE;
      const column = Math.min(Math.floor(out), columns - 2);
      const dr = out - column;
      const at = row * columns + column;
      let sum = 0;
      let weight = 0;
      let wetted = 0;
      if (values === null) {
        // Water at rest: its map stays clear, about a body that is as ever.
        const near = Math.round(up) * columns + Math.round(out);
        wetted = water?.[near] ?? 1;
      } else {
        for (let corner = 0; corner < 4; corner += 1) {
          const to = at + (corner & 1) + (corner >> 1) * columns;
          const own = (corner & 1 ? dr : 1 - dr) * (corner >> 1 ? dz : 1 - dz);
          wetted += own * (cut[side]?.[to] ?? 1);
          const each = values[to];
          if (Number.isNaN(each)) continue;
          sum += own * each;
          weight += own;
        }
      }
      const drawn = weight > 0 && wetted >= 0.5;
      const colour = drawn ? colours[side] : solid;
      const place = drawn ? Math.max(0, Math.min(255, Math.round((sum / weight) * 255))) : 0;
      const to = (py * width + px) * 4;
      image.data[to] = colour[place * 4];
      image.data[to + 1] = colour[place * 4 + 1];
      image.data[to + 2] = colour[place * 4 + 2];
      image.data[to + 3] = values === null && wetted >= 0.5 ? 0 : 255;
    }
  }
  context.putImageData(image, 0, 0);
  return sides.map((each) => {
    /** @type {Span} */
    const span = [0, 1];
    for (const one of each ?? []) {
      if (one < span[0]) span[0] = one;
      if (one > span[1]) span[1] = one;
    }
    return span;
  });
}

/** 256 colours along some of the style's, as the browser mixes them. @param {string[]} stops @param {Element} within */
function painted(stops, within) {
  const style = getComputedStyle(within);
  const strip = new OffscreenCanvas(256, 1);
  const context = /** @type {OffscreenCanvasRenderingContext2D} */ (strip.getContext("2d"));
  const fill = context.createLinearGradient(0, 0, 256, 0);
  stops.forEach((each, at) => {
    fill.addColorStop(at / (stops.length - 1), style.getPropertyValue(`--np-x-${each}`).trim() || "#888");
  });
  context.fillStyle = fill;
  context.fillRect(0, 0, 256, 1);
  return context.getImageData(0, 0, 256, 1).data;
}

/**
 * The water's direction at even places of both halves; the radial part points the other way on the left.
 * @param {Panel} panel @param {Fields} held @param {Explainer} explainer
 * @returns {{from: [number, number], by: [number, number]}[]}
 */
export function arrows({ halves }, held, { index }) {
  const [radial, axial] = halves.map((each) => held.get(each.name));
  if (!radial || !axial) return [];
  const { step_nm: grid, r_nm: along, z_nm: up } = index.grid;
  const every = Math.max(1, Math.round(ARROWS / grid));
  const most = halves[1].limits[1] || 1;
  /** @type {{from: [number, number], by: [number, number]}[]} */
  const found = [];
  for (let row = Math.floor(every / 2); row < up[1]; row += every) {
    for (let column = Math.floor(every / 2); column < along[1]; column += every) {
      const at = row * along[1] + column;
      const [ur, uz] = [value(radial.codes[at], radial.scale), value(axial.codes[at], axial.scale)];
      const speed = Math.hypot(ur, uz);
      if (!(speed > SLOW * most)) continue;
      const long = (Math.sqrt(Math.min(speed / most, 1)) * 0.7 + 0.3) * ARROWS * 0.9 * UNIT;
      const [r, z] = [along[0] + column * grid, up[0] + row * grid];
      for (const side of [1, -1])
        found.push({ from: [side * r, z], by: [(side * ur * long) / speed, (-uz * long) / speed] });
    }
  }
  return found;
}

/** An arrow about its own middle. @param {number} x @param {number} y @param {[number, number]} by */
function arrow(x, y, [dx, dy]) {
  const [ex, ey] = [x + dx / 2, y + dy / 2];
  const long = Math.hypot(dx, dy);
  const [ux, uy] = [(dx / long) * 5, (dy / long) * 5];
  const f = (/** @type {number} */ each) => each.toFixed(1);
  return svg("path", {
    class: "np-x-arrow",
    d: `M${f(x - dx / 2)} ${f(y - dy / 2)}L${f(ex)} ${f(ey)}M${f(ex - ux - uy * 0.7)} ${f(ey - uy + ux * 0.7)}L${f(ex)} ${f(ey)}L${f(ex - ux + uy * 0.7)} ${f(ey - uy - ux * 0.7)}`,
  });
}

/**
 * What the probe reads on a panel, to the digits that the bytes hold, over what the full model has there.
 * @param {Panel} panel @param {Fields} held @param {Fields | null} whole @param {number} at
 * @param {import("./study.mjs").State} state
 */
function said({ kind, halves }, held, whole, at, state) {
  if (held.size === 0) return [];
  if (kind === "vector") {
    const now = speed(halves, held, at);
    if (state.rest || now === null) return [read("", "The water is at rest.")];
    if (Number.isNaN(now.value)) return [read("", "outside the electrolyte")];
    // A speed that is zero in the digits that the bytes hold has no direction to give.
    if (/^0(\.0*)?$/.test(digits(now.value, now.margin))) return [read("", "at rest")];
    return [read("", now, halves[0].unit, whole && speed(halves, whole, at), ` ${now.way}`)];
  }
  return halves.map((each) => {
    const colour = each.name.includes("-") ? "np-x-anion" : "np-x-cation";
    const name = each.over_bulk ? el("span", { class: colour }, species(each)) : "";
    const now = one(held.get(each.name), at);
    if (now === null) return read(name, "");
    if (Number.isNaN(now.value))
      return read(name, masked(held).some((codes) => codes[at] !== 0) ? "no value here" : "outside the electrolyte");
    return read(name, now, each.unit, whole && one(whole.get(each.name), at));
  });
}

/** @typedef {{value: number, margin: number, way?: string}} Read A value and how far it may be from the solver's. */

/** @param {import("./fields.mjs").Held | undefined} map @param {number} at @returns {Read | null} */
function one(map, at) {
  if (map === undefined) return null;
  return { value: value(map.codes[at], map.scale), margin: margin(map.codes[at], map.scale) };
}

/** The speed from its two parts, and where it goes. @param {Quantity[]} halves @param {Fields} held @param {number} at @returns {Read | null} */
function speed(halves, held, at) {
  const [radial, axial] = halves.map((each) => one(held.get(each.name), at));
  if (radial === null || axial === null) return null;
  const way =
    Math.abs(axial.value) < Math.abs(radial.value) / 4
      ? "across the pore"
      : axial.value > 0
        ? "towards cis"
        : "towards trans";
  return { value: Math.hypot(radial.value, axial.value), margin: Math.hypot(radial.margin, axial.margin), way };
}

/**
 * One reading with the full model's under it. Two bytes whose margins meet show no difference, so none is given.
 * @param {Node | string} name @param {Read | string} now @param {string} [unit] @param {Read | null} [full]
 * @param {string} [after]
 */
function read(name, now, unit = "", full = null, after = "") {
  const line = el("p", {}, name, " ");
  if (typeof now === "string") {
    line.append(now);
    return el("div", {}, line);
  }
  line.append(el("strong", {}, `${digits(now.value, now.margin)}\u00a0${unit}`), after);
  if (full === null || Number.isNaN(full.value)) return el("div", {}, line);
  const [here, there] = [now, full].map((each) => digits(each.value, each.margin));
  const same = here === there || Math.abs(now.value - full.value) <= now.margin + full.margin;
  const then = same ? "no resolvable difference" : `full model ${there}\u00a0${unit}`;
  return el("div", {}, line, el("p", { class: "np-x-then" }, then));
}
