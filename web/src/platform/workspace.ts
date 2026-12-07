// The workspace: Lumino's dock and the views in it. A view is a Lumino widget whose content element the
// host hands to its kind's `mount` once; a move, a split or a hidden tab never builds it again. The dock
// names each panel by its tab, which shows the title the view's kind returns.

import { type TabBar, Widget } from "@lumino/widgets";
import type { Form, ViewContext, ViewHandle, ViewKind } from "../workbench-api";
import { Dock, restoreTree, type SavedArea, saveTree } from "./dock";
import { state } from "./state";

/** How many times each view was mounted, and how many draws each reported, for the measures. */
export const mounts: Record<string, number> = {};
export const revs: Record<string, number> = {};

const kinds = new Map<string, ViewKind>();
const views = new Map<string, ViewWidget>();
const dock = new Dock();
dock.id = "workspace";
const propertyListeners = new Set<() => void>();
const layoutListeners = new Set<() => void>();
let active: string | null = null;
let serial = 0;

const message = (error: unknown): string => (error instanceof Error ? error.message : String(error));

/**
 * A view's id: its kind, then `?` and its subject as sorted `key=value` pairs joined by `&`, each key and
 * value URI-encoded, so that a value holding `&` or `=` names no other subject.
 */
export function viewId(kind: string, subject: Record<string, string>): string {
  const pairs = Object.keys(subject)
    .sort()
    .map((key) => `${encodeURIComponent(key)}=${encodeURIComponent(subject[key])}`);
  return pairs.length > 0 ? `${kind}?${pairs.join("&")}` : kind;
}

/** The kind and subject of a view's id; the inverse of `viewId`. */
export function parseViewId(id: string): { kind: string; subject: Record<string, string> } {
  const [kind, query = ""] = id.split("?", 2);
  const subject: Record<string, string> = {};
  for (const pair of query ? query.split("&") : []) {
    const [key, value = ""] = pair.split("=", 2);
    subject[decodeURIComponent(key)] = decodeURIComponent(value);
  }
  return { kind, subject };
}

class ViewWidget extends Widget {
  handle: ViewHandle | null = null;
  readonly content = document.createElement("div");
  private readonly refusal = document.createElement("p");
  private mounted = false;

  constructor(
    readonly context: ViewContext,
    readonly kind: ViewKind,
  ) {
    super();
    serial += 1;
    this.id = `view-${serial}`;
    this.title.label = kind.title(context);
    this.title.caption = this.title.label;
    this.title.closable = true;
    this.addClass("np-View");
    this.node.dataset.viewKind = context.kind;
    this.node.dataset.viewId = context.id;
    if (kind.keys) {
      const keys = document.createElement("p");
      keys.id = `${this.id}-keys`;
      keys.hidden = true;
      keys.textContent = kind.keys;
      this.node.setAttribute("aria-describedby", keys.id);
      this.node.append(keys);
    }
    this.refusal.className = "np-ViewRefusal";
    this.refusal.setAttribute("role", "alert");
    this.refusal.hidden = true;
    this.content.className = "np-ViewContent";
    this.node.append(this.refusal, this.content);
  }

  /** Show why the view's read was refused above its content, or clear it with null. */
  refuse(reason: string | null): void {
    this.refusal.textContent = reason ?? "";
    this.refusal.hidden = reason === null;
  }

  protected onAfterAttach(): void {
    if (this.mounted) return;
    this.mounted = true;
    mounts[this.context.id] = (mounts[this.context.id] ?? 0) + 1;
    Promise.resolve()
      .then(() => this.kind.mount(this.content, this.context))
      .then((handle) => {
        if (this.isDisposed) return handle.dispose();
        this.handle = handle;
        this.resize();
      })
      .catch((error: unknown) => {
        console.error(`${this.context.id}: the view failed to open`, error);
        this.refuse(`This view failed to open: ${message(error)}`);
      });
  }

  protected onAfterShow(): void {
    this.resize();
  }

  protected onResize(): void {
    this.resize();
  }

  protected onActivateRequest(): void {
    setActive(this.context.id);
  }

  protected onCloseRequest(): void {
    this.dispose();
  }

  private resize(): void {
    if (!this.isVisible) return;
    try {
      this.handle?.resize?.();
    } catch (error) {
      console.error(`${this.context.id}: its resize failed`, error);
    }
  }

  dispose(): void {
    if (this.isDisposed) return;
    try {
      this.handle?.dispose();
    } catch (error) {
      console.error(`${this.context.id}: its dispose failed`, error);
    }
    views.delete(this.context.id);
    super.dispose();
    if (active === this.context.id) setActive(firstShown());
  }
}

