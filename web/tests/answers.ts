// The recorded answers a component test draws from: `answers/<suite>/<state>/`, each named by its read in the folder's
// `index.json` (tests/gui/gui_answers.py records them, tests/tier1/gui/test_gui_answers.py holds them to the server's).

import { decodeArrays } from "../src/platform/server";
import type { Arrays, Parameters } from "../src/workbench-api";
import takes from "./writes.json";

/**
 * A folder's answers by read: `<plugin>/<name>` with its query sorted by name, `api/plugins`, or a file under
 * `plugins/` as a `Blob`. A test changes one by setting it. A value may be a function of the query, which answers
 * every query of its read where it stands under the bare name; either may give a promise, so that a test holds an
 * answer back, and a function may throw `{ refusal }`, as the server refuses. `write/<plugin>/<name>` answers a write.
 */
export type Answers = Record<string, unknown | ((parameters: Record<string, unknown>) => unknown)>;

/** A write sent: its values, and each file sent with it by its part, the name and the bytes in the `File`. */
export interface Write {
  name: string;
  values: Record<string, unknown>;
  files: Record<string, File>;
}

/**
 * Why the server would refuse a write, or null: `writes.json` holds the arguments of each that the workbench or a
 * fixture plugin registers, recorded from its handlers by `uv run just web-answers writes`. No test lets another
 * through: a new fixture plugin is named in `SITES` of tests/gui/gui_answers.py, and recorded.
 */
export function unadmitted({ name, values, files }: Write): string | null {
  const taken = (takes as Record<string, { required: string[]; optional: string[]; others: boolean }>)[name];
  if (taken === undefined) return `${name}, a write that no plugin registers`;
  // A value left undefined is left out of the body sent.
  const sent = [...Object.keys(values).filter((each) => values[each] !== undefined), ...Object.keys(files)];
  const known = [...taken.required, ...taken.optional];
  // The server hands each handler its `context` itself, so that not even one that takes others takes a value so named.
  const admits = (each: string): boolean => known.includes(each) || (taken.others && each !== "context");
  const wrong = [
    ...sent.filter((each) => !admits(each)).map((each) => `with ${each}, which it does not take`),
    ...taken.required.filter((each) => !sent.includes(each)).map((each) => `without ${each}, which it needs`),
  ];
  return wrong.length === 0 ? null : `${name} ${wrong.join(", and ")}`;
}

interface Entry {
  file?: string;
  like?: string;
  type: "json" | "arrays" | "file";
  media?: string;
}

interface Index {
  plugin: string | null;
  answers: Record<string, Entry>;
}

// The browser's own, kept before any test's page replaces it.
const load = window.fetch.bind(window);
const read = new Map<string, Promise<Response>>();

function file(path: string): Promise<Response> {
  const found =
    read.get(path) ??
    load(`/tests/answers/${path}`).then((response) => {
      if (!response.ok) throw new Error(`no recorded answer stands at web/tests/answers/${path}`);
      return response;
    });
  read.set(path, found);
  // Each caller reads a body of its own.
  return found.then((response) => response.clone());
}

/** The index of `folder`. */
export async function indexOf(folder: string): Promise<Index> {
  return (await (await file(`${folder}/index.json`)).json()) as Index;
}

async function answer(folder: string, entry: Entry): Promise<unknown> {
  if (entry.like !== undefined) {
    const [other, ...key] = entry.like.split(":");
    return answer(other, (await indexOf(other)).answers[key.join(":")]);
  }
  const response = await file(`${folder}/${entry.file}`);
  if (entry.type === "json") return response.json();
  if (entry.type === "arrays") return decodeArrays(await response.arrayBuffer());
  return new Blob([await response.arrayBuffer()], { type: entry.media });
}

/** The recorded answers of `folder`, each a copy of the caller's own. */
export async function answersOf(folder: string): Promise<Answers> {
  const { answers } = await indexOf(folder);
  const found = await Promise.all(
    Object.entries(answers).map(async ([key, entry]) => [key, await answer(folder, entry)] as const),
  );
  return Object.fromEntries(found);
}

/** The key of a read: its name, and its query sorted by name, as an index holds it. */
export function keyOf(name: string, parameters: Parameters | Record<string, unknown> = {}): string {
  const query = Object.entries(parameters).map(([key, value]) => `${key}=${String(value)}`);
  return query.length === 0 ? name : `${name}?${query.sort().join("&")}`;
}

/** A read no answer stands for: the test that asked it fails by its name. */
export class Unanswered extends Error {}

/** What `answers` holds for `key`, or for the bare `name` where a function stands there; a copy, or a throw. */
export async function answered(
  answers: Answers,
  name: string,
  key: string,
  parameters: Record<string, unknown>,
): Promise<unknown> {
  const held = key in answers ? answers[key] : typeof answers[name] === "function" ? answers[name] : undefined;
  if (held === undefined) throw new Unanswered(`no recorded answer stands for ${key}`);
  const value = await (typeof held === "function" ? held({ ...parameters }) : held);
  return value instanceof Blob ? value : structuredClone(value);
}

// A digest of an array as `interface.Arrays.encode` makes one: equal for equal dtypes, shapes and bytes.
function digest(dtype: string, shape: number[], bytes: Uint8Array): string {
  let [one, two] = [0x811c9dc5, 0x9dc5811c];
  const take = (byte: number): void => {
    one = Math.imul(one ^ byte, 0x01000193);
    two = Math.imul(two ^ byte, 0x5bd1e995) ^ (two >>> 13);
  };
  for (const letter of `${dtype} ${shape}`) take(letter.charCodeAt(0));
  bytes.forEach(take);
  return [one, two].map((each) => (each >>> 0).toString(16).padStart(8, "0")).join("");
}

/**
 * An arrays answer as the server sends it to a page that holds the arrays of `held`'s keys, and the names of those it
 * leaves out: `src/platform/server.ts:decodeArrays` reads it. Each key is made here anew, so that an array a test changed
 * is another.
 */
export function encoded(
  { head, arrays }: Arrays,
  held: ReadonlySet<string> = new Set(),
): { body: Uint8Array<ArrayBuffer>; leftOut: string[] } {
  const padded = (length: number): number => Math.ceil(length / 8) * 8;
  let offset = 0;
  const each = Object.values(arrays).map(({ name, dtype, shape, values }) => {
    const bytes = new Uint8Array(values.buffer, values.byteOffset, values.byteLength);
    const key = digest(dtype, shape, bytes);
    const at = held.has(key) ? null : offset;
    if (at !== null) offset += padded(bytes.length);
    return { bytes, described: { name, dtype, shape, key, offset: at } };
  });
  const text = new TextEncoder().encode(JSON.stringify({ head, arrays: each.map(({ described }) => described) }));
  const start = padded(4 + text.length);
  const body = new Uint8Array(start + offset);
  new DataView(body.buffer).setUint32(0, text.length, true);
  body.set(text, 4);
  for (const { bytes, described } of each) if (described.offset !== null) body.set(bytes, start + described.offset);
  return { body, leftOut: each.filter((one) => one.described.offset === null).map((one) => one.described.name) };
}

export type { Arrays };
