// `openPage`: the whole page of the workbench, started once in a test file over one folder's recorded answers, with
// stand-ins for what it asks of a server; and `fresh()`, which takes it back to that start before each test. The
// frame's modules hold one page's state each, so a file opens one page, and the test files share none.

import { expect, onTestFinished, vi } from "vitest";
import { page as window_ } from "vitest/browser";
import type { FrameState } from "../src/frame/store";
import type { Arrays } from "../src/workbench-api";
import { type Answers, answered, answersOf, indexOf, keyOf, Unanswered, unadmitted, type Write } from "./answers";
import { frames, lettered } from "./browser";
import { PATIENCE_MS } from "./patience";

export interface OpenPage {
  /** The answers the page draws from: a test changes one, then calls `changed`. */
  answers: Answers;
  /** The writes the page sent since `fresh`, in their order, its saves of its own layout left out. */
  writes: Write[];
  /** The reads the page sent since `fresh`, by key, in their order. */
  asked: string[];
  /** What the page wrote to the console as an error since `fresh`. */
  errors: string[];
  /** Send `topics` as a write's event names them: the page reads again what listens on each. */
  changed(...topics: string[]): void;
  /** Send `data` on a plugin's stream channel, `<plugin>:<name>`. */
  streamed(channel: string, data: unknown): void;
  /** Run a command of the page, as the palette does, once the page is quiet: a read may bring what the command needs. */
  execute(command: string, parameters?: Record<string, unknown>): Promise<unknown>;
  /** The page's state, as its test hook gives it. */
  state(): Record<string, unknown>;
  /** What a view draws, as its probe gives it, and one of its measures too costly for the probe. */
  probe(view: string): Record<string, unknown> | undefined;
  measure(view: string, name: string): unknown;
  /**
   * Wait until the page has had no request in flight, no save waiting on its timer and no font to come for two frames:
   * what was answered last is then drawn, and has asked for what it needs.
   */
  quiet(): Promise<void>;
  /** Take the page back to its start, in `beforeEach`; it fails the test where the page's state is not the start's. */
  fresh(): Promise<void>;
}

/** The page's own test hook, `window.__nanopnp`. */
interface Hook {
  error: string | null;
  execute(id: string, args?: Record<string, unknown>): Promise<unknown>;
  probe(id: string): Record<string, unknown> | undefined;
  measure(id: string, name: string): unknown;
  state(): Record<string, unknown>;
}

const hookOf = (): Hook => (window as unknown as { __nanopnp: Hook }).__nanopnp;
/** The requests the page has in flight, and one while a save waits on its timer. */
export const pending = (): number => Number(hookOf().state().pending);

const WIDTH = 1440;
const HEIGHT = 900;
const ARRAYS_MEDIA_TYPE = "application/vnd.nanopnp.arrays";
/** Where the page keeps the tab's own values, `src/platform/state.ts`. */
const KEPT = "nanopnp/workbench/v0";
/** What `state()` counts or measures of the page's life, which no start gives back. */
const LIFE = new Set(["mounts", "revs", "notices", "probes", "boxes", "pending"]);

/** An arrays answer as the server sends it: `src/platform/server.ts:decodeArrays` reads it. */
function encoded({ head, arrays }: Arrays): Uint8Array<ArrayBuffer> {
  const padded = (length: number): number => Math.ceil(length / 8) * 8;
  let offset = 0;
  const described = Object.values(arrays).map(({ name, dtype, shape, values }) => {
    const at = offset;
    offset += padded(values.byteLength);
    return { name, dtype, shape, offset: at };
  });
  const text = new TextEncoder().encode(JSON.stringify({ head, arrays: described }));
  const start = padded(4 + text.length);
  const body = new Uint8Array(start + offset);
  new DataView(body.buffer).setUint32(0, text.length, true);
  body.set(text, 4);
  Object.values(arrays).forEach(({ values }, at) => {
    body.set(new Uint8Array(values.buffer, values.byteOffset, values.byteLength), start + described[at].offset);
  });
  return body;
}

