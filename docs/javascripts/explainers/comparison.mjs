// The figure of the validation page: every compared number by quantity, one quantity against the salt concentration, and
// the numbers as a table. It names no quantity, model or comparison; each comes with the data, which
// docs/scripts/generate.py writes from the committed record.
import { abreast, clear, ended, opened } from "./axes.mjs";
import { el, number, svg } from "./words.mjs";

/** The schema of the data that this module draws. */
const SCHEMA = "nanopnp/comparison-page/v0.11";
/** The columns that it reads, in their order. */
const COLUMNS = [
  "quantity",
  "model",
  "salt_M",
  "bias_mV",
  "ours",
  "reference",
  "error_percent",
  "share_of_limit",
  "verdict",
  "limit_is_an_amount",
];

const WIDEST = 1100;
const NARROWEST = 280;
/** The width of a drawing under which a quantity's name stands over its marks, and the lettering is smaller, in pixels. */
const SMALL = 560;
/** How near the pointer must be to a mark to read it, in pixels. */
const REACH = 16;
/** How far the marks of one salt spread to each side, by their voltage, in pixels. */
const SPREAD = 7;
/** How many rows the table has at first, and how many more each press adds. */
const FIRST = 25;
const MORE = 100;
const MINUS = "\u2212";

/**
 * @typedef {{title: string, name: string, unit: string, group: string}} Quantity
 * @typedef {{quantity: number, model: number, salt: number, bias: number, ours: number, reference: number,
 *   error: number | null, share: number | null, verdict: number, amount: boolean}} Row
 * @typedef {{key: string, title: string}} Group
 * @typedef {{schema: string, groups: Group[], quantities: Quantity[], models: string[],
 *   verdicts: {key: string, name: string}[], columns: string[], rows: (number | null)[][]}} Data
 * @typedef {{row: Row, x: number, y: number, off: string}} Mark One number's place, and the way it lies off the scale.
 */

/** What a number is shown as. */
const MEASURES = [
  { key: "error", name: "Error", title: "Error, %", of: (/** @type {Row} */ row) => row.error },
  { key: "share", name: "Share of its limit", title: "Of its limit", of: (/** @type {Row} */ row) => row.share },
];

/** A value in so many significant digits, with a true minus sign. @param {number | null} value @param {number} [digits] */
function short(value, digits = 4) {
  if (value === null) return "";
  return String(Number(value.toPrecision(digits))).replace("-", MINUS);
}

/** @param {number} value @param {string} unit */
const united = (value, unit) => `${short(value)}${unit === "" ? "" : `\u00a0${unit}`}`;

/** The shape of a verdict's mark about a point: no two verdicts differ by colour alone. @param {string} key @param {number} x @param {number} y */
function shape(key, x, y) {
  const at = `translate(${x.toFixed(1)} ${y.toFixed(1)})`;
  if (key === "accepted")
    return svg("path", { class: "np-c-accepted", d: "M0-4.6L4.6 0L0 4.6L-4.6 0Z", transform: at });
  if (key === "miss")
    return svg("path", { class: "np-c-miss", d: "M-3.6-3.6L3.6 3.6M3.6-3.6L-3.6 3.6", transform: at });
  return svg("circle", { class: key === "pass" ? "np-c-pass" : "np-c-shown", r: 2.7, transform: at });
}

/** The turn of the triangle that stands at the edge for a number beyond it. */
const TURNS = { up: 0, right: 90, down: 180, left: 270 };

/** @param {Mark} mark @param {string} key */
function drawn({ x, y, off }, key) {
  if (off === "") return shape(key, x, y);
  const turn = TURNS[/** @type {keyof typeof TURNS} */ (off)];
  return svg("path", {
    class: `np-c-off np-c-${key}`,
    d: "M0-4.5L4 3.5H-4Z",
    transform: `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${turn})`,
  });
}

