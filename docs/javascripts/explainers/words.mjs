// How the figures write a number and a part of the page.

/**
 * An element with its attributes and children; a child that is null is left out.
 * @template {keyof HTMLElementTagNameMap} K
 * @param {K} tag @param {Record<string, string | number | boolean | null | undefined>} [attributes]
 * @param {(Node | string | null)[]} children @returns {HTMLElementTagNameMap[K]}
 */
export function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) set(element, name, value);
  element.append(...children.filter((each) => each !== null));
  return element;
}

/**
 * The same for a drawing's part.
 * @template {keyof SVGElementTagNameMap} K
 * @param {K} tag @param {Record<string, string | number | boolean | null | undefined>} [attributes]
 * @param {(Node | string | null)[]} children @returns {SVGElementTagNameMap[K]}
 */
export function svg(tag, attributes = {}, ...children) {
  const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) set(element, name, value);
  element.append(...children.filter((each) => each !== null));
  return element;
}

/** @param {Element} element @param {string} name @param {string | number | boolean | null | undefined} value */
export function set(element, name, value) {
  if (value === null || value === undefined || value === false) element.removeAttribute(name);
  else element.setAttribute(name, value === true ? "" : String(value));
}

/** A number with a true minus sign and `digits` decimals; a rounded zero has no sign. @param {number} value @param {number} digits */
export function number(value, digits) {
  const text = value.toFixed(digits);
  return (Number(text) === 0 ? text.replace("-", "") : text).replace("-", "\u2212");
}

/** What stands between a number and its unit, which no line may end at. */
const NEXT = "\u00a0";

/** A current in pA. @param {number} amperes */
export function pA(amperes) {
  return `${number(amperes * 1e12, 1)}${NEXT}pA`;
}

/** The smallest current that the pages tell from none, in A: half of the last digit that `pA` writes. */
export const NONE_A = 0.05e-12;

/** A current over the full model's: one that reads as none is none, whatever the sign of its round-off. @param {number} now @param {number} full */
const proportion = (now, full) => (Math.abs(now) < NONE_A ? 0 : now / full);

/**
 * How a current compares with the full model's, or nothing where that one is none.
 * @param {number} now @param {number | null | undefined} full
 */
export function compared(now, full) {
  if (full === null || full === undefined || Math.abs(full) < NONE_A) return "";
  const ratio = proportion(now, full);
  const share = ratio - 1;
  if (Math.abs(share) < 0.0005) return "within 0.1% of the full model";
  if (ratio < 0) return "opposite in direction to the full model";
  // Of a negative current "larger" could mean either way.
  return `${number(Math.abs(share) * 100, 1)}% ${share > 0 ? "stronger" : "weaker"} than in the full model`;
}

/** The same as a table's entry: the change of its size, in per cent. @param {number} now @param {number | null | undefined} full */
export function change(now, full) {
  if (full === null || full === undefined || Math.abs(full) < NONE_A) return "";
  const ratio = proportion(now, full);
  if (ratio < 0) return "reversed";
  const percent = number((ratio - 1) * 100, 1);
  return `${percent.startsWith("\u2212") || Number(percent) === 0 ? "" : "+"}${percent}%`;
}

const ZEROS = /^(\D?(?:0\.0*[1-9]\d\d|[1-9]\.\d\d|[1-9]\d\.\d|[1-9]\d{2,}\.\d)\d*?)0+$/;
const WHOLE = /^(\D?[1-9]\d{2,})\.0+$/;

/**
 * A number to the last digit that it holds, where it may be wrong by `margin`: that digit is then wrong by one at most.
 * Zeros at its end past the third significant digit are left out, as where a map holds one value everywhere.
 * @param {number} value @param {number} margin
 */
export function held(value, margin) {
  if (!(margin > 0)) return number(value, 0);
  const digits = Math.min(6, Math.floor(-Math.log10(margin)));
  // A digit before the point is rounded away as one behind it is.
  return digits >= 0
    ? number(value, digits).replace(WHOLE, "$1").replace(ZEROS, "$1")
    : number(Math.round(value * 10 ** digits) / 10 ** digits, 0);
}

/** Words as a sentence joins them, as the pages' own prose does: "a, b and c". @param {string[]} words */
export function listed(words) {
  if (words.length < 2) return words.join("");
  return `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`;
}

/**
 * Parts of the equations as a sentence names them, and whether they are more than one: "advection and the salt and wall
 * factors of the viscosity". An equation is one by its title, and the factors of a property stand together and last.
 * @param {{name: string, place: string}[]} marks
 */
export function phrased(marks) {
  /** @type {string[]} */
  const words = [];
  /** @type {Map<string, string[]>} */
  const factors = new Map();
  for (const { name, place } of marks) {
    const [, property, factor] = /^(.*), ([^,]+)$/.exec(name) ?? [];
    if (factor) factors.set(property, [...(factors.get(property) ?? []), factor]);
    else words.push(place === "title" ? `the ${lower(name)} equation` : lower(name));
  }
  for (const [property, each] of factors)
    words.push(`the ${listed(each)} factor${each.length > 1 ? "s" : ""} of the ${lower(property)}`);
  return { text: listed(words), many: marks.length > 1 };
}

/**
 * A value of an axis in the unit that a reader sees, volts as millivolts. The point moves and no digit does, so nothing
 * is rounded away and nothing is round-off: 0.0125 V is 12.5 mV.
 * @param {{unit: string}} axis @param {number} value
 */
export function measured({ unit }, value) {
  if (unit !== "V") return { amount: value, unit };
  const [digits, power = "0"] = String(value).split("e");
  return { amount: Number(`${digits}e${Number(power) + 3}`), unit: "mV" };
}

/** A value of an axis with its unit, in the digits that it has. @param {{unit: string}} axis @param {unknown} value */
export function valued(axis, value) {
  if (typeof value !== "number") return String(value);
  const { amount, unit } = measured(axis, value);
  return `${String(amount).replace(/^-/, "\u2212")}${unit ? `${NEXT}${unit}` : ""}`;
}

/** A mark's name as a sentence takes it: "Mobility, wall" holds a comma of its own. @param {string} name */
export function plain(name) {
  return name.replace(/, ([^,]+)$/, " ($1)");
}

/** @param {string} text */
export function capital(text) {
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** @param {string} text */
export function lower(text) {
  return text.charAt(0).toLowerCase() + text.slice(1);
}

/** A species' name with its charge raised, as Na⁺. @param {string} name */
export function ion(name) {
  return name.replace(/\d*[+-]+$/, (charge) =>
    Array.from(
      charge,
      (each) =>
        ({ "+": "\u207a", "-": "\u207b" })[each] ??
        "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079"[Number(each)],
    ).join(""),
  );
}
