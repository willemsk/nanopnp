// The one channel to the server: the plugins' listing, their reads and writes, and the events of the
// writes. Every address is relative to the page, so the host works wherever the server mounts it.

import type { ArraysHead, Boot, Built, Changed, Listing, Streamed } from "../wire";
import type { Arrays, NamedArray, Parameters, Sending } from "../workbench-api";

const ARRAYS_MEDIA_TYPE = "application/vnd.nanopnp.arrays";
/** The header of a read that names the arrays the page holds, `app.py`'s `HELD_HEADER`. */
const HELD_HEADER = "X-Nanopnp-Held";

/** A read or a write the server refused, a 422 or a 404: the reason to show its user. */
export class Refused extends Error {
  constructor(readonly refusal: string) {
    super(refusal);
    this.name = "Refused";
  }
}

const address = (path: string): string => new URL(path, document.baseURI).href;

/** The header naming the browser tab a request comes from, by which the server holds what each tab shows. */
const TAB_HEADER = "X-Nanopnp-Tab";
/** Where the tab's id stands in its session storage, which a reload keeps and a new tab does not share. */
const TAB_KEY = "nanopnp/workbench/tab";

/**
 * The header naming the project this page laid out, by the mark the server gave it: a write names its project by the
 * folder too, where another may have been made since.
 */
const MADE_HEADER = "X-Nanopnp-Made";
/** What is sent of a project that the server only opened. */
const UNMADE = "none";
/** The mark sent with each write; undefined before the page has laid out a project, when none is sent. */
let made: string | undefined;

let tabId: string | null = null;

/** A fresh id: `crypto.randomUUID` where the page is a secure context, as the workbench's own address is. */
const freshId = (): string =>
  typeof crypto.randomUUID === "function"
    ? crypto.randomUUID()
    : Array.from(crypto.getRandomValues(new Uint8Array(16)), (byte) => byte.toString(16).padStart(2, "0")).join("");

/** This tab's id: made once, kept in its session storage, or for the page's life where the storage is closed. */
function tab(): string {
  if (tabId !== null) return tabId;
  try {
    tabId = window.sessionStorage.getItem(TAB_KEY);
    if (tabId === null) {
      tabId = freshId();
      window.sessionStorage.setItem(TAB_KEY, tabId);
    }
  } catch {
    tabId ??= freshId();
  }
  return tabId;
}

/** Fetch with this tab's id. */
const sent = (url: string, init: RequestInit = {}): Promise<Response> =>
  fetch(url, { ...init, headers: { ...(init.headers as Record<string, string> | undefined), [TAB_HEADER]: tab() } });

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

/**
 * Decode an arrays answer: a uint32 length, the JSON head, padding to 8 bytes, then the arrays. An array sent with no
 * bytes takes the values of `held`'s array of its key, the same object: that of its own name where several hold equal
 * bytes, so that an array unchanged is known by its identity.
 */
export function decodeArrays(body: ArrayBuffer, held?: Arrays): Arrays {
  const length = new DataView(body).getUint32(0, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(body, 4, length))) as ArraysHead;
  const start = Math.ceil((4 + length) / 8) * 8;
  const kept = new Map(Object.values(held?.arrays ?? {}).map((each) => [each.key, each.values]));
  const arrays: Record<string, NamedArray> = {};
  for (const { name, dtype, shape, key, offset } of head.arrays) {
    const View = VIEWS[dtype as NamedArray["dtype"]];
    if (!View) throw new Error(`the array ${name} has a dtype the page cannot read, ${dtype}`);
    const count = shape.reduce((a, b) => a * b, 1);
    const own = held?.arrays[name];
    const left = own?.key === key ? own.values : kept.get(key);
    const values = offset === null ? left : new View(body, start + offset, count);
    if (!values) throw new Error("The read left out an array the page does not hold.");
    arrays[name] = { name, dtype: dtype as NamedArray["dtype"], shape, key, values };
  }
  return { head: head.head, arrays };
}

const topics = new Map<string, Set<() => void>>();
const channels = new Map<string, Set<(data: unknown) => void>>();
const lostHeard = new Set<(lost: boolean) => void>();
const restartHeard = new Set<() => void>();
const builtHeard = new Set<(built: string[]) => void>();
let events: EventSource | null = null;
/** The server's boot the stream named first, or since its last restart; null until the stream names one. */
let boot: string | null = null;
/** How many rebuilds of the front end the stream named at its last opening; null until it names them. */
let builds: number | null = null;
let heard = 0;
/** Whether the stream failed and has not opened since. */
let lost = false;
/** The requests in flight through this client, which the tests' hook reads (RUL-8.30-1). */
let inFlight = 0;