/** The project item a view belongs to: its subject's `item`, `<kind>/<name>`; null where it names none. */
const itemOf = (widget: ViewWidget | undefined): string | null => widget?.context.subject.item ?? null;

/**
 * Make a view the active one: its area is outlined and its tab marked (`data-active-area`, `data-active`),
 * whoever shows the active view's form or title reads it again, and its item is selected in the tree (WB-67).
 */
function setActive(id: string | null): void {
  const changed = id !== active;
  active = id;
  markActive();
  if (!changed) return;
  const item = itemOf(views.get(id ?? ""));
  if (item !== null) state.select(item);
  for (const listener of [...propertyListeners]) listener();
}

function markActive(): void {
  const widget = views.get(active ?? "");
  for (const bar of dock.tabBars()) {
    bar.node.toggleAttribute("data-active-area", widget !== undefined && bar.titles.includes(widget.title));
  }
  for (const each of views.values()) each.node.toggleAttribute("data-active", each === widget);
}

function firstShown(): string | null {
  for (const bar of dock.tabBars()) {
    const owner = bar.currentTitle?.owner;
    if (owner instanceof ViewWidget) return owner.context.id;
  }
  return null;
}

// The widget of a view id, made where its kind is registered and it is not open; null otherwise.
function made(id: string): ViewWidget | null {
  const open = views.get(id);
  if (open) return open;
  const { kind, subject } = parseViewId(id);
  const viewKind = kinds.get(kind);
  if (!viewKind) return null;
  const widget = new ViewWidget({ id, kind, subject }, viewKind);
  views.set(id, widget);
  return widget;
}

function layoutChanged(): void {
  if (active !== null && !views.get(active)?.isAttached) setActive(firstShown());
  else markActive();
  for (const listener of [...layoutListeners]) {
    try {
      listener();
    } catch (error) {
      console.error("a listener of the layout failed", error);
    }
  }
}

// The tab bar that shows a widget, and its index among the dock's bars.
function barOf(widget: Widget): { index: number; bar: TabBar<Widget> } | null {
  const bars = [...dock.tabBars()];
  const index = bars.findIndex((bar) => bar.titles.includes(widget.title));
  return index < 0 ? null : { index, bar: bars[index] };
}