/**
 * The size that the scale reaches: the largest, or where a few numbers stand far beyond the rest, less. Those are drawn
 * at the edge.
 * @param {number[]} sizes
 */
export function reach(sizes) {
  const sorted = sizes.toSorted((a, b) => a - b);
  const largest = sorted.at(-1) ?? 0;
  const most = sorted[Math.max(0, Math.ceil(0.98 * sorted.length) - 1)] ?? 0;
  return (largest > 2 * most ? 1.25 * most : largest) || 1;
}

/** Mount the figure. @param {Data} data @param {HTMLElement} figure */
export default function comparison(data, figure) {
  if (data.schema !== SCHEMA || COLUMNS.some((each, at) => data.columns[at] !== each))
    throw new Error("Its data belong to a different version of this page.");
  /** @type {Row[]} */
  const rows = data.rows.map((held) => {
    const [quantity, model, salt, bias, ours, reference] = /** @type {number[]} */ (held);
    const [error, share, verdict, amount] = held.slice(6);
    return { quantity, model, salt, bias, ours, reference, error, share, verdict: verdict ?? 0, amount: amount === 1 };
  });
  const choice = { group: "", measure: 0, verdict: -1, quantity: 0, count: FIRST };
  const first = rows.findIndex((row) => data.verdicts[row.verdict].key === "accepted");
  choice.quantity = rows[Math.max(first, 0)]?.quantity ?? 0;

  const measure = () => MEASURES[choice.measure];
  const shown = () =>
    rows.filter(
      (row) =>
        (choice.group === "" || data.quantities[row.quantity].group === choice.group) &&
        (choice.verdict < 0 || row.verdict === choice.verdict),
    );
  const key = (/** @type {Row} */ row) => data.verdicts[row.verdict].key;

  /** @param {string} label @param {[string, string][]} options @param {string} value @param {(value: string) => void} chosen */
  const select = (label, options, value, chosen) => {
    const box = el("select", {}, ...options.map(([each, name]) => el("option", { value: each }, name)));
    box.value = value;
    box.onchange = () => chosen(box.value);
    return { box, label: el("label", {}, el("span", {}, label), box) };
  };

  const every = [["", "All comparisons"], ...data.groups.map((each) => [each.key, each.title])];
  const group = select("Comparison", /** @type {[string, string][]} */ (every), "", (value) => {
    choice.group = value;
    choice.count = FIRST;
    offer();
    draw();
  });
  const measures = select(
    "Measure",
    MEASURES.map(({ name }, at) => [String(at), name]),
    "0",
    (value) => {
      choice.measure = Number(value);
      choice.count = FIRST;
      draw();
    },
  );
  const quantity = select("Quantity", [], "", (value) => {
    choice.quantity = Number(value);
    draw();
  });
  /** Offer the quantities of the chosen comparison, and keep the chosen one where it is among them. */
  const offer = () => {
    const own = data.quantities
      .map(({ name, group }, at) => ({ name, group, at }))
      .filter((each) => choice.group === "" || each.group === choice.group);
    if (own.length > 0 && !own.some(({ at }) => at === choice.quantity)) choice.quantity = own[0].at;
    quantity.box.replaceChildren(...own.map(({ name, at }) => el("option", { value: String(at) }, name)));
    quantity.box.value = String(choice.quantity);
  };
  offer();
  // The choice of a verdict is the key of the marks too.
  const verdicts = [{ key: "", name: "All results" }, ...data.verdicts].map(({ key, name }, at) => {
    const sign = key === "" ? null : svg("svg", { width: 12, height: 12, "aria-hidden": "true" }, shape(key, 6, 6));
    const button = el("button", { type: "button" }, sign, name);
    button.onclick = () => {
      choice.verdict = at - 1;
      choice.count = FIRST;
      draw();
    };
    return button;
  });

  const strips = panel(data, key);
  const salts = panel(data, key);
  const head = el("tr", {});
  const body = el("tbody", {});
  const count = el("p", { class: "np-x-note", role: "status" });
  const more = el("button", { type: "button" }, `Show ${MORE} more`);
  more.onclick = () => {
    choice.count += MORE;
    numbers(shown());
  };

  /** The numbers as a table, the largest first. @param {Row[]} found */
  const numbers = (found) => {
    // A number without the measure comes after every number that has it.
    const size = (/** @type {Row} */ row) => {
      const value = measure().of(row);
      return value === null ? -1 : Math.abs(value);
    };
    const listed = found.toSorted((a, b) => size(b) - size(a)).slice(0, choice.count);
    const names = ["Quantity", "Model", "Result", "Salt, M", "Voltage, mV", "nanopnp", "Reference", "Error, %"];
    head.replaceChildren(...[...names, "Of its limit"].map((each) => el("th", { scope: "col" }, each)));
    body.replaceChildren(
      ...listed.map((row) => {
        const { name, unit } = data.quantities[row.quantity];
        const texts = [
          name,
          data.models[row.model],
          data.verdicts[row.verdict].name,
          short(row.salt),
          short(row.bias),
          united(row.ours, unit),
          united(row.reference, unit),
          short(row.error, 3),
          `${short(row.share, 3)}${row.amount ? "*" : ""}`,
        ];
        return el("tr", {}, ...texts.map((each) => el("td", {}, each)));
      }),
    );
    const star = listed.some((row) => row.amount)
      ? " * The reference is small, so the limit is a fixed amount and not a percentage."
      : "";
    count.textContent = `${grouped(listed.length)} of ${grouped(found.length)} comparisons, the largest first.${star}`;
    more.hidden = listed.length >= found.length;
  };

  const draw = () => {
    const found = shown();
    for (const [at, button] of verdicts.entries())
      button.setAttribute("aria-pressed", String(at - 1 === choice.verdict));
    strips.draw((width) => byQuantity(data, found, measure(), width));
    const own = found.filter((row) => row.quantity === choice.quantity);
    salts.draw((width) => bySalt(own, measure(), width, data.quantities[choice.quantity].name));
    numbers(found);
  };

  const root = el(
    "div",
    { class: "np-x np-x-no-main np-c" },
    el("div", { class: "np-c-controls" }, group.label, measures.label),
    el("div", { class: "np-x-choice", role: "group", "aria-label": "Results to show" }, ...verdicts),
    el("h4", {}, "Every comparison, by quantity"),
    strips.box,
    el(
      "p",
      { class: "np-x-note" },
      "Point at a mark to read its values. A triangle at the edge is a number beyond the scale.",
    ),
    el("h4", {}, "One quantity against the salt concentration"),
    el("div", { class: "np-c-controls" }, quantity.label),
    salts.box,
    el(
      "p",
      { class: "np-x-note" },
      "The marks of one salt stand side by side, from the lowest voltage to the highest.",
    ),
    el("h4", {}, "Values"),
    count,
    el(
      "div",
      { class: "np-c-scroll", tabindex: 0, role: "region", "aria-label": "Values" },
      el("table", {}, el("thead", {}, head), body),
    ),
    more,
  );
  figure.append(root);
  figure.classList.add("np-x-on");
  draw();
}