const isArrays = (value: unknown): value is Arrays =>
  typeof value === "object" &&
  value !== null &&
  "head" in value &&
  "arrays" in value &&
  Object.values(value.arrays as object).every((each) => ArrayBuffer.isView((each as { values?: unknown }).values));

const refusal = (error: unknown): string | null => {
  const said = (error as { refusal?: unknown } | null)?.refusal;
  return typeof said === "string" ? said : null;
};

/** The page's one stream of events, whose `open` and `boot` follow its making, as the server sends them. */
class Stream extends EventTarget {
  static readonly CONNECTING = 0;
  static readonly OPEN = 1;
  static readonly CLOSED = 2;
  static current: Stream | null = null;
  readyState = Stream.CONNECTING;

  constructor(readonly url: string) {
    super();
    Stream.current = this;
    queueMicrotask(() => {
      this.readyState = Stream.OPEN;
      this.dispatchEvent(new Event("open"));
      this.say("boot", { boot: "recorded", builds: 0 });
    });
  }

  say(event: string, data: unknown): void {
    this.dispatchEvent(new MessageEvent(event, { data: JSON.stringify(data) }));
  }

  close(): void {
    this.readyState = Stream.CLOSED;
  }
}

/**
 * The browser's own request, but for an address of the workbench's API, which `send` answers as a write: the page sends
 * its uploads this way, and Mol* reads a molecule's files so.
 */
const uploads = (send: (name: string, body: FormData) => Promise<Response>): typeof XMLHttpRequest =>
  class extends window.XMLHttpRequest {
    private write: string | null = null;
    private answer: { status: number; text: string } | null = null;
    private aborted = false;

    override get status(): number {
      return this.write === null ? super.status : (this.answer?.status ?? 0);
    }

    override get responseText(): string {
      return this.write === null ? super.responseText : (this.answer?.text ?? "");
    }

    override open(method: string, address: string | URL, ...rest: unknown[]): void {
      const path = decodeURIComponent(new URL(address, document.baseURI).pathname);
      this.write = path.startsWith("/api/write/") ? path.slice("/api/write/".length) : null;
      if (this.write === null) (super.open as (...all: unknown[]) => void)(method, address, ...rest);
    }

    override setRequestHeader(name: string, value: string): void {
      if (this.write === null) super.setRequestHeader(name, value);
    }

    override send(body?: Document | XMLHttpRequestBodyInit | null): void {
      if (this.write === null) {
        super.send(body);
        return;
      }
      this.upload.dispatchEvent(new ProgressEvent("progress", { lengthComputable: true, loaded: 1, total: 1 }));
      send(this.write, body as FormData)
        .then(async (response) => {
          const text = await response.text();
          if (this.aborted) return;
          this.answer = { status: response.status, text };
          this.dispatchEvent(new ProgressEvent("load"));
        })
        .catch(() => this.dispatchEvent(new ProgressEvent("error")));
    }

    override abort(): void {
      if (this.write === null) {
        super.abort();
        return;
      }
      this.aborted = true;
      this.dispatchEvent(new ProgressEvent("abort"));
    }
  };

/**
 * Start the page over the recorded answers of `folder`, once, in a file's `beforeAll`. `change` alters the answers the
 * page starts on, which only what it reads once needs; `fresh` gives the same ones back.
 */
