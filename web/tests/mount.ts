// `mountView`: one shared view drawn over recorded answers and a stand-in for the plugin interface, with nothing of the
// frame. A view registered by the plugin `views` is mounted as the host mounts it, in a panel of the page's own style.

import { onTestFinished } from "vitest";
import "../src/host.css";
import "../src/frame/frame.css";
import "../plugins/views/views.css";
import "../plugins/views/map/map.css";
import "../plugins/views/plot/plot.css";
import views from "../plugins/views/index";
import { typeset } from "../src/frame/Math";
import { loadFonts } from "../src/platform/fonts";
import { decodeArrays } from "../src/platform/server";
import type { Arrays, Command, ViewContext, ViewHandle, ViewKind, WorkbenchApi } from "../src/workbench-api";
import { type Answers, answered, encoded, keyOf, Unanswered, unadmitted, type Write } from "./answers";
import { frames, lettered, linked } from "./browser";

export interface Mounted {
  /** The view's panel, `.np-View`; the view's own content stands in it. */
  element: HTMLElement;
  handle: ViewHandle;
  /** How often the view said it had drawn. */
  drawn(): number;
  /** Why the view's last read was refused, as its panel says it; null where it was answered. */
  refusal(): string | null;
  /** The writes sent, in their order. */
  writes: Write[];
  /** The reads sent, by key, in their order. */
  asked: string[];
  /** The arrays each read of arrays left out, in the reads' order: those the view said it holds, by name. */
  leftOut: string[][];
  /** Run the listeners of `topics`, as a write that names them does: the view reads again. */
  changed(...topics: string[]): void;
  /** Run a command the plugin registered, refused where it does not apply now. */
  execute(id: string): unknown;
  /** The commands the plugin registered, by id. */
  commands: ReadonlyMap<string, Command>;
  /** The commands the view asked the workbench to run, each with its arguments. */
  executed: { id: string; args?: Record<string, unknown> }[];
  /** The notices the view gave. */
  notices: string[];
  /** Close the view for good, as its tab's cross does, before the test ends. */
  close(): void;
}

const PLUGIN = "views";
let mounted = 0;

// The page's own head: its base, so that a relative address is one of the built page's, its fonts and the design's
// tokens. As the page's start does, each family is loaded before a view draws, which a canvas's text needs.
let dressed: Promise<void> | null = null;
function dress(): Promise<void> {
  dressed ??= (async () => {
    const base = document.createElement("base");
    base.href = "/";
    document.head.prepend(base);
    await Promise.all([linked("/fonts.css", base.nextSibling), linked("/tokens.css", base.nextSibling)]);
    await loadFonts();
  })();
  return dressed;
}

const full = (name: string): string => (name.includes("/") ? name : `${PLUGIN}/${name}`);

/**
 * Mount the view `kind` on `subject` in a panel of `size`, over `answers`, and wait for its first draw, with the fonts of
 * its texts, or its refusal.
 * The view is disposed after the test, which fails there where the view asked a read with no answer or sent a write that
 * the server would refuse.
 */
