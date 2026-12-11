// The one channel to the server: the plugins' listing, their reads and writes, and the events of the
// writes. Every address is relative to the page, so the host works wherever the server mounts it.

import type { ArraysHead, Changed, Listing } from "../wire";
import type { Arrays, NamedArray, Parameters } from "../workbench-api";

const ARRAYS_MEDIA_TYPE = "application/vnd.nanopnp.arrays";

/** A read or a write the server refused, a 422 or a 404: the reason to show its user. */
export class Refused extends Error {
  constructor(readonly refusal: string) {
    super(refusal);
    this.name = "Refused";
  }
}

const address = (path: string): string => new URL(path, document.baseURI).href;

async function answer(response: Response): Promise<Response> {
  if (response.ok) return response;
  const body = (await response.json().catch(() => ({}))) as { refusal?: unknown; error?: unknown };
  if (typeof body.refusal === "string") throw new Refused(body.refusal);
  const words = typeof body.error === "string" ? body.error.trim().replace(/[.!?]+$/, "") : "";
  const said = words !== "" ? `: ${words}` : "";
  throw new Error(`The server failed with status ${response.status}${said}.`);
}

/** `name` is the plugin's own, or `<plugin>/<name>` for another's. */
function route(kind: "read" | "write", owner: string, name: string, parameters: Parameters = {}): string {
  const parts = name.split("/");
  if (parts.length > 2) throw new Error(`the ${kind} "${name}" is not <name> or <plugin>/<name>`);
  const [plugin, handler] = parts.length === 2 ? parts : [owner, name];
  const query = new URLSearchParams(Object.entries(parameters).map(([key, value]) => [key, String(value)]));
  const tail = query.size > 0 ? `?${query}` : "";
  return address(`api/${kind}/${encodeURIComponent(plugin)}/${encodeURIComponent(handler)}${tail}`);
}

const VIEWS = {
  float64: Float64Array,
  float32: Float32Array,
  int64: BigInt64Array,
  int32: Int32Array,
  uint32: Uint32Array,
  uint8: Uint8Array,
} as const;

/** Decode an arrays answer: a uint32 length, the JSON head, padding to 8 bytes, then the arrays. */
export function decodeArrays(body: ArrayBuffer): Arrays {
  const length = new DataView(body).getUint32(0, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(body, 4, length))) as ArraysHead;
  const start = Math.ceil((4 + length) / 8) * 8;
  const arrays: Record<string, NamedArray> = {};
  for (const { name, dtype, shape, offset } of head.arrays) {
    const View = VIEWS[dtype as NamedArray["dtype"]];
    if (!View) throw new Error(`the array ${name} has a dtype the page cannot read, ${dtype}`);
    const count = shape.reduce((a, b) => a * b, 1);
    arrays[name] = { name, dtype: dtype as NamedArray["dtype"], shape, values: new View(body, start + offset, count) };
  }
  return { head: head.head, arrays };
}

const topics = new Map<string, Set<() => void>>();
let events: EventSource | null = null;
let heard = 0;

function listen(): void {
  if (events) return;
  events = new EventSource(address("api/events"));
  events.addEventListener("changed", (event) => {
    const { topics: changed } = JSON.parse((event as MessageEvent<string>).data) as Changed;
    heard += 1;
    for (const topic of changed) {
      for (const listener of [...(topics.get(topic) ?? [])]) {
        try {
          listener();
        } catch (error) {
          console.error(`a listener of the topic ${topic} failed`, error);
        }
      }
    }
  });
}

export const server = {
  async listing(): Promise<Listing> {
    return (await (await answer(await fetch(address("api/plugins")))).json()) as Listing;
  },

  async read<T>(owner: string, name: string, parameters?: Parameters): Promise<T> {
    const response = await answer(await fetch(route("read", owner, name, parameters)));
    return ((await response.json()) as { value: T }).value;
  },

  async arrays(owner: string, name: string, parameters?: Parameters): Promise<Arrays> {
    const response = await answer(await fetch(route("read", owner, name, parameters)));
    const type = response.headers.get("content-type") ?? "";
    if (!type.startsWith(ARRAYS_MEDIA_TYPE)) throw new Error(`the read ${name} returned ${type}, not arrays`);
    return decodeArrays(await response.arrayBuffer());
  },

  async write<T>(owner: string, name: string, values: Record<string, unknown> = {}): Promise<T> {
    const response = await answer(
      await fetch(route("write", owner, name), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
      }),
    );
    return ((await response.json()) as { value: T }).value;
  },

  /** Listen for the topic of a write; returns the function that stops listening. */
  on(topic: string, listener: () => void): () => void {
    listen();
    const listeners = topics.get(topic) ?? new Set<() => void>();
    topics.set(topic, listeners);
    listeners.add(listener);
    return () => void topics.get(topic)?.delete(listener);
  },

  /** How many writes' topics the page has heard. */
  heard(): number {
    listen();
    return heard;
  },
};