/** @param {number} value */
const grouped = (value) => value.toLocaleString("en-GB");

/**
 * A drawing at the width that it has, with the words of the mark under the pointer.
 * @param {Data} data @param {(row: Row) => string} key
 */
function panel(data, key) {
  const tip = el("div", { class: "np-c-tip", hidden: true });
  const held = el("div", {});
  const box = el("div", { class: "np-c-plot" }, held, tip);
  let width = 0;
  /** @type {Mark[]} */
  let marks = [];
  /** @type {(width: number) => {drawing: SVGSVGElement, marks: Mark[]} | null} */
  let make = () => null;

  const redraw = () => {
    if (width === 0) return;
    const made = make(width);
    tip.hidden = true;
    marks = made?.marks ?? [];
    if (made === null) {
      held.replaceChildren(el("p", { class: "np-x-note" }, "No comparison matches this choice."));
      return;
    }
    // What is judged lies over what is not, and a miss over what passes.
    const order = ["shown", "pass", "accepted", "miss"];
    made.drawing.append(
      ...marks
        .toSorted((a, b) => order.indexOf(key(a.row)) - order.indexOf(key(b.row)))
        .map((each) => drawn(each, key(each.row))),
    );
    held.replaceChildren(made.drawing);
  };

  box.addEventListener("pointerleave", () => {
    tip.hidden = true;
  });
  box.addEventListener("pointermove", (event) => {
    const from = held.getBoundingClientRect();
    const [x, y] = [event.clientX - from.left, event.clientY - from.top];
    let [best, away] = [/** @type {Mark | null} */ (null), REACH];
    for (const mark of marks) {
      const far = Math.hypot(mark.x - x, mark.y - y);
      if (far < away) [best, away] = [mark, far];
    }
    tip.hidden = best === null;
    if (best === null) return;
    const { row } = best;
    const { name, unit } = data.quantities[row.quantity];
    const lines = [
      `${data.models[row.model]}, ${short(row.salt)}\u00a0M, ${short(row.bias)}\u00a0mV`,
      `nanopnp: ${united(row.ours, unit)}`,
      `Reference: ${united(row.reference, unit)}`,
      row.error === null ? "" : `Error: ${short(row.error, 3)}%`,
      row.share === null ? "No limit is set." : `Of its limit: ${short(row.share, 3)}`,
      data.verdicts[row.verdict].name,
    ];
    tip.replaceChildren(el("strong", {}, name), ...lines.filter(Boolean).map((each) => el("span", {}, each)));
    const left = Math.max(0, Math.min(best.x + 14, width - tip.offsetWidth));
    tip.style.left = `${left}px`;
    tip.style.top = `${best.y + 14}px`;
  });
  new ResizeObserver(() => {
    const now = Math.round(Math.min(Math.max(box.clientWidth, NARROWEST), WIDEST));
    if (box.clientWidth === 0 || now === width) return;
    width = now;
    // Drawn in the next frame, since the drawing's own height changes what is observed.
    requestAnimationFrame(redraw);
  }).observe(box);
  return {
    box,
    /** @param {typeof make} next */
    draw(next) {
      make = next;
      redraw();
    },
  };
}

