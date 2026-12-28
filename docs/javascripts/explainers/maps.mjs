// The maps of a state in one row: each field in the plane of the pore's axis, the half to the right mirrored. The
// colours keep one range for every state of the page, one height scale serves all, and one probe reads them all.
import { contour, round } from "./contours.mjs";
import { fields, step, value } from "./fields.mjs";
import { capital, el, ion, number, svg } from "./words.mjs";

/**
 * @typedef {import("./study.mjs").Explainer} Explainer
 * @typedef {import("./study.mjs").Quantity} Quantity
 * @typedef {Map<string, import("./fields.mjs").Held>} Fields
 * @typedef {{title: string, kind: "scalar" | "vector", halves: Quantity[]}} Panel
 */

/** Pixels of a picture for each step of the grid, and units of a drawing for each nm. */
const FINE = 6;
const UNIT = 30;
/** The room of the scale of heights, in units. */
const MARGIN = 60;
/** Below this width of each map, in CSS pixels, one is shown at a time. */
const NARROW = 220;
/** The distance between two arrows, in nm. */
const ARROWS = 0.9;
/** The share of the page's fastest flow below which an arrow has no direction worth a mark. */
const SLOW = 0.002;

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
  const reach = along[0] + grid * (columns - 1);
  const [low, high] = [up[0], up[0] + grid * (rows - 1)];
  const every = panels(explainer);
  const levels = new Map(
    every
      .filter((each) => each.kind === "scalar" && !each.halves[0].over_bulk)
      .map(({ halves: [quantity] }) => {
        const [from, to] = quantity.limits;
        return [quantity.name, round((to - from) / 30)];
      }),
  );
  /** Where the probe is: a signed distance from the axis and a height, in nm. */
  const probe = { r: 0, z: Math.min(Math.max(0, low), high) };
  /** @type {Fields} */
  let held = new Map();
  /** The water's place, which every state shares: the mesh is one. @type {Float64Array | null} */
  let water = null;
  let outline = "";
  let shown = 0;
  let asked = 0;

  const x = (/** @type {number} */ r) => (r + reach) * UNIT;
  const y = (/** @type {number} */ z) => (high - z) * UNIT;
  const size = { width: 2 * reach * UNIT, height: (high - low) * UNIT };

  const drawn = every.map((panel, at) => {
    const canvas = el("canvas", { width: 2 * (columns - 1) * FINE, height: (rows - 1) * FINE, "aria-hidden": "true" });
    const over = svg("svg", { viewBox: `0 0 ${size.width} ${size.height}`, "aria-hidden": "true" });
    const reading = el("p", { class: "np-x-reading" });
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
      key(panel, index),
      reading,
    );
    return { panel, canvas, over, reading, tab, picture, element };
  });

  const ticks = [low, ...(low < 0 && high > 0 ? [0] : []), high];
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
    ...ticks.map((z) => svg("path", { class: "np-x-spine", d: `M48 ${y(z)}H54` })),
    ...ticks.map((z) =>
      svg(
        "text",
        { x: 44, y: y(z) + (z === high ? 14 : z === low ? -4 : 5), "text-anchor": "end" },
        `${number(z, 0)}${z === high ? " nm" : ""}`,
      ),
    ),
    svg("text", { x: 44, y: 36, "text-anchor": "end", class: "np-x-quiet" }, "cis"),
    svg("text", { x: 44, y: size.height - 24, "text-anchor": "end", class: "np-x-quiet" }, "trans"),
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
    "Point at a map to read all of them, or give a place: ",
    el("label", {}, el("var", {}, "r"), " ", r, " nm"),
    el("label", {}, el("var", {}, "z"), " ", z, " nm"),
  );
  const contours = [...levels].map(([name, each]) => {
    const { unit, field } = /** @type {Quantity} */ (index.quantities.find((quantity) => quantity.name === name));
    return `The lines of the ${field.replaceAll("_", " ")} stand ${each} ${unit} apart.`;
  });
  const note = el(
    "p",
    { class: "np-x-note" },
    [
      "Grey is what holds no water: the pore\u2019s body and the membrane.",
      ...contours,
      ...(index.quantities.some((each) => each.over_bulk)
        ? ["An ion\u2019s map is blank where its concentration is the bulk\u2019s, as it is far from the pore."]
        : []),
      "Every state is drawn in the same colours.",
    ].join(" "),
  );
  const box = el("div", { class: "np-x-maps" }, tabs, status, row, reads, note);

  function choose() {
    drawn.forEach((each, at) => {
      each.element.classList.toggle("np-x-shown", at === shown);
      each.tab.setAttribute("aria-pressed", String(at === shown));
    });
  }

  /** The place in the grid's bytes that is nearest to the probe. */
  const nearest = () => {
    const column = Math.min(Math.round((Math.abs(probe.r) - along[0]) / grid), columns - 1);
    return Math.round((probe.z - low) / grid) * columns + Math.max(column, 0);
  };

  function read() {
    const at = nearest();
    for (const { panel, reading, over } of drawn) {
      reading.replaceChildren(...said(panel, held, at, explainer.state()));
      const cross = over.querySelector(".np-x-cross");
      cross?.setAttribute("d", `M${x(probe.r) - 9} ${y(probe.z)}h18M${x(probe.r)} ${y(probe.z) - 9}v18`);
    }
  }

  /** @param {number} at @param {number} height */
  function point(at, height) {
    probe.r = Math.min(Math.max(at, -reach), reach);
    probe.z = Math.min(Math.max(height, low), high);
    if (document.activeElement !== r) r.value = String(Number(Math.abs(probe.r).toFixed(2)));
    if (document.activeElement !== z) z.value = String(Number(probe.z.toFixed(2)));
    read();
  }
  for (const input of [r, z])
    input.oninput = () => {
      if (input.value !== "" && Number.isFinite(input.valueAsNumber)) point(r.valueAsNumber || 0, z.valueAsNumber || 0);
    };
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
    for (const { panel, canvas, over } of drawn) {
      const context = /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d"));
      context.clearRect(0, 0, canvas.width, canvas.height);
      if (held.size > 0) picture(panel, context, held, water, explainer);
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
        svg("path", { class: "np-x-cross" }),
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
    const late = setTimeout(() => {
      if (own !== asked) return;
      paint();
      told("The maps are loading.");
    }, 120);
    try {
      const found = await fields(explainer, state);
      if (own !== asked) return;
      held = found;
      if (water === null) {
        water = wet(found.size > 0 ? found : await fields(explainer, explainer.state(0)), columns);
        outline = water === null ? "" : contour(water, columns, 0.5);
      }
      if (own !== asked) return;
      told(state.status === "solved" ? "" : "This combination has no maps, because it has no result.");
    } catch (error) {
      if (own !== asked) return;
      held = new Map();
      told(`The maps are not here, so the numbers stand alone. ${error instanceof Error ? error.message : error}`);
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

/** @param {Panel} panel */
function heading({ title, halves }) {
  if (!halves[0].over_bulk) return el("h4", {}, title);
  return el(
    "h4",
    { class: "np-x-two" },
    ...halves.map((each) =>
      el("span", { class: each.name.includes("-") ? "np-x-anion" : "np-x-cation" }, species(each)),
    ),
  );
}

/** The colours of a map with the values of their ends and middle. @param {Panel} panel @param {import("./study.mjs").Index} index */
function key({ kind, halves }, index) {
  /** @param {string[]} stops @param {string[]} words */
  const bar = (stops, words) =>
    el(
      "div",
      { class: "np-x-key" },
      el("i", { style: `background: linear-gradient(to right, ${gradient(stops)})` }),
      el("span", {}, ...words.map((each) => el("span", {}, each))),
    );
  if (kind === "vector") {
    const [, most] = halves[1].limits;
    // The colour grows as the root of the speed, so its middle is a quarter of its end.
    return bar(SPEED, ["0", brief(most / 4), `${brief(most)} ${halves[1].unit}`]);
  }
  return el(
    "div",
    { class: "np-x-keys" },
    ...halves.map((each) => {
      const [from, to] = range(each);
      const bulk = each.over_bulk ? (index.points[0].bulk_M[each.name] ?? 1) : 1;
      // The colours turn at the bulk's concentration, whatever the range to each side of it.
      const same = index.points.every((point) => point.bulk_M[each.name] === bulk);
      if (!each.over_bulk) return bar(ramp(each), [brief(from), from < 0 ? "0" : "", `${brief(to)} ${each.unit}`]);
      return same
        ? bar(ramp(each), [brief(from * bulk), brief(bulk), `${brief(to * bulk)} ${each.unit}`])
        : bar(ramp(each), [`${brief(from)}\u00d7`, "1", `${brief(to)}\u00d7`]);
    }),
  );
}

/** The range of a quantity's colours: one with values of both signs is even about zero. @param {Quantity} quantity @returns {[number, number]} */
function range({ limits: [from, to] }) {
  if (from >= 0) return [from, to];
  const most = Math.max(-from, to);
  return [-most, most];
}

/** Two figures of a number. @param {number} value */
function brief(value) {
  if (value === 0) return "0";
  const digits = Math.max(0, 1 - Math.floor(Math.log10(Math.abs(value))));
  return number(Number(value.toPrecision(2)), Math.min(digits, 5));
}

/** @param {Uint8Array} codes @param {(code: number) => number} read */
const mapped = (codes, read) => {
  const table = Float64Array.from({ length: 256 }, (_, code) => read(code));
  return Float64Array.from(codes, (code) => table[code]);
};

/**
 * How much of the water stands about each point of the grid, 0 to 1, so that its edge at a half is a smooth line; null
 * where the maps tell no water from the rest.
 * @param {Fields} held @param {number} columns
 */
function wet(held, columns) {
  const some = [...held.values()].find(({ codes }) => codes.includes(0));
  if (some === undefined) return null;
  const { codes } = some;
  const rows = codes.length / columns;
  return Float64Array.from(codes, (_, at) => {
    const [row, column] = [Math.floor(at / columns), at % columns];
    let sum = 0;
    for (let dy = -1; dy <= 1; dy += 1) {
      for (let dx = -1; dx <= 1; dx += 1) {
        // The axis mirrors the grid, and its other edges go on as they are.
        const y = Math.min(Math.max(row + dy, 0), rows - 1);
        const x = Math.min(Math.abs(column + dx), columns - 1);
        if (codes[y * columns + x] !== 0) sum += (dx === 0 ? 2 : 1) * (dy === 0 ? 2 : 1);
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
    const decades = Math.log(found / bulk);
    return 0.5 + (0.5 * decades) / (decades < 0 ? -Math.log(from) : Math.log(to));
  });
}

/**
 * Draw a panel's colours: each pixel from the four points of the grid about it, those that hold no value left out.
 * @param {Panel} panel @param {CanvasRenderingContext2D} context @param {Fields} held
 * @param {Float64Array | null} water @param {Explainer} explainer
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
 * What the probe reads on a panel, to the digits that the bytes hold.
 * @param {Panel} panel @param {Fields} held @param {number} at @param {import("./study.mjs").State} state
 */
function said({ kind, halves }, held, at, state) {
  if (kind === "vector") {
    const [radial, axial] = halves.map((each) => held.get(each.name));
    if (held.size > 0 && (state.rest || !radial || !axial)) return ["The water is at rest."];
    if (!radial || !axial) return ["\u2013"];
    const [ur, uz] = [value(radial.codes[at], radial.scale), value(axial.codes[at], axial.scale)];
    if (Number.isNaN(ur)) return ["no water here"];
    const speed = Math.hypot(ur, uz);
    if (speed === 0) return ["at rest"];
    const fine = Math.max(step(radial.codes[at], radial.scale), step(axial.codes[at], axial.scale));
    const to = Math.abs(uz) < Math.abs(ur) / 4 ? "across the pore" : uz > 0 ? "towards cis" : "towards trans";
    return [el("strong", {}, `${digits(speed, fine)} ${halves[0].unit}`), ` ${to}`];
  }
  return halves.map((each) => {
    const map = held.get(each.name);
    const name = each.over_bulk
      ? el("span", { class: each.name.includes("-") ? "np-x-anion" : "np-x-cation" }, species(each))
      : "";
    if (map === undefined) return el("span", {}, name, " \u2013");
    const code = map.codes[at];
    if (code === 0) return el("span", {}, name, " no water here");
    return el(
      "span",
      {},
      name,
      " ",
      el("strong", {}, `${digits(value(code, map.scale), step(code, map.scale))} ${each.unit}`),
    );
  });
}

/** A number to the digit that a step of its scale reaches. @param {number} value @param {number} fine */
function digits(value, fine) {
  return number(value, fine > 0 ? Math.max(0, Math.min(6, Math.ceil(-Math.log10(fine)))) : 0);
}
