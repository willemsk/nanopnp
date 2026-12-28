// Where an axis has its ticks: at round values that stand evenly apart, as close as their labels leave room for, and,
// where the axis is one that the study sweeps, at each value that was solved. It ends on a tick at both ends. A value of
// special interest, such as the bulk's concentration or the present state, is marked besides these and never in their
// place.

export const ROUND = [1, 2, 2.5, 5];
/** The least room between two labels of a horizontal axis, in pixels. */
const APART = 6;
/** The least room between the ticks of a division of an axis, in pixels. */
const DIVIDED = 6;
/** The widths of what a number is written with over the size of Inter, whose figures are tabular. */
const NARROW = 0.3;
const WIDE = 0.64;

/** A multiple of a step without the round-off of the product. @param {number} value */
const tidy = (value) => Number(value.toPrecision(12));

/** The round steps that an axis over `span` may take, the finest first. @param {number} span */
function stepsOf(span) {
  const least = Math.floor(Math.log10(span)) - 2;
  return [0, 1, 2, 3].flatMap((power) => ROUND.map((each) => tidy(each * 10 ** (least + power))));
}

/**
 * The round values from `from` to `to` at the least step that `fits`. A step that lands on the values of a sweep, which
 * stand `spacing` apart, goes before a finer one that does not.
 * @param {number} from @param {number} to @param {(values: number[]) => boolean} fits @param {number} [spacing]
 * @returns {number[]}
 */
export function regular(from, to, fits, spacing = 0) {
  if (!(to > from)) return [from];
  const steps = stepsOf(to - from);
  const lands = (/** @type {number} */ step) => {
    const times = step / spacing;
    return times >= 1 - 1e-9 && Math.abs(times - Math.round(times)) < 1e-9;
  };
  for (const step of [...(spacing > 0 ? steps.filter(lands) : []), ...steps]) {
    const first = Math.ceil(from / step - 1e-9);
    const last = Math.floor(to / step + 1e-9);
    if (last - first < 1) continue;
    // The sum rids a zero of its sign.
    const values = Array.from({ length: last - first + 1 }, (_, at) => tidy((first + at) * step) + 0);
    if (fits(values)) return values;
  }
  return [from, to];
}

/** How far apart the values of a sweep stand, or 0 where that differs. @param {number[]} values */
export function spacing(values) {
  const step = tidy((values[values.length - 1] - values[0]) / (values.length - 1));
  return values.every((each, at) => Math.abs(each - values[0] - at * step) < 1e-9 * Math.abs(step || 1)) ? step : 0;
}

/** About how wide a label is, in pixels: it is asked for before the page's font is there. @param {string} text @param {number} size */
export function width(text, size) {
  return Array.from(text).reduce((sum, each) => sum + (/[. ,]/.test(each) ? NARROW : WIDE) * size, 0);
}

/** @typedef {{at: number, text: string}} Label Its middle along its axis, in pixels. */

/** Whether two labels of a horizontal axis leave each other room. @param {Label} one @param {Label} other @param {number} size */
export const abreast = (one, other, size) =>
  Math.abs(one.at - other.at) >= (width(one.text, size) + width(other.text, size)) / 2 + APART;

/** Whether two labels of a vertical axis do. @param {Label} one @param {Label} other @param {number} size */
export const above = (one, other, size) => Math.abs(one.at - other.at) >= size + 2;

/** Whether labels about their own places leave each other room. @param {Label[]} labels In any order. @param {number} size */
export function clear(labels, size) {
  const sorted = labels.toSorted((a, b) => a.at - b.at);
  return sorted.every((each, place) => place === 0 || abreast(sorted[place - 1], each, size));
}

/** The multiples of a step from `from` to `to`. @param {number} from @param {number} to @param {number} step */
function multiples(from, to, step) {
  const first = Math.ceil(from / step - 1e-9);
  const last = Math.floor(to / step + 1e-9);
  return Array.from({ length: last - first + 1 }, (_, at) => tidy((first + at) * step) + 0);
}

/** The divisions of a step into round parts: quarters before fifths, and halves last. @param {number} step */
function divisions(step) {
  const round = (/** @type {number} */ value) => {
    const mantissa = value / 10 ** Math.floor(Math.log10(value) + 1e-9);
    return ROUND.some((each) => Math.abs(each - mantissa) < 1e-9);
  };
  return [4, 5, 2].map((parts) => tidy(step / parts)).filter(round);
}

/**
 * An axis whose range is the page's to choose, over `length` pixels and for values from `low` to `high`. Its labels
 * stand at the least round step that `fits`, where a unit of the axis takes `per` pixels, and it ends at the multiples
 * of a round division of that step, with a tick at each.
 * @param {number} low @param {number} high @param {number} length
 * @param {(values: number[], per: number) => boolean} fits
 * @returns {{from: number, to: number, ticks: number[], minor: number[]}}
 */
export function opened(low, high, length, fits) {
  for (const step of high > low ? stepsOf(high - low) : []) {
    for (const part of [...divisions(step), step]) {
      const from = tidy(Math.floor(low / part + 1e-9) * part) + 0;
      const to = tidy(Math.ceil(high / part - 1e-9) * part) + 0;
      const per = length / (to - from);
      if (part * per < DIVIDED) continue;
      const ticks = multiples(from, to, step);
      // A coarser division widens the range further, so only the next step's labels could fit where these do not.
      if (ticks.length > 1 && fits(ticks, per)) return { from, to, ticks, minor: multiples(from, to, part) };
      break;
    }
  }
  return { from: low, to: high > low ? high : low + 1, ticks: [low], minor: [] };
}

/**
 * The labels that the ends of an axis have room for beside the ones that it has, each a label too, once taken.
 * @param {Label[]} labels @param {Label[]} ends @param {(one: Label, other: Label) => boolean} fit
 */
export function ended(labels, ends, fit) {
  /** @type {Label[]} */
  const taken = [];
  for (const end of ends) if ([...labels, ...taken].every((each) => fit(each, end))) taken.push(end);
  return taken;
}
