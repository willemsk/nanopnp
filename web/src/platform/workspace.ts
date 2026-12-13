// The workspace: Lumino's dock and the views in it. A view is a Lumino widget whose content element the
// host hands to its kind's `mount` once; a move, a split, a hidden tab or a suite shown again never builds
// it again. The dock names each panel by its tab, which shows the title the view's kind returns. Each suite
// keeps its own arrangement (WB-13): the dock shows the shown suite's, and keeps the others' as saved trees,
// their views unparented but alive.

import { type TabBar, Widget } from "@lumino/widgets";
import type { Form, ViewContext, ViewHandle, ViewKind } from "../workbench-api";
import { Dock, restoreTree, type SavedArea, saveTree } from "./dock";
import { state } from "./state";
import { reasonOf } from "./words";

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
/** The suite whose arrangement the dock shows; null before the first is shown. */
let shownSuite: string | null = null;
/** The other suites' arrangements, by suite id, as saved trees. */
const kept = new Map<string, SavedArea>();

const message = reasonOf;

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
let restoring = false;

function setActive(id: string | null): void {
  const changed = id !== active;
  active = id;
  markActive();
  if (!changed) return;
  const item = itemOf(views.get(id ?? ""));
  if (item !== null && !(restoring && state.selection() !== null)) state.select(item);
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

/** Whether the dock shows the view: it is in the shown suite's arrangement. */
const inDock = (widget: Widget | undefined): boolean => widget !== undefined && widget.parent === dock;

/** The view ids a saved tree names. */
function idsOf(tree: SavedArea): string[] {
  return "tabs" in tree ? tree.tabs : tree.children.flatMap(idsOf);
}

/** Dispose each view that neither the dock shows nor a kept arrangement names. */
function prune(): void {
  const named = new Set([...kept.values()].flatMap(idsOf));
  for (const [id, widget] of [...views]) if (!inDock(widget) && !named.has(id)) widget.dispose();
}

// The shown suite's tree of view ids; null where it shows none.
const saveShown = (): SavedArea | null =>
  saveTree(dock, (widget) => (widget instanceof ViewWidget ? widget.context.id : null));

// Lay out a saved tree in the dock, or empty it with null; the views it held and no tree names are disposed.
function lay(tree: SavedArea | null): void {
  if (tree === null) dock.restoreLayout({ main: null });
  else restoreTree(dock, tree, made);
  prune();
  setActive(firstShown());
}

function layoutChanged(): void {
  if (active !== null && !inDock(views.get(active))) setActive(firstShown());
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
    }
    // A view another suite's arrangement holds joins this one's too.
    if (!inDock(widget)) {
      const ref = views.get(active ?? "");
      dock.addWidget(widget, inDock(ref) ? { mode: "tab-after", ref } : {});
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
    const widget =
      itemOf(current) === item ? current : [...views.values()].find((each) => inDock(each) && itemOf(each) === item);
    if (!widget || !inDock(widget)) return false;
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

  /** Close every view of the shown suite: the layout's reset, before its default is laid out again. */
  closeAll(): void {
    lay(null);
  },

  /** Whether the shown suite shows no view. */
  empty: (): boolean => ![...views.values()].some(inDock),

  /** The suite whose arrangement the dock shows; null before the first is shown. */
  suite: (): string | null => shownSuite,

  /**
   * Show a suite's arrangement: the shown one's is kept, the suite's own laid out where it has one. Returns
   * true where the suite has none kept, so that the caller lays out its default views.
   */
  show(suite: string): boolean {
    if (suite === shownSuite) return false;
    if (shownSuite !== null) {
      const tree = saveShown();
      if (tree === null) kept.delete(shownSuite);
      else kept.set(shownSuite, tree);
    }
    shownSuite = suite;
    const tree = kept.get(suite) ?? null;
    kept.delete(suite);
    lay(tree);
    return tree === null;
  },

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

  /** Each suite's arrangement as the project file's trees of view ids, by suite id; a suite with none is left out. */
  save(): Record<string, SavedArea> {
    const trees = Object.fromEntries(kept);
    const shown = saveShown();
    if (shownSuite !== null && shown !== null) trees[shownSuite] = shown;
    return trees;
  },

  /** The shown suite's arrangement alone; null where it shows no view. */
  saveShown,

  /**
   * Take each suite's saved arrangement and show `suite`'s; a view whose kind no plugin registered is left
   * out. Returns true where `suite` has none, as `show` does.
   */
  restore(trees: Record<string, SavedArea>, suite: string): boolean {
    kept.clear();
    for (const [id, tree] of Object.entries(trees)) kept.set(id, tree);
    shownSuite = null;
    return workspace.show(suite);
  },

  /**
   * Run `lay`, which lays out views, with the tab's selection kept: a reload lays out the project's
   * arrangement, which every tab shares, and each tab keeps its own selection. A tab with none takes
   * the active view's item, as ever.
   */
  keepingSelection(lay: () => void): void {
    restoring = true;
    try {
      lay();
    } finally {
      restoring = false;
    }
  },

  /** Listen for a change of the layout: a view opened, closed, moved or split, or a separator moved. */
  onLayout(listener: () => void): () => void {
    layoutListeners.add(listener);
    return () => void layoutListeners.delete(listener);
  },

  /**
   * Move the active view into a new area beside its own, to the right or below, or beside the area of the open view
   * `of`; false where it is alone in its area or none is active.
   */
  split(direction: "right" | "down", of?: string): boolean {
    const widget = views.get(active ?? "");
    const found = widget ? barOf(widget) : null;
    if (!widget || !found) return false;
    const named = of === undefined ? undefined : views.get(of);
    const ref =
      named !== undefined && named !== widget && inDock(named)
        ? named
        : found.bar.titles.map((title) => title.owner).find((owner) => owner !== widget);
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

  /** Grow the active view's area by `delta` pixels, or shrink it by a negative one; false where it has no separator. */
  growActive(delta: number): boolean {
    const widget = views.get(active ?? "");
    return widget !== undefined && inDock(widget) && dock.growArea(widget, delta);
  },

  /** The view area's width in CSS pixels, as the page lays it out. */
  width: (): number => dock.node.getBoundingClientRect().width,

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
