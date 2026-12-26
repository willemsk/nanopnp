// A view's source: the read its subject names, its other keys that read's parameters (D2). A source
// reads its scene, shows a refusal in the view's panel, listens on the scene's topics, and reads
// again at most one at a time: a read asked while one is in flight waits, and only the newest of
// those waiting is made. A read that newly listens, and over which a write was heard, is made again.
// A scene may name a pace: a read its topics ask for then starts no sooner than that after the last
// read started, the last asked for never dropped; the view's own read goes at once. A scene of arrays
// is kept, so that the next read is sent only the arrays that changed.

import type { Arrays, Parameters, ViewContext, WorkbenchApi } from "../../src/workbench-api";
import { reasonOf } from "./words";

/** The topic a change of the significant figures, the number style or the units names, which every view hears. */
export const NUMBERS = "frame:numbers";

/** The read a subject names, `<plugin>/<name>`, and its parameters: its keys but `item` and `title`. */
export function sourceOf(subject: Record<string, string>): { source: string; parameters: Parameters } {
  const { source, item: _item, title: _title, ...parameters } = subject;
  if (!source) throw new Error("The view's subject names no source: open it with a read, source=<plugin>/<name>.");
  return { source, parameters };
}

type Kind = "read" | "arrays";
type Scene<K extends Kind, T> = K extends "arrays" ? Arrays : T;

/**
 * Read a view's scene from its source, and again on each of the scene's topics. `draw` gets each
 * scene; a refusal is shown in the panel until a read succeeds.
 */
export class Source<K extends Kind, T = Record<string, unknown>> {
  readonly source: string;
  readonly parameters: Parameters;
  private inFlight = false;
  private current: Promise<void> = Promise.resolve();
  private waiting: Parameters | null = null;
  private listening: { topics: string; stop: (() => void)[] } = { topics: "", stop: [] };
  private disposed = false;
  private paceMs = 0;
  private startedAt = Number.NEGATIVE_INFINITY;
  private timer: ReturnType<typeof setTimeout> | undefined;
  private held: Arrays | undefined;

  constructor(
    private readonly workbench: WorkbenchApi,
    private readonly context: ViewContext,
    private readonly kind: K,
    private readonly draw: (scene: Scene<K, T>, extra: Parameters) => void,
  ) {
    const { source, parameters } = sourceOf(context.subject);
    this.source = source;
    this.parameters = parameters;
  }

  /** Read the scene with the subject's parameters, `extra` over them; at most one read in flight. */
  read(extra: Parameters = {}): Promise<void> {
    if (this.inFlight) {
      this.waiting = extra;
      return Promise.resolve();
    }
    this.inFlight = true;
    // This read answers every topic heard before it.
    this.unpaced();
    this.startedAt = performance.now();
    this.current = this.once(extra).finally(() => {
      this.inFlight = false;
      const next = this.waiting;
      this.waiting = null;
      if (next !== null && !this.disposed) void this.read(next);
    });
    return this.current;
  }

  /** Read the scene again and wait for a read that started after this call, whatever read was in flight at it. */
  async again(): Promise<void> {
    void this.read();
    while (this.inFlight) await this.current;
  }

  // A topic asks for a read: at once, or once the pace since the last read's start is over.
  private heard(): void {
    const left = this.startedAt + this.paceMs - performance.now();
    if (left <= 0) void this.read();
    else {
      this.timer ??= setTimeout(() => {
        this.timer = undefined;
        void this.read();
      }, left);
    }
  }

  private unpaced(): void {
    clearTimeout(this.timer);
    this.timer = undefined;
  }

  private async once(extra: Parameters): Promise<void> {
    const parameters = { ...this.parameters, ...extra };
    const heard = this.workbench.server.heard();
    try {
      const scene = (
        this.kind === "arrays"
          ? await this.workbench.server.arrays(this.source, parameters, this.held)
          : await this.workbench.server.read<T>(this.source, parameters)
      ) as Scene<K, T>;
      if (this.disposed) return;
      if (this.kind === "arrays") this.held = scene as Arrays;
      this.workbench.views.refused(this.context.id, null);
      this.paceMs = paceOf(scene);
      const fresh = this.listen(topicsOf(scene));
      this.draw(scene, extra);
      // A write made while the read was in flight, on a topic not yet listened on, went unheard: the
      // scene may be older than it, so it is read again.
      if (fresh && this.workbench.server.heard() !== heard) void this.read(extra);
    } catch (error) {
      if (!this.disposed) this.workbench.views.refused(this.context.id, reasonOf(error));
    }
  }

  // Listen on the scene's topics and on a change of how numbers are shown; returns whether any is newly listened on.
  private listen(named: string[]): boolean {
    const topics = [...new Set([...named, NUMBERS])];
    const key = [...topics].sort().join("\n");
    if (key === this.listening.topics) return false;
    for (const stop of this.listening.stop) stop();
    this.listening = {
      topics: key,
      stop: topics.map((topic) => this.workbench.server.on(topic, () => this.heard())),
    };
    return topics.length > 0;
  }

  dispose(): void {
    this.disposed = true;
    this.held = undefined;
    this.unpaced();
    for (const stop of this.listening.stop) stop();
    this.listening = { topics: "", stop: [] };
  }
}

function paceOf(scene: unknown): number {
  const holder = scene as { head?: { pace_ms?: unknown }; pace_ms?: unknown };
  const pace = holder.head?.pace_ms ?? holder.pace_ms;
  return typeof pace === "number" ? pace : 0;
}

function topicsOf(scene: unknown): string[] {
  const holder = scene as { head?: { topics?: unknown }; topics?: unknown };
  const topics = holder.head?.topics ?? holder.topics;
  return Array.isArray(topics) ? topics.map(String) : [];
}