export async function openPage(folder: string, change?: (answers: Answers) => void): Promise<OpenPage> {
  // The files a worker runs share the tab's storage: the page opens on no place that an earlier file left.
  window.sessionStorage.clear();
  await window_.viewport(WIDTH, HEIGHT);

  const answers: Answers = {};
  const writes: Write[] = [];
  const asked: string[] = [];
  const errors: string[] = [];
  const unanswered: string[] = [];
  const refused: string[] = [];
  const { plugin } = await indexOf(folder);
  const given = async (): Promise<void> => {
    const found = await answersOf(folder);
    for (const key of Object.keys(answers)) delete answers[key];
    Object.assign(answers, found);
    change?.(answers);
  };
  await given();

  // The page's own plugins are their sources; a fixture plugin's front end is the recorded one.
  let front: string | null = null;
  const listing = (value: unknown): unknown => {
    const listed = value as { plugins: { name: string; base: string; module: string; styles: string[] }[] };
    for (const each of listed.plugins) {
      if (each.name === plugin) {
        const source = answers[`plugins/${each.name}/${each.module}`];
        if (source instanceof Blob) {
          front ??= URL.createObjectURL(source);
          each.module = front;
        }
      } else {
        each.base = `/plugins/${each.name}/`;
        each.module = "index.ts";
      }
    }
    return listed;
  };

  const answer = async (name: string, key: string, values: Record<string, unknown>): Promise<unknown> => {
    // The log is read from the last line the page holds, its first read recorded.
    if (name === "frame/log" && !(key in answers)) {
      const whole = (await answered(answers, name, "frame/log?after=0", { after: 0 })) as {
        lines: { number: number }[];
      };
      return { ...whole, lines: whole.lines.filter((line) => line.number >= Number(values.after)) };
    }
    return answered(answers, name, key, values);
  };
  const responded = async (key: string, work: () => Promise<unknown>, wrapped: boolean): Promise<Response> => {
    try {
      const value = await work();
      if (value instanceof Blob) return new Response(value);
      if (isArrays(value)) return new Response(encoded(value), { headers: { "Content-Type": ARRAYS_MEDIA_TYPE } });
      return Response.json(wrapped ? { value, topics: [] } : value);
    } catch (error) {
      if (error instanceof Unanswered) unanswered.push(key);
      const said = refusal(error);
      if (said === null && !(error instanceof Unanswered)) throw error;
      return Response.json({ refusal: said ?? String(error) }, { status: 422 });
    }
  };
  const written = (name: string, values: Record<string, unknown>, files: Record<string, File>): Promise<Response> => {
    if (name !== "frame/workspace") writes.push({ name, values, files });
    const wrong = unadmitted({ name, values, files });
    if (wrong !== null) {
      refused.push(wrong);
      return Promise.resolve(Response.json({ refusal: `The server takes no such write: ${wrong}` }, { status: 422 }));
    }
    const key = `write/${name}`;
    return responded(key, async () => (key in answers ? answered(answers, key, key, values) : null), true);
  };

  const { fetch } = window;
  window.fetch = async (input, init) => {
    const address = new URL(input instanceof Request ? input.url : String(input), document.baseURI);
    const path = decodeURIComponent(address.pathname).slice(1);
    const query = Object.fromEntries(address.searchParams);
    if (path.startsWith("api/write/"))
      return written(path.slice("api/write/".length), JSON.parse(String(init?.body ?? "{}")), {});
    if (path === "api/plugins")
      return responded(path, async () => listing(await answered(answers, path, path, {})), false);
    if (path.startsWith("api/read/")) {
      const name = path.slice("api/read/".length);
      const key = keyOf(name, query);
      asked.push(key);
      return responded(key, () => answer(name, key, query), true);
    }
    if (path in answers) return responded(path, () => answered(answers, path, path, query), false);
    return fetch.call(window, input, init);
  };
  window.EventSource = Stream as unknown as typeof EventSource;
  window.XMLHttpRequest = uploads((name, body) => {
    const parts = [...body.entries()].filter((part): part is [string, File] => part[1] instanceof File);
    return written(name, JSON.parse(String(body.get("values"))), Object.fromEntries(parts));
  });
  const { error: complain } = console;
  console.error = (...said: unknown[]): void => {
    errors.push(said.map(String).join(" "));
    complain.apply(console, said);
  };

  // The built page's head and body, `index.html`.
  const base = document.createElement("base");
  base.href = "/";
  const tokens = document.createElement("link");
  tokens.rel = "stylesheet";
  tokens.href = "/tokens.css";
  document.head.prepend(base, tokens);
  const root = document.createElement("div");
  root.id = "workbench";
  document.body.append(root);

  await import("../src/main");
  const hook = hookOf();
  const patience = { timeout: PATIENCE_MS, interval: 20 };
  await vi.waitFor(() => expect(["true", "failed"]).toContain(document.body.dataset.ready), patience);
  if (document.body.dataset.ready !== "true") throw new Error(`the page did not start: ${hook.error}`);

  // The page's own modules, which hold its state: imported after it, as each reads the tab's storage at its import.
  const [{ store }, { workspace }, { state }, { notices }, { server }] = await Promise.all([
    import("../src/frame/store"),
    import("../src/platform/workspace"),
    import("../src/platform/state"),
    import("../src/platform/notices"),
    import("../src/platform/server"),
  ]);
  const answeredAll = (): Promise<void> =>
    vi.waitFor(() => expect(server.pending()).toBe(0), { timeout: PATIENCE_MS, interval: 10 });
  const quiet = async (): Promise<void> => {
    const until = Date.now() + PATIENCE_MS;
    for (let idle = 0; idle < 2; ) {
      await frames(1);
      await lettered();
      const waiting = pending();
      idle = waiting === 0 ? idle + 1 : 0;
      if (idle === 0 && Date.now() >= until) throw new Error(`the page still waits on ${waiting} requests`);
    }
  };
  const lasting = (): Record<string, unknown> =>
    JSON.parse(JSON.stringify(Object.fromEntries(Object.entries(hook.state()).filter(([name]) => !LIFE.has(name)))));
  const kept = (): Record<string, Record<string, unknown>> =>
    JSON.parse(window.sessionStorage.getItem(KEPT) ?? "{}").plugins ?? {};

  await quiet();
  const start = {
    store: { ...store.get() } as FrameState,
    dock: structuredClone(workspace.save()),
    selection: state.selection(),
    kept: kept(),
    state: lasting(),
  };

  const fail = (): void => {
    const wrong = new Set(refused.splice(0));
    if (wrong.size > 0) throw new Error(`The page sent what its server would refuse: ${[...wrong].join("; ")}`);
    if (unanswered.length > 0)
      throw new Error(`The page asked for what no answer stands for: ${[...new Set(unanswered)].join(", ")}`);
  };
  fail();

  return {
    answers,
    writes,
    asked,
    errors,
    changed: (...topics) => Stream.current?.say("changed", { topics }),
    streamed: (channel, data) => Stream.current?.say("stream", { channel, data }),
    async execute(command, parameters) {
      await quiet();
      return hook.execute(command, parameters);
    },
    state: () => hook.state(),
    probe: (view) => hook.probe(view),
    measure: (view, name) => hook.measure(view, name),
    quiet,
    async fresh() {
      // A read the test's last step brings is asked before the check, however slow the computer.
      onTestFinished(async () => {
        await quiet();
        fail();
      });
      await window_.viewport(WIDTH, HEIGHT);
      (document.activeElement as HTMLElement | null)?.blur();
      await given();
      await answeredAll();
      for (const { id } of notices.list()) notices.withdraw(id);
      for (const [owner, values] of Object.entries(kept())) {
        for (const name of Object.keys(values)) state.set(owner, name, start.kept[owner]?.[name]);
      }
      for (const [owner, values] of Object.entries(start.kept)) {
        for (const [name, value] of Object.entries(values)) state.set(owner, name, value);
      }
      workspace.keepingSelection(() => {
        workspace.closeAll();
        store.set({ ...start.store });
        workspace.restore(structuredClone(start.dock), start.store.suite);
      });
      state.select(start.selection);
      // *Back*'s trail hears the move once it is done, and is set back after it.
      await frames(2);
      const { trail, shown, study, tool } = start.store;
      store.set({ trail, shown, study, tool });
      await answeredAll();
      // A place, a suite or a fold a test left behind is named here, where it happens, not in a later test.
      await vi.waitFor(() => expect(lasting()).toEqual(start.state), { timeout: PATIENCE_MS, interval: 20 });
      await quiet();
      writes.length = 0;
      asked.length = 0;
      errors.length = 0;
      unanswered.length = 0;
      // A write the way back to the start sent is checked too.
      fail();
    },
  };
}