/** The axis of a measure, which holds no error or the limit too, and where a number stands on it. @param {number[]} values @param {typeof MEASURES[number]} measured @param {number} length @param {(values: number[], per: number) => boolean} fits */
function scale(values, measured, length, fits) {
  const size = reach(values.map(Math.abs));
  const share = measured.key === "share";
  // A share has no sign, and its axis takes in the limit, 1.
  const low = share ? 0 : Math.max(-size, Math.min(0, ...values));
  const high = share ? Math.max(size, 1) : Math.min(size, Math.max(0, ...values));
  const axis = opened(low, high, length, fits);
  return { ...axis, rule: share ? 1 : 0 };
}

/** The number of decimals that the ticks of an axis need. @param {number[]} ticks */
const decimals = (ticks) => Math.max(0, ...ticks.map((each) => (String(each).split(".")[1] ?? "").length));

/** A drawing's frame. @param {number} width @param {number} height @param {number} letters @param {string} label */
function sheet(width, height, letters, label) {
  const drawing = svg("svg", { width, height, role: "img", "aria-label": label });
  drawing.style.setProperty("--np-c-letters", `${letters}px`);
  return drawing;
}

/**
 * Each number on the strip of its quantity.
 * @param {Data} data @param {Row[]} rows @param {typeof MEASURES[number]} measured @param {number} width
 */