/** Run one request, counted in flight until it settles. */
async function counted<T>(request: () => Promise<T>): Promise<T> {
  inFlight += 1;
  try {
    return await request();
  } finally {
    inFlight -= 1;
  }
}

/** How long a stream the browser closed waits before it is opened again, in milliseconds. */
const REOPEN_MS = 1000;

function run(topic: string): void {
  for (const listener of [...(topics.get(topic) ?? [])]) {
    try {
      listener();
    } catch (error) {
      console.error(`a listener of the topic ${topic} failed`, error);
    }
  }
}

function rebuilt(built: string[]): void {
  for (const listener of [...builtHeard]) {
    try {
      listener(built);
    } catch (error) {
      console.error("a listener of the front end's rebuild failed", error);
    }
  }
}

function say(now: boolean): void {
  if (now === lost) return;
  lost = now;
  for (const listener of [...lostHeard]) {
    try {
      listener(now);
    } catch (error) {
      console.error("a listener of the connection failed", error);
    }
  }
}

// The writes' events. A stream that ends is opened again by the browser after its `retry:` time; one the browser
// closes, refused by a status, is opened again here. While it is lost no topic is heard, so once it opens each
// topic's listeners run once and read again what changed meanwhile. Each stream names the server's boot first: a
// stream opened again on another boot says the server restarted, and what it held in memory alone, its queue, went.
// A `--dev` server's watch says each rebuild of the front end, whose files the page loaded at its start, and a stream
// opened again on another count of rebuilds says one the page missed meanwhile.
function listen(): void {
  if (events) return;
  const source = new EventSource(address("api/events"));
  events = source;
  source.addEventListener("open", () => {
    if (!lost) return;
    say(false);
    for (const topic of [...topics.keys()]) run(topic);
  });
  source.addEventListener("error", () => {
    say(true);
    if (source.readyState !== EventSource.CLOSED) return;
    source.close();
    window.setTimeout(() => {
      if (events !== source) return;
      events = null;
      listen();
    }, REOPEN_MS);
  });
  source.addEventListener("boot", (event) => {
    const { boot: now, builds: made } = JSON.parse((event as MessageEvent<string>).data) as Boot;
    const before = boot;
    const madeBefore = builds;
    boot = now;
    builds = made;
    if (before !== null && before !== now) {
      for (const listener of [...restartHeard]) {
        try {
          listener();
        } catch (error) {
          console.error("a listener of the server's restart failed", error);
        }
      }
    }
    if (madeBefore !== null && madeBefore !== made) rebuilt([]);
  });
  source.addEventListener("built", (event) => {
    rebuilt((JSON.parse((event as MessageEvent<string>).data) as Built).built);
  });
  source.addEventListener("changed", (event) => {
    const { topics: changed } = JSON.parse((event as MessageEvent<string>).data) as Changed;
    heard += 1;
    for (const topic of changed) run(topic);
  });
  source.addEventListener("stream", (event) => {
    const { channel, data } = JSON.parse((event as MessageEvent<string>).data) as Streamed;
    for (const listener of [...(channels.get(channel) ?? [])]) {
      try {
        listener(data);
      } catch (error) {
        console.error(`a listener of the stream ${channel} failed`, error);
      }
    }
  });
}