export const workspace = {
  attach(host: HTMLElement): void {
    Widget.attach(dock, host);
    dock.layoutModified.connect(layoutChanged);
    new ResizeObserver(() => dock.update()).observe(host);
    dock.node.addEventListener("focusin", (event) => {
      for (const widget of views.values()) {
        if (widget.node.contains(event.target as Node)) setActive(widget.context.id);
      }
    });
  },

  /** Add a view kind; returns what removes it and closes its views. */
  register(kind: ViewKind, owner: string): () => void {
    if (!kind.kind.startsWith(`${owner}:`) || !/^[a-z][a-z0-9-]*:[\w-]+$/.test(kind.kind)) {
      throw new Error(`the view kind "${kind.kind}" is not ${owner}:<noun>`);
    }
    if (kinds.has(kind.kind)) throw new Error(`the view kind ${kind.kind} is already registered`);
    kinds.set(kind.kind, kind);
    return () => {
      kinds.delete(kind.kind);
      for (const widget of [...views.values()]) if (widget.context.kind === kind.kind) widget.dispose();
    };
  },

  /** Open the view, or show it where it is open. */
  open(kind: string, subject: Record<string, string> = {}): void {
    const viewKind = kinds.get(kind);
    if (!viewKind) throw new Error(`there is no view kind ${kind}`);
    const id = viewId(kind, subject);
    let widget = views.get(id);
    if (!widget) {
      widget = new ViewWidget({ id, kind, subject: { ...subject } }, viewKind);
      views.set(id, widget);
      const ref = views.get(active ?? "");
      dock.addWidget(widget, ref?.isAttached ? { mode: "tab-after", ref } : {});
    }
    dock.activateWidget(widget);
    setActive(id);
  },

  /**
   * Bring forward a view of the project item `item`, the active one where it is that item's, else the first
   * open (WB-67); false where none is open.
   */
  showItem(item: string): boolean {
    const current = views.get(active ?? "");
    const widget = itemOf(current) === item ? current : [...views.values()].find((each) => itemOf(each) === item);
    if (!widget?.isAttached) return false;
    dock.activateWidget(widget);
    setActive(widget.context.id);
    return true;
  },

  /** The item the active view belongs to; null where it belongs to none. */
  activeItem: (): string | null => itemOf(views.get(active ?? "")),

  active: (): ViewContext | null => {
    const context = views.get(active ?? "")?.context;
    return context ? { ...context, subject: { ...context.subject } } : null;
  },

  refused(id: string, reason: string | null): void {
    const widget = views.get(id);
    if (!widget) throw new Error(`there is no open view ${id}`);
    widget.refuse(reason);
  },

  /** A view's properties changed: whoever shows the active view's reads them again. */
  changed(id: string): void {
    if (!views.has(id)) throw new Error(`there is no open view ${id}`);
    if (id !== active) return;
    for (const listener of [...propertyListeners]) listener();
  },

  onProperties(listener: () => void): () => void {
    propertyListeners.add(listener);
    return () => void propertyListeners.delete(listener);
  },

  activeView: (): string | null => active,

  /** The active view's title, as its tab shows it; null where none is active. */
  activeTitle: (): string | null => views.get(active ?? "")?.title.label ?? null,

  /** Close every view: the layout's reset, before a suite's default is laid out again. */
  closeAll(): void {
    for (const widget of [...views.values()]) widget.close();
    setActive(null);
  },

  empty: (): boolean => views.size === 0,

  groups(): { views: string[]; active: string | null }[] {
    return [...dock.tabBars()].map((bar) => ({
      views: bar.titles.map((title) => (title.owner as ViewWidget).context.id),
      active: bar.currentTitle ? (bar.currentTitle.owner as ViewWidget).context.id : null,
    }));
  },

  probes(): Record<string, Record<string, unknown>> {
    const found: Record<string, Record<string, unknown>> = {};
    for (const [id, widget] of views) {
      try {
        const probe = widget.handle?.probe?.();
        if (probe) found[id] = probe;
      } catch {
        /* a probe that throws reports nothing */
      }
    }
    return found;
  },

  /** The active view's form for the properties pane; null where it gives none or throws. */
  properties(): Form | null {
    try {
      return views.get(active ?? "")?.handle?.properties?.() ?? null;
    } catch (error) {
      console.error(`${active}: its properties failed`, error);
      return null;
    }
  },

  /** The dock's layout as the project file's tree of view ids; null where no view is open. */
  save(): SavedArea | null {
    return saveTree(dock, (widget) => (widget instanceof ViewWidget ? widget.context.id : null));
  },

  /** Open the views of a saved tree as it lays them out; a view whose kind no plugin registered is left out. */
  restore(tree: SavedArea): void {
    restoreTree(dock, tree, made);
    for (const [id, widget] of [...views]) if (!widget.isAttached) views.delete(id);
    setActive(firstShown());
  },

  /** Listen for a change of the layout: a view opened, closed, moved or split, or a separator moved. */
  onLayout(listener: () => void): () => void {
    layoutListeners.add(listener);
    return () => void layoutListeners.delete(listener);
  },

  /**
   * Move the active view into a new area beside its own, to the right or below; false where it is
   * alone in its area or none is active.
   */
  split(direction: "right" | "down"): boolean {
    const widget = views.get(active ?? "");
    const found = widget ? barOf(widget) : null;
    if (!widget || !found) return false;
    const ref = found.bar.titles.map((title) => title.owner).find((owner) => owner !== widget);
    if (!ref) return false;
    dock.addWidget(widget, { mode: direction === "right" ? "split-right" : "split-bottom", ref });
    dock.activateWidget(widget);
    return true;
  },

  /** Move the active view to the next area, as its last tab; false where there is no other area. */
  moveToNext(): boolean {
    const widget = views.get(active ?? "");
    const found = widget ? barOf(widget) : null;
    const bars = [...dock.tabBars()];
    if (!widget || !found || bars.length < 2) return false;
    const target = bars[(found.index + 1) % bars.length];
    const ref = target.titles[target.titles.length - 1]?.owner;
    if (!ref) return false;
    dock.addWidget(widget, { mode: "tab-after", ref });
    dock.activateWidget(widget);
    return true;
  },

  /** Each area's box, as the page lays it out: the tab bar and the panel shown under it. */
  boxes(): { views: string[]; left: number; top: number; width: number; height: number }[] {
    return [...dock.tabBars()].map((bar) => {
      const shown = bar.currentTitle?.owner;
      const a = bar.node.getBoundingClientRect();
      const b = shown ? shown.node.getBoundingClientRect() : a;
      const left = Math.min(a.left, b.left);
      const top = Math.min(a.top, b.top);
      return {
        views: bar.titles.map((title) => (title.owner as ViewWidget).context.id),
        left,
        top,
        width: Math.max(a.right, b.right) - left,
        height: Math.max(a.bottom, b.bottom) - top,
      };
    });
  },

  /** The dock's separators, which the arrows move. */
  separators: (): HTMLDivElement[] => dock.separators(),
};