function byQuantity(data, rows, measured, width) {
  const usable = rows.filter((row) => measured.of(row) !== null);
  if (usable.length === 0) return null;
  const narrow = width < SMALL;
  const letters = narrow ? 13 : 14;
  const names = data.quantities.map((_, at) => at).filter((at) => usable.some((row) => row.quantity === at));
  const band = narrow ? 46 : 30;
  const room = { left: narrow ? 12 : 290, right: 16 };
  const length = width - room.left - room.right;
  const values = usable.map((row) => /** @type {number} */ (measured.of(row)));
  const floor = names.length * band + 8;
  const axis = scale(values, measured, length, (ticks, per) => {
    const digits = decimals(ticks);
    return clear(
      ticks.map((each) => ({ at: each * per, text: number(each, digits) })),
      letters,
    );
  });
  const x = (/** @type {number} */ value) => room.left + ((value - axis.from) / (axis.to - axis.from)) * length;
  const digits = decimals(axis.ticks);
  const drawing = sheet(width, floor + 50, letters, `${measured.name} of each comparison, by quantity`);
  const label = (/** @type {number} */ each) => ({ value: each, at: x(each), text: number(each, digits) });
  const labels = axis.ticks.map(label);
  const ends = [axis.from, axis.to].filter((each) => !axis.ticks.includes(each));
  const room_for = ends.map((each) => ({ value: each, at: x(each), text: short(each) }));
  drawing.append(
    ...names.flatMap((at, place) => [
      svg("path", { class: "np-c-guide", d: `M${x(axis.from)} ${middle(place)}H${x(axis.to)}` }),
      svg(
        "text",
        narrow ? { x: 0, y: place * band + 13 } : { x: room.left - 16, y: middle(place) + 5, "text-anchor": "end" },
        data.quantities[at].name,
      ),
    ]),
    svg("path", { class: "np-c-rule", d: `M${x(axis.rule)} 0V${floor}` }),
    svg("path", { class: "np-c-spine", d: `M${x(axis.from)} ${floor}H${x(axis.to)}` }),
    ...axis.minor.map((each) => svg("path", { class: "np-c-spine", d: `M${x(each)} ${floor}v4` })),
    ...[...axis.ticks, ...ends].map((each) => svg("path", { class: "np-c-spine", d: `M${x(each)} ${floor}v7` })),
    ...[...labels, ...ended(labels, room_for, (one, other) => abreast(one, other, letters))].map(({ at, text }) =>
      svg("text", { x: at, y: floor + 22, "text-anchor": "middle" }, text),
    ),
    svg(
      "text",
      { x: room.left + length / 2, y: floor + 43, "text-anchor": "middle", class: "np-c-quiet" },
      title(measured),
    ),
  );
  /** The middle of a strip. @param {number} place */
  function middle(place) {
    return place * band + (narrow ? 30 : band / 2);
  }
  const marks = usable.map((row, place) => {
    const value = /** @type {number} */ (measured.of(row));
    // Spread over the strip by the golden ratio, which keeps near numbers apart and every drawing the same.
    const across = (((place * 0.618034) % 1) - 0.5) * 20;
    const held = Math.min(Math.max(value, axis.from), axis.to);
    return {
      row,
      x: x(held),
      y: middle(names.indexOf(row.quantity)) + across,
      off: value > axis.to ? "right" : value < axis.from ? "left" : "",
    };
  });
  return { drawing, marks };
}

/** An axis's title, which says what stands at its dashed line. @param {typeof MEASURES[number]} measured */
const title = (measured) => (measured.key === "share" ? "Difference over the limit (1 is the limit)" : measured.title);

/**
 * One quantity's numbers over the salt, on a scale of powers of ten.
 * @param {Row[]} rows @param {typeof MEASURES[number]} measured @param {number} width @param {string} name
 */