export const server = {
  listing(): Promise<Listing> {
    return counted(async () => (await (await answer(await sent(address("api/plugins")))).json()) as Listing);
  },

  read<T>(owner: string, name: string, parameters?: Parameters): Promise<T> {
    return counted(async () => {
      const response = await answer(await sent(route("read", owner, name, parameters)));
      return ((await response.json()) as { value: T }).value;
    });
  },

  /** `held` is the answer the caller holds: the server leaves out each array it has. */
  arrays(owner: string, name: string, parameters?: Parameters, held?: Arrays): Promise<Arrays> {
    return counted(async () => {
      const keys = Object.values(held?.arrays ?? {}).map((each) => each.key);
      const headers: Record<string, string> = keys.length > 0 ? { [HELD_HEADER]: keys.join(",") } : {};
      const response = await answer(await sent(route("read", owner, name, parameters), { headers }));
      const type = response.headers.get("content-type") ?? "";
      if (!type.startsWith(ARRAYS_MEDIA_TYPE)) throw new Error(`the read ${name} returned ${type}, not arrays`);
      return decodeArrays(await response.arrayBuffer(), held);
    });
  },

  async write<T>(owner: string, name: string, values: Record<string, unknown> = {}): Promise<T> {
    return (await server.send<T>(owner, name, values)).value;
  },

  /** Call a write, and answer its value with the topics it changed, whose events follow. */
  send<T>(owner: string, name: string, values: Record<string, unknown> = {}): Promise<{ value: T; topics: string[] }> {
    return counted(async () => {
      const response = await answer(
        await sent(route("write", owner, name), {
          method: "POST",
          headers: { "Content-Type": "application/json", ...(made === undefined ? {} : { [MADE_HEADER]: made }) },
          body: JSON.stringify(values),
        }),
      );
      const body = (await response.json()) as { value: T; topics?: unknown };
      return { value: body.value, topics: Array.isArray(body.topics) ? body.topics.map(String) : [] };
    });
  },

  /**
   * Call a write with files of this computer: `values` and each file a part of one multipart body, the files sent as
   * they are, of any size. `progress` hears the share of the body sent, from 0 to 1; `signal` aborts the upload,
   * which then writes nothing and rejects with an `AbortError`. Answers as `send` does.
   */
  upload<T>(
    owner: string,
    name: string,
    values: Record<string, unknown>,
    files: Record<string, File>,
    sending: Sending = {},
  ): Promise<{ value: T; topics: string[] }> {
    const body = new FormData();
    body.append("values", JSON.stringify(values));
    for (const [part, file] of Object.entries(files)) body.append(part, file, file.name);
    inFlight += 1;
    return new Promise<{ value: T; topics: string[] }>((resolve, reject) => {
      const request = new XMLHttpRequest();
      const aborted = (): void => reject(new DOMException("The upload was cancelled.", "AbortError"));
      if (sending.signal?.aborted) {
        aborted();
        return;
      }
      request.open("POST", route("write", owner, name));
      request.setRequestHeader(TAB_HEADER, tab());
      if (made !== undefined) request.setRequestHeader(MADE_HEADER, made);
      request.responseType = "text";
      request.upload.onprogress = (event) => {
        if (event.lengthComputable && event.total > 0) sending.progress?.(event.loaded / event.total);
      };
      request.onabort = aborted;
      request.onerror = () => reject(new Error("The upload did not reach the workbench's server."));
      request.onload = () => {
        // The answer is read as `fetch`'s is, a refusal thrown as `Refused`.
        const response = new Response(request.responseText, {
          status: request.status,
          headers: { "Content-Type": "application/json" },
        });
        answer(response)
          .then((answered) => answered.json() as Promise<{ value: T; topics?: unknown }>)
          .then(
            (read) => resolve({ value: read.value, topics: Array.isArray(read.topics) ? read.topics.map(String) : [] }),
            reject,
          );
      };
      sending.signal?.addEventListener("abort", () => request.abort(), { once: true });
      request.send(body);
    }).finally(() => {
      inFlight -= 1;
    });
  },

  /** Have each write from now on carry the mark of the project this page laid out, null where the server made none. */
  laidOut(mark: string | null): void {
    made = mark ?? UNMADE;
  },

  /** Listen for the topic of a write; returns the function that stops listening. */
  on(topic: string, listener: () => void): () => void {
    listen();
    const listeners = topics.get(topic) ?? new Set<() => void>();
    topics.set(topic, listeners);
    listeners.add(listener);
    return () => void topics.get(topic)?.delete(listener);
  },

  /**
   * Listen for a plugin's stream messages on `channel`, `<plugin>:<name>`, each its data; returns the function that
   * stops listening. A message sent while the stream was lost is not sent again.
   */
  stream(channel: string, listener: (data: unknown) => void): () => void {
    listen();
    const listeners = channels.get(channel) ?? new Set<(data: unknown) => void>();
    channels.set(channel, listeners);
    listeners.add(listener);
    return () => void channels.get(channel)?.delete(listener);
  },

  /** Listen for the stream of the writes' events lost, with true, and opened again, with false. */
  onLost(listener: (lost: boolean) => void): () => void {
    lostHeard.add(listener);
    return () => void lostHeard.delete(listener);
  },

  /** Listen for the server restarted, heard once the stream opens again on another boot. */
  onRestart(listener: () => void): () => void {
    restartHeard.add(listener);
    return () => void restartHeard.delete(listener);
  },

  /** Listen for the front end built again, which a `--dev` server's watch says with the parts it built. */
  onBuilt(listener: (built: string[]) => void): () => void {
    builtHeard.add(listener);
    return () => void builtHeard.delete(listener);
  },

  /** How many writes' topics the page has heard. */
  heard(): number {
    listen();
    return heard;
  },

  /** How many requests through this client have not settled. */
  pending(): number {
    return inFlight;
  },
};