export async function mountView(
  kind: string,
  subject: Record<string, string>,
  answers: Answers,
  size: [number, number] = [960, 640],
): Promise<Mounted> {
  await dress();
  mounted += 1;
  // An id of its own: a view keeps some of what the user set by its id for as long as the page stands.
  const context: ViewContext = { id: `${kind}#${mounted}`, kind, subject };
  const element = document.createElement("div");
  element.className = "np-View";
  element.dataset.viewId = context.id;
  element.dataset.viewKind = kind;
  Object.assign(element.style, { position: "relative", width: `${size[0]}px`, height: `${size[1]}px` });
  const content = document.createElement("div");
  content.className = "np-ViewContent";
  element.append(content);
  document.body.append(element);

  const kinds = new Map<string, ViewKind>();
  const commands = new Map<string, Command>();
  const kept = new Map<string, unknown>();
  const shared = new Map<string, unknown>();
  const topics = new Map<string, Set<() => void>>();
  const states = new Map<string, Set<() => void>>();
  const heardOnBus = new Map<string, Set<(value: unknown) => void>>();
  const writes: Write[] = [];
  const asked: string[] = [];
  const leftOut: string[][] = [];
  const executed: Mounted["executed"] = [];
  const notices: string[] = [];
  const unanswered: string[] = [];
  const refused: string[] = [];
  let writing = 0;
  let heard = 0;
  let draws = 0;
  let refusal: string | null = null;
  let settle: () => void = () => undefined;
  const settled = new Promise<void>((done) => {
    settle = done;
  });

  const listen = <T>(held: Map<string, Set<T>>, topic: string, listener: T): (() => void) => {
    const each = held.get(topic) ?? new Set<T>();
    held.set(topic, each.add(listener));
    return () => void each.delete(listener);
  };
  const run = (held: Map<string, Set<() => void>>, topic: string): void => {
    for (const listener of [...(held.get(topic) ?? [])]) listener();
  };
  const read = async (name: string, parameters: Record<string, unknown> = {}): Promise<unknown> => {
    const key = keyOf(full(name), parameters);
    asked.push(key);
    try {
      return await answered(answers, full(name), key, parameters);
    } catch (error) {
      if (error instanceof Unanswered) unanswered.push(key);
      throw error;
    }
  };

  const dark = matchMedia("(prefers-color-scheme: dark)");
  const themed = (): void => run(states, "theme");
  dark.addEventListener("change", themed);

  const absent = (what: string) => (): never => {
    throw new Error(`mountView stands in for no ${what}: use openPage`);
  };
  const workbench: WorkbenchApi = {
    version: 0,
    plugin: { name: PLUGIN, asset: (path) => new URL(path, new URL(`/plugins/${PLUGIN}/`, location.origin)).href },
    plugins: () => [],
    server: {
      read: <T>(name: string, parameters?: Record<string, unknown>) => read(name, parameters) as Promise<T>,
      arrays: async (name, parameters, held) => {
        const keys = Object.values(held?.arrays ?? {}).map((each) => each.key);
        const sent = encoded((await read(name, parameters)) as Arrays, new Set(keys));
        leftOut.push(sent.leftOut);
        return decodeArrays(sent.body.buffer, held);
      },
      write: async <T>(name: string, values: Record<string, unknown> = {}) => {
        const sent = { name: full(name), values: structuredClone(values), files: {} };
        writes.push(sent);
        const wrong = unadmitted(sent);
        if (wrong !== null) {
          refused.push(wrong);
          throw new Error(`The server takes no such write: ${wrong}`);
        }
        const key = `write/${full(name)}`;
        writing += 1;
        try {
          return (key in answers ? await answered(answers, key, key, values) : null) as T;
        } finally {
          writing -= 1;
        }
      },
      upload: absent("upload"),
      on: (topic, listener) => listen(topics, topic, listener),
      heard: () => heard,
      stream: absent("stream"),
    },
    views: {
      register: (each) => void kinds.set(each.kind, each),
      open: absent("other view"),
      active: () => context,
      changed: () => undefined,
      refused(_id, reason) {
        refusal = reason;
        if (reason !== null) settle();
      },
      retitle: () => undefined,
    },
    commands: {
      register: (command) => void commands.set(command.id, command),
      async execute(id, args) {
        executed.push({ id, ...(args && { args }) });
        return undefined;
      },
      list: () => [...commands.values()].map(({ id, label, keys }) => ({ id, label, keys: keys ?? [] })),
    },
    state: {
      get: (key) => structuredClone(kept.get(key)),
      set(key, value) {
        kept.set(key, structuredClone(value));
        run(states, "state");
      },
      shared: {
        get: (key) => structuredClone(shared.get(key)),
        set(key, value) {
          shared.set(key, structuredClone(value));
          run(states, "state");
        },
      },
      theme: () => (dark.matches ? "dark" : "light"),
      selection: () => null,
      select: () => undefined,
      on: (event, listener) => listen(states, event, listener),
    },
    tools: { register: absent("tool") },
    trees: { register: absent("tree") },
    bottom: { register: absent("bottom panel") },
    bus: {
      publish(topic, value) {
        for (const listener of [...(heardOnBus.get(topic) ?? [])]) listener(value);
      },
      on: (topic, listener) => listen(heardOnBus, topic, listener),
    },
    settings: { get: () => undefined, on: () => () => undefined },
    notify: (text) => void notices.push(text),
    term: absent("glossary"),
    drawn() {
      draws += 1;
      settle();
    },
    math: typeset,
    picture: absent("window"),
  };

  // A plugin's file the view fetches itself, as a molecule's structure, is the recorded one where one stands.
  const { fetch } = window;
  window.fetch = async (input, init) => {
    const address = new URL(input instanceof Request ? input.url : String(input), document.baseURI);
    const name = address.pathname.replace(/^\/(api\/read\/)?/, "");
    const key = keyOf(name, Object.fromEntries(address.searchParams));
    if (!(key in answers) && typeof answers[name] !== "function") return fetch.call(window, input, init);
    asked.push(key);
    const value = await answered(answers, name, key, Object.fromEntries(address.searchParams));
    return value instanceof Blob ? new Response(value) : Response.json(value);
  };

  let handle: ViewHandle | null = null;
  const close = (): void => {
    handle?.dispose();
    handle = null;
  };
  onTestFinished(async () => {
    // A view may send its next write once the last is answered: the test's last step is checked with all it sends.
    do await frames(1);
    while (writing > 0);
    close();
    element.remove();
    dark.removeEventListener("change", themed);
    window.fetch = fetch;
    if (refused.length > 0) throw new Error(`The view sent what its server would refuse: ${refused.join("; ")}`);
    if (unanswered.length > 0)
      throw new Error(`The view asked for what no answer stands for: ${unanswered.join(", ")}`);
  });

  await views.activate(workbench);
  const found = kinds.get(kind);
  if (found === undefined) throw new Error(`the plugin ${PLUGIN} registers no view ${kind}`);
  handle = await found.mount(content, context);
  await settled;
  await lettered();
  return {
    element,
    handle,
    drawn: () => draws,
    refusal: () => refusal,
    writes,
    asked,
    leftOut,
    changed(...named) {
      heard += 1;
      for (const topic of named) run(topics, topic);
    },
    execute(id) {
      const command = commands.get(id);
      if (command === undefined) throw new Error(`no command ${id} is registered`);
      if (command.enabled?.() === false) throw new Error(`the command ${id} does not apply now`);
      return command.run();
    },
    commands,
    executed,
    notices,
    close,
  };
}