function bySalt(rows, measured, width, name) {
  const usable = rows.filter((row) => measured.of(row) !== null);
  if (usable.length === 0) return null;
  const letters = width < SMALL ? 13 : 14;
  const room = { left: 56, right: 24, top: 34, bottom: 52 };
  const height = 340;
  const values = usable.map((row) => /** @type {number} */ (measured.of(row)));
  const rise = height - room.top - room.bottom;
  const axis = scale(values, measured, rise, (ticks, per) => (ticks[1] - ticks[0]) * per >= 28);
  const y = (/** @type {number} */ value) => room.top + ((axis.to - value) / (axis.to - axis.from)) * rise;
  const salts = [...new Set(usable.map((row) => row.salt))].sort((a, b) => a - b);
  const [least, most] = [Math.log10(salts[0]), Math.log10(salts[salts.length - 1])];
  const [from, to] = [room.left + 2 * SPREAD, width - room.right - SPREAD];
  const x = (/** @type {number} */ salt) =>
    most > least ? from + ((Math.log10(salt) - least) / (most - least)) * (to - from) : (from + to) / 2;
  const powers = Array.from({ length: 12 }, (_, at) => Number(`1e${at - 6}`)).filter(
    (each) => each > salts[0] && each < salts[salts.length - 1],
  );
  const label = (/** @type {number} */ salt) => ({ at: x(salt), text: String(salt) });
  const tens = powers.map(label);
  const ends = [...new Set([salts[0], salts[salts.length - 1]])].map(label);
  const floor = height - room.bottom + 8;
  const digits = decimals(axis.ticks);
  const volts = Math.max(1, ...usable.map((row) => Math.abs(row.bias)));
  const drawing = sheet(width, height, letters, `${measured.name} of ${name} against the salt concentration`);
  const edges = [axis.from, axis.to].filter((each) => !axis.ticks.includes(each));
  drawing.append(
    svg("path", { class: "np-c-rule", d: `M${room.left} ${y(axis.rule)}H${to + SPREAD}` }),
    svg("path", { class: "np-c-spine", d: `M${x(salts[0])} ${floor}H${x(salts[salts.length - 1])}` }),
    svg("path", { class: "np-c-spine", d: `M${room.left} ${y(axis.from)}V${y(axis.to)}` }),
    // A short tick at each salt that was solved.
    ...salts.map((each) => svg("path", { class: "np-c-spine", d: `M${x(each)} ${floor}v4` })),
    ...[...tens, ...ends].map(({ at }) => svg("path", { class: "np-c-spine", d: `M${at} ${floor}v7` })),
    ...[...tens, ...ended(tens, ends, (one, other) => abreast(one, other, letters))].map(({ at, text }) =>
      svg("text", { x: at, y: floor + 22, "text-anchor": "middle" }, text),
    ),
    ...axis.minor.map((each) => svg("path", { class: "np-c-spine", d: `M${room.left} ${y(each)}h-4` })),
    ...[...axis.ticks, ...edges].map((each) => svg("path", { class: "np-c-spine", d: `M${room.left} ${y(each)}h-7` })),
    ...axis.ticks.map((each) =>
      svg("text", { x: room.left - 11, y: y(each) + 5, "text-anchor": "end" }, number(each, digits)),
    ),
    svg("text", { x: 0, y: 14, class: "np-c-quiet" }, title(measured)),
    svg(
      "text",
      { x: (from + to) / 2, y: height - 3, "text-anchor": "middle", class: "np-c-quiet" },
      "Salt concentration, M",
    ),
  );
  const marks = usable.map((row) => {
    const value = /** @type {number} */ (measured.of(row));
    return {
      row,
      x: x(row.salt) + (row.bias / volts) * SPREAD,
      y: y(Math.min(Math.max(value, axis.from), axis.to)),
      off: value > axis.to ? "up" : value < axis.from ? "down" : "",
    };
  });
  return { drawing, marks };
}
