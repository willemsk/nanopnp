// The maps of a state from the site's own files: one byte a value, read back by the scale that the index gives.
import { ASSETS } from "./assets.mjs";

/**
 * @typedef {import("./study.mjs").Explainer} Explainer
 * @typedef {import("./study.mjs").State} State
 * @typedef {import("./study.mjs").Scale} Scale
 * @typedef {{codes: Uint8Array, scale: Scale}} Held The bytes of one quantity, row by row from the lowest z.
 */

/** @type {Map<string, Promise<Uint8Array>>} */
const files = new Map();

/** @param {string} name */
function file(name) {
  let found = files.get(name);
  if (found === undefined) {
    found = load(name);
    files.set(name, found);
    // A file that did not come is asked for again the next time.
    found.catch(() => files.delete(name));
  }
  return found;
}

/** @param {string} name */
async function load(name) {
  const answer = await fetch(new URL(`maps/${name}`, ASSETS));
  if (!answer.ok) throw new Error(`The maps could not be loaded (${answer.status}).`);
  const bytes = new Uint8Array(await answer.arrayBuffer());
  // A server that names the compression itself has the browser undo it.
  if (bytes[0] !== 0x1f || bytes[1] !== 0x8b) return bytes;
  const plain = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
  return new Uint8Array(await new Response(plain).arrayBuffer());
}

/**
 * Every quantity of a solved state, by name; a file holds none for water at rest.
 * @param {Explainer} explainer @param {State} state @returns {Promise<Map<string, Held>>}
 */
export async function fields({ index }, state) {
  if (state.map === null) return new Map();
  const [number, place] = state.map;
  const { name, scales, states } = index.files[number];
  const size = index.grid.r_nm[1] * index.grid.z_nm[1];
  const bytes = await file(name);
  const names = Object.keys(scales);
  if (bytes.length !== names.length * states.length * size) throw new Error("The maps are not those of this page.");
  return new Map(
    names.map((each, at) => {
      const start = (at * states.length + place) * size;
      return [each, { codes: bytes.subarray(start, start + size), scale: scales[each] }];
    }),
  );
}

/** The value that a byte reads back, NaN where there is none. @param {number} code @param {Scale} scale */
export function value(code, { codes, lo, hi }) {
  if (code === 0) return Number.NaN;
  if (codes === "signed") {
    const share = (code - 128) / 127;
    return Math.sign(share) * share * share * hi;
  }
  const share = (code - 1) / 254;
  return codes === "log" ? lo * (hi / lo) ** share : lo + share * (hi - lo);
}

/** How far a value may be from the solver's: the step between a byte's value and the next. @param {number} code @param {Scale} scale */
export function step(code, scale) {
  const low = Math.max(code - 1, 1);
  const high = Math.min(code + 1, 255);
  return Math.abs(value(high, scale) - value(low, scale)) / (high - low);
}
