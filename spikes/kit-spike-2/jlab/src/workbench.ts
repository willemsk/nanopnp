// The workbench service: what the host hands every plugin through the IWorkbench token. It keeps the
// per-tab state, the view kinds and their open views, and puts plugin commands into JupyterLab's registry.

import type { CommandRegistry } from "@lumino/commands";
import { Widget } from "@lumino/widgets";
import { api, type Tree } from "./shared/api";
import type { Command, ViewContext, ViewHandle, ViewKind, WorkbenchApi } from "./shared/workbench-api";

type Event = "cut" | "theme" | "selection" | "runs" | "frame";
export type Area = { type: "tab-area"; widgets: string[]; currentIndex: number } | { type: "split-area"; orientation: "horizontal" | "vertical"; children: Area[]; sizes: number[] };

/** What a browser tab keeps over a reload, in sessionStorage when there is one. */
export const saved = {
  theme: (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light") as "light" | "dark",
  selection: null as string | null,
  expanded: ["p1", "p2"] as string[],
  cut: {} as Record<string, number>,
  layout: null as Area | null,
  active: null as string | null,
};
const KEY = "nanopnp-spike2-jlab";
try { Object.assign(saved, JSON.parse(sessionStorage.getItem(KEY) ?? "{}")); } catch { /* no storage: state lives in the page */ }

/** One open view: a Lumino widget whose content a plugin builds, once, when it is first shown. */
export class View extends Widget {
  handle: ViewHandle | null = null;
  private mounted = false;
  constructor(readonly context: ViewContext, private readonly kind: ViewKind, private readonly bench: Workbench) {
    super();
    this.id = `view--${context.id.replace(/:/g, "--")}`;
    this.addClass("view");
    this.title.label = kind.title(context);
    this.title.caption = `${this.title.label}, ${bench.runLabel(context.run)}`;
    this.title.closable = true;
  }
  protected onAfterShow(): void { this.reveal(); }
  protected onAfterAttach(): void { if (this.isVisible) this.reveal(); }
  protected onResize(): void { this.handle?.resize?.(); }
  private reveal(): void {
    if (this.mounted) return void this.handle?.resize?.();
    this.mounted = true;
    this.bench.mounts[this.context.id] = (this.bench.mounts[this.context.id] ?? 0) + 1;
    void Promise.resolve(this.kind.mount(this.node, this.context)).then((handle) => {
      if (this.isDisposed) handle.dispose();
      else this.handle = handle;
    });
  }
  dispose(): void {
    if (this.isDisposed) return;
    this.handle?.dispose();
    super.dispose();
  }
}

export interface Dock { open(view: View): void; activeView(): View | null; }

export class Workbench implements WorkbenchApi {
  readonly version = 1 as const;
  tree: Tree = { projects: [] };
  readonly kinds = new Map<string, ViewKind>();
  readonly open = new Map<string, View>();
  readonly mounts: Record<string, number> = {};
  readonly revs: Record<string, number> = {};
  readonly meta = new Map<string, { label: string; keys: string[]; group?: Command["group"] }>();
  lastEvent = "Started";
  dock!: Dock;
  private readonly listeners = new Map<Event, Set<() => void>>();

  constructor(private readonly registry: CommandRegistry) {}

  readonly data = {
    tree: () => api.tree(),
    map: (run: string, quantity: string) => api.map(run, quantity),
    cut: (run: string, quantity: string, z: number) => api.cut(run, quantity, z),
    field3d: (run: string, quantity: string, frame?: number, n?: number) => api.field3d(run, quantity, frame, n),
  };

  readonly views = {
    register: (kind: ViewKind) => { this.kinds.set(kind.kind, kind); this.emit("frame"); },
    open: (kind: string, run: string, quantity: string) => { const view = this.make(`${kind}:${run}:${quantity}`); if (view) this.dock.open(view); },
    active: () => this.dock.activeView()?.context ?? null,
  };

  readonly commands = {
    register: (command: Command) => {
      this.registry.addCommand(command.id, {
        label: command.label,
        isEnabled: () => command.enabled?.() ?? true,
        execute: (args) => command.run(args as Record<string, unknown>) as never,
      });
      for (const keys of command.keys ?? []) this.registry.addKeyBinding({ command: command.id, keys: [keys], selector: "body" });
      this.meta.set(command.id, { label: command.label, keys: command.keys ?? [], group: command.group });
      this.emit("frame");
    },
    execute: (id: string, args?: Record<string, unknown>) => this.registry.execute(id, (args ?? {}) as never),
    list: () => this.registry.listCommands().map((id) => ({ id, label: this.registry.label(id), keys: this.keysOf(id) })),
  };

  readonly state = {
    cut: (run: string) => saved.cut[run] ?? 0,
    setCut: (run: string, z: number) => { saved.cut[run] = z; this.lastEvent = `Cut of ${run} at z = ${z} nm`; this.save(); this.emit("cut"); },
    theme: () => saved.theme,
    selection: () => saved.selection,
    on: (event: "cut" | "theme" | "selection" | "runs", listener: () => void) => this.listen(event, listener),
  };

  drawn(viewId: string): void { this.revs[viewId] = (this.revs[viewId] ?? 0) + 1; }

  /** A view's widget, made once per id; null when no plugin gives its kind. */
  make(id: string): View | null {
    const existing = this.open.get(id);
    if (existing && !existing.isDisposed) return existing;
    const [kind, run, quantity] = id.split(":");
    const viewKind = this.kinds.get(kind);
    if (!viewKind || !run || !quantity) return null;
    const view = new View({ id, kind, run, quantity }, viewKind, this);
    view.disposed.connect(() => { this.open.delete(id); this.emit("frame"); });
    this.open.set(id, view);
    return view;
  }

  enabled(id: string): boolean { return this.registry.hasCommand(id) && this.registry.isEnabled(id); }
  keysOf(id: string): string[] {
    return this.registry.keyBindings.filter((b) => b.command === id).map((b) => b.keys.join(" "));
  }
  setTheme(theme: "light" | "dark"): void { saved.theme = theme; document.documentElement.dataset.theme = theme; this.save(); this.emit("theme"); }
  select(id: string | null): void { saved.selection = id; this.save(); this.emit("selection"); }
  finished(run: string): void {
    for (const p of this.tree.projects) for (const r of p.runs) if (r.id === run) r.status = "solved";
    this.tree = { projects: [...this.tree.projects] };
    this.lastEvent = `${this.runLabel(run)} finished: solved`;
    this.emit("runs");
  }
  runs(): Record<string, "running" | "solved"> {
    return Object.fromEntries(this.tree.projects.flatMap((p) => p.runs.map((r) => [r.id, r.status])));
  }
  runLabel(run: string): string {
    const project = this.tree.projects.find((p) => p.runs.some((r) => r.id === run));
    return `${project?.label ?? run} · ${project?.runs.find((r) => r.id === run)?.label ?? ""}`;
  }
  quantityLabel(quantity: string): string {
    return this.tree.projects[0]?.runs[0]?.quantities.find((q) => q.id === quantity)?.label ?? quantity;
  }
  save(): void { try { sessionStorage.setItem(KEY, JSON.stringify(saved)); } catch { /* no storage */ } }
  listen(event: Event, listener: () => void): () => void {
    const set = this.listeners.get(event) ?? new Set();
    this.listeners.set(event, set);
    set.add(listener);
    return () => void set.delete(listener);
  }
  emit(event: Event): void {
    this.listeners.get(event)?.forEach((l) => l());
    if (event !== "frame") this.listeners.get("frame")?.forEach((l) => l());
  }
}
