// Where an axis has its ticks: at round values that stand evenly apart, as close as their labels leave room for, and,
// where the axis is one that the study sweeps, at each value that was solved. A value of special interest, such as the
// bulk's concentration or the present state, is marked besides these and never in their place.

export const ROUND = [1, 2, 2.5, 5];
/** The least room between two labels of a horizontal axis, in pixels. */
const APART = 6;
/** The widths of what a number is written with over the size of Inter, whose figures are tabular. */
const NARROW = 0.3;
const WIDE = 0.64;

/** A multiple of a step without the round-off of the product. @param {number} value */
const tidy = (value) => Number(value.toPrecision(12));

/**
 * The round values from `from` to `to` at the least step that `fits`. A step that lands on the values of a sweep, which
 * stand `spacing` apart, goes before a finer one that does not.
 * @param {number} from @param {number} to @param {(values: number[]) => boolean} fits @param {number} [spacing]
 * @returns {number[]}
 */
export function regular(from, to, fits, spacing = 0) {
  if (!(to > from)) return [from];
  const least = Math.floor(Math.log10(to - from)) - 2;
  const steps = [0, 1, 2, 3].flatMap((power) => ROUND.map((each) => tidy(each * 10 ** (least + power))));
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

/**
 * Whether labels about their own places leave each other room.
 * @param {{at: number, text: string}[]} labels Their middles, in pixels, in any order. @param {number} size
 */
export function clear(labels, size) {
  const sorted = labels.toSorted((a, b) => a.at - b.at);
  return sorted.every(({ at, text }, place) => {
    const next = sorted[place + 1];
    return next === undefined || next.at - at >= (width(text, size) + width(next.text, size)) / 2 + APART;
  });
}
