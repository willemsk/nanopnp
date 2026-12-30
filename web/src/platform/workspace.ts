// The workspace: Lumino's dock and the views in it. A view is a Lumino widget whose content element the
// host hands to its kind's `mount` once; a move, a split, a hidden tab or a suite shown again never builds
// it again. The dock names each panel by its tab, whose `title` holds the title the view's kind returns; its
// label drops the item's name while every view shown is of one item. Each suite keeps its own arrangement
// (WB-13): the dock shows the shown suite's, and keeps the others' as saved trees, their views unparented but
// alive. An area maximised fills the dock until the areas are restored; the arrangement saved meanwhile is the
// whole one, the maximised area's views in its place. In a narrow window the areas stand one under another, and the
// arrangement saved is the wide one they were laid from, as `stacking.ts` keeps it (WB-162). A model renamed or deleted takes its views with it, from every
// suite's arrangement.

import { type TabBar, Widget } from "@lumino/widgets";
import type { Drawing, Form, ViewContext, ViewHandle, ViewKind } from "../workbench-api";
import { Dock, focusTab, keepingFocus, restoreTree, rowsOf, type SavedArea, saveTree } from "./dock";
import { isStacked, STACKED } from "./narrow";
import { type ColumnArea, graft, idsOf, pathTo, stacked, widened } from "./stacking";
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
const kindListeners = new Set<() => void>();
/** The views shown outside the dock, as the bottom panel's tables are: each one's refusal, by its id. */
const embedded = new Map<string, (reason: string | null) => void>();
// The handles of the views mounted outside the dock, with the element each was mounted in.
const embeddedHandles = new Map<string, { element: HTMLElement; handle: ViewHandle }>();
const layoutListeners = new Set<() => void>();
let active: string | null = null;
let serial = 0;
/** The suite whose arrangement the dock shows; null before the first is shown. */
let shownSuite: string | null = null;
/** How many graphics views, those with `rest`, are kept awake: a browser takes contexts away past 16 (WB-146). */
const GRAPHICS_KEPT = 8;
let passes = 0;
/** The other suites' arrangements, by suite id, as saved trees. */
const kept = new Map<string, SavedArea>();
/** While an area is maximised: the shown suite's arrangement before, and the path of child indices to that area. */
let maximised: { tree: SavedArea; path: number[] } | null = null;
/**
 * Whether the dock's areas were laid as a narrow window's column, the wide tree they were laid from, and the path in it
 * of the area each tab bar stands for: a bar stays the same while its views come and go, and one made since has none.
 */
let column = false;
let wide: SavedArea | null = null;
let places = new WeakMap<TabBar<Widget>, number[]>();
/** How many suites' own layouts run now: each arranges the areas as in a wide window, whatever the window's width. */
let layingOut = 0;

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
  /** Whether the view gave up its graphics memory, and the pass of the budget that last found it shown. */
  resting = false;
  seen = 0;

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
    if (this.mounted) {
      // A return to its suite attaches the widget and sends no `after-show`.
      this.resize();
      return;
    }
    this.mounted = true;
    mounts[this.context.id] = (mounts[this.context.id] ?? 0) + 1;
    Promise.resolve()
      .then(() => this.kind.mount(this.content, this.context))
      .then((handle) => {
        if (this.isDisposed) return handle.dispose();
        this.handle = handle;
        this.resize();
        budget();
        // A view active before it was mounted gave no form then: whoever shows the active view's reads it now.
        workspace.changed(this.context.id);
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

  // Lumino asks this of a tab pressed or dropped. The workspace's own calls select a view and set the active one at
  // once: a request Lumino posts for them is answered later, and would leave a view behind another one active.
  protected onActivateRequest(): void {
    setActive(this.context.id);
  }

  // A key on the tab, its close mark, a command and the area's menu all close a view here. The view its area shows next
  // takes its place as the active one, and a focus on the view or its tabs goes to that tab.
  protected onCloseRequest(): void {
    const bar = barOf(this)?.bar;
    if (!bar) {
      this.dispose();
      return;
    }
    const own = active === this.context.id;
    // A view alone in its area takes its area with it: the focus goes to the first area left, never to the page.
    const left = (): TabBar<Widget> | undefined => (bar.isDisposed ? dock.areas()[0] : bar);
    keepingFocus(this, left, () => {
      this.dispose();
      const next = left()?.currentTitle?.owner;
      if (own && next instanceof ViewWidget) setActive(next.context.id);
    });
  }

  /** Whether the view draws by WebGL, and so counts against the graphics kept. */
  get graphics(): boolean {
    return this.handle?.rest !== undefined;
  }

  rest(): void {
    this.resting = true;
    this.run("rest");
  }

  /** Every way of showing a view ends in `resize`, which wakes it; a view that is awake does nothing. */
  wake(): void {
    this.resting = false;
    this.run("wake");
  }

  private run(call: "rest" | "wake"): void {
    try {
      this.handle?.[call]?.();
    } catch (error) {
      console.error(`${this.context.id}: its ${call} failed`, error);
    }
  }

  private resize(): void {
    if (!this.isVisible) return;
    this.wake();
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

/** Keep at most `GRAPHICS_KEPT` graphics views awake: the hidden ones shown longest ago rest, and none that is shown. */
function budget(): void {
  passes += 1;
  const graphics = [...views.values()].filter((each) => each.graphics);
  for (const each of graphics) {
    if (!each.isVisible) continue;
    each.seen = passes;
    if (each.resting) each.wake();
  }
  const awake = graphics.filter((each) => !each.resting);
  const hidden = awake.filter((each) => !each.isVisible).sort((one, other) => one.seen - other.seen);
  for (const each of hidden.slice(0, Math.max(0, awake.length - GRAPHICS_KEPT))) each.rest();
}

/** The project item a view belongs to: its subject's `item`, `<kind>/<name>`; null where it names none. */
const itemOf = (widget: ViewWidget | undefined): string | null => widget?.context.subject.item ?? null;

/**
 * Label each tab shown: its title, less the `, <name>` that ends it, while the views shown name one item alone; the
 * tab's `title` keeps the whole title.
 */
function relabel(): void {
  const shown = [...views.values()].filter(inDock);
  const items = new Set(shown.map(itemOf).filter((item) => item !== null));
  for (const widget of shown) {
    const title = widget.title.caption;
    const item = itemOf(widget);
    const end = item === null ? null : `, ${item.slice(item.indexOf("/") + 1)}`;
    const label = items.size === 1 && end !== null && title.endsWith(end) ? title.slice(0, -end.length) : title;
    if (widget.title.label !== label) widget.title.label = label;
  }
}

/**
 * Make a view the active one: its area is outlined and its tab marked (`data-active-area`, `data-active`),
 * whoever shows the active view's form or title reads it again, and its item is selected in the tree (WB-67).
 */
let restoring = false;

/**
 * Take the focus from the control within `where`: a box sends what was typed in it as it loses the focus, and it is to
 * send it while its form is still that of the view or the item it was typed for.
 */
function unfocus(where: string): HTMLElement | null {
  const focused = document.activeElement;
  if (!(focused instanceof HTMLElement && focused.closest(where))) return null;
  focused.blur();
  return focused;
}

function setActive(id: string | null): void {
  const changed = id !== active;
  const own = itemOf(views.get(id ?? ""));
  const item = own !== null && !(restoring && state.selection() !== null) ? own : null;
  if (changed) {
    unfocus('[data-region="properties"] [data-follows="view"]');
    // A tool's form goes with its item, or is drawn again for the next one in the same boxes, one of which may hold the
    // focus: it sends what was typed, and the focus stays where the form does.
    if (item !== null && item !== state.selection())
      unfocus('[data-region="properties"]')?.focus({ preventScroll: true });
  }
  active = id;
  markActive();
  if (!changed) return;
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

/** Whether the dock shows the view: it is in the shown suite's arrangement. */
const inDock = (widget: Widget | undefined): boolean => widget !== undefined && widget.parent === dock;

/**
 * Dispose each view that neither the dock shows nor a kept arrangement names; while an area is maximised, the other
 * areas' views wait in the arrangement before it and are kept.
 */
function prune(): void {
  const trees = maximised === null ? [...kept.values()] : [...kept.values(), maximised.tree];
  const named = new Set(trees.flatMap(idsOf));
  for (const [id, widget] of [...views]) if (!inDock(widget) && !named.has(id)) widget.dispose();
}

// The tree of view ids the dock shows; null where it shows none.
const saveDock = (): SavedArea | null =>
  saveTree(dock, (widget) => (widget instanceof ViewWidget ? widget.context.id : null));

// Whether the areas are to stand in a column: the window is narrow, and no suite's own layout runs.
const narrow = (): boolean => isStacked() && layingOut === 0;

/** The view ids a tab bar holds, in its order. */
const heldBy = (bar: TabBar<Widget>): string[] =>
  bar.titles.flatMap(({ owner }) => (owner instanceof ViewWidget ? [owner.context.id] : []));

// The areas of the column from the top, each with the place in the wide tree that it was laid from.
const columnAreas = (): ColumnArea[] =>
  dock.areas().map((bar) => ({
    tabs: heldBy(bar),
    current: Math.max(0, bar.currentIndex),
    from: places.get(bar) ?? null,
  }));

// The shown suite's tree of view ids, the wide one while its areas stand in a column, and the whole arrangement while
// an area is maximised; null where it shows none.
const saveShown = (): SavedArea | null => {
  if (maximised !== null) return graft(maximised.tree, maximised.path, saveDock());
  return column ? widened(wide, columnAreas()) : saveDock();
};

// Remember the wide tree that the dock's areas were laid from, and which area of it each stands for.
function laidFrom(tree: SavedArea | null): void {
  wide = tree;
  column = narrow();
  places = new WeakMap();
  if (tree === null || !column) return;
  for (const bar of dock.tabBars()) {
    const path = pathTo(tree, heldBy(bar)[0] ?? "");
    if (path !== null) places.set(bar, path);
  }
}

// Lay a wide tree in the dock as the window has it, side by side or in a column, or empty the dock with null.
function put(tree: SavedArea | null): void {
  maximised = null;
  if (tree === null) dock.restoreLayout({ main: null });
  else restoreTree(dock, narrow() ? stacked(tree) : tree, made);
  laidFrom(tree);
  prune();
}

// Lay the areas out again, those an area was maximised over among them, with the views each holds now.
function restoreAreas(): void {
  const keep = active;
  put(saveShown());
  const widget = views.get(keep ?? "");
  if (widget && inDock(widget)) {
    dock.selectWidget(widget);
    setActive(widget.context.id);
  } else setActive(firstShown());
}

// Lay out a saved tree in the dock, or empty it with null; the views it held and no tree names are disposed.
function lay(tree: SavedArea | null): void {
  put(tree);
  setActive(firstShown());
}

/**
 * Lay the areas as the window's width now has them, where that changed: the wide arrangement is the same before and
 * after. One area is laid as it stands, so its views stay where they are; the focus stays in the dock.
 */
function widthChanged(): void {
  if (narrow() === column) return;
  const tree = saveShown();
  if (maximised === null && (tree === null || "tabs" in tree)) {
    laidFrom(tree);
    return;
  }
  const focused = document.activeElement;
  const inTab = focused?.closest(".lm-TabBar") != null;
  restoreAreas();
  if (!(focused instanceof HTMLElement) || !(inTab || dock.node.contains(focused))) return;
  if (inTab) workspace.focusActive();
  else if (document.activeElement !== focused) focused.focus({ preventScroll: true });
}

// How many areas the dock's column held at its last change of layout.
let inColumn = 0;

// Give the areas of a column the same height each.
function even(): void {
  if (column && maximised === null) dock.evenColumn();
}

// An area made or gone leaves the column's others with unequal heights, some under what a view needs: they are evened,
// and keep their shares as the page gives the dock its height for them. A separator moved keeps its place.
function columnCounted(): void {
  const count = column && maximised === null ? dock.areas().length : 0;
  if (count !== inColumn && count > 1) requestAnimationFrame(even);
  inColumn = count;
}

function layoutChanged(): void {
  relabel();
  columnCounted();
  budget();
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
    new ResizeObserver(() => dock.resized()).observe(host);
    dock.inColumn = narrow;
    window.matchMedia(STACKED).addEventListener("change", widthChanged);
    const activate = (event: Event): void => {
      for (const widget of views.values()) {
        if (widget.node.contains(event.target as Node)) setActive(widget.context.id);
      }
    };
    // A press in a view that kept the focus while another became active moves no focus. The browser takes the focus from
    // the properties only once they are drawn for the view pressed, and for its item.
    const press = (event: Event): void => {
      unfocus('[data-region="properties"]');
      activate(event);
    };
    dock.node.addEventListener("pointerdown", press, true);
    dock.node.addEventListener("focusin", (event) => {
      activate(event);
      // A focused tab makes its view the active one, so that a key acting on the active view acts on the tab's.
      for (const bar of dock.areas()) {
        const at = [...bar.contentNode.children].findIndex((tab) => tab.contains(event.target as Node));
        const owner = at < 0 ? undefined : bar.titles[at]?.owner;
        if (owner instanceof ViewWidget) setActive(owner.context.id);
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
    for (const listener of [...kindListeners]) listener();
    return () => {
      kinds.delete(kind.kind);
      for (const widget of [...views.values()]) if (widget.context.kind === kind.kind) widget.dispose();
      for (const listener of [...kindListeners]) listener();
    };
  },

  /** Whether a view kind is registered. */
  hasKind: (kind: string): boolean => kinds.has(kind),

  /** Call `listener` whenever a view kind is registered or removed; returns what stops it. */
  onKinds(listener: () => void): () => void {
    kindListeners.add(listener);
    return () => void kindListeners.delete(listener);
  },

  /**
   * Mount a view of a registered kind in `element`, outside the dock, as the bottom panel's tables are. Its id is
   * `<place>:` before the view's id, so that it is told apart from the same view open in the dock; its refusals go to
   * `refuse`. Returns what disposes it.
   */
  embed(
    element: HTMLElement,
    place: string,
    kind: string,
    subject: Record<string, string>,
    refuse: (reason: string | null) => void,
  ): () => void {
    const viewKind = kinds.get(kind);
    if (!viewKind) throw new Error(`there is no view kind ${kind}`);
    const id = `${place}:${viewId(kind, subject)}`;
    embedded.set(id, refuse);
    let handle: ViewHandle | null = null;
    let disposed = false;
    Promise.resolve()
      .then(() => viewKind.mount(element, { id, kind, subject: { ...subject } }))
      .then((mounted) => {
        if (disposed) mounted.dispose();
        else {
          handle = mounted;
          embeddedHandles.set(id, { element, handle });
        }
      })
      .catch((error: unknown) => {
        console.error(`${id}: the view failed to open`, error);
        if (!disposed) refuse(`This view failed to open: ${message(error)}`);
      });
    return () => {
      disposed = true;
      if (embedded.get(id) === refuse) embedded.delete(id);
      if (handle !== null && embeddedHandles.get(id)?.handle === handle) embeddedHandles.delete(id);
      try {
        handle?.dispose();
      } catch (error) {
        console.error(`${id}: its dispose failed`, error);
      }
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
      relabel();
    }
    dock.selectWidget(widget);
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
    dock.selectWidget(widget);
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
    const refuse = embedded.get(id);
    if (refuse) {
      refuse(reason);
      return;
    }
    // A read answered after its view closed, as a reset of the layout closes views still opening, has no panel to
    // show it in.
    views.get(id)?.refuse(reason);
  },

  /**
   * Name an open view anew: its tab and its panel's title take `title`, shortened as each tab's is. A view shown
   * outside the dock has no tab, and keeps its place untitled.
   */
  retitle(id: string, title: string): void {
    if (embedded.has(id)) return;
    const widget = views.get(id);
    if (!widget) throw new Error(`there is no open view ${id}`);
    if (widget.title.caption === title) return;
    widget.title.caption = title;
    widget.title.label = title;
    relabel();
    // The properties pane names the active view by its title.
    if (id === active) for (const listener of [...propertyListeners]) listener();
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

  /** The active view's whole title, as its tab's `title` holds it; null where none is active. */
  activeTitle: (): string | null => views.get(active ?? "")?.title.caption ?? null,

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
    for (const id of views.keys()) {
      const probe = workspace.probe(id);
      if (probe) found[id] = probe;
    }
    return found;
  },

  /** The view's probe; undefined where the view is not mounted, gives none, or its probe throws. */
  probe(id: string): Record<string, unknown> | undefined {
    try {
      return views.get(id)?.handle?.probe?.();
    } catch {
      return undefined;
    }
  },

  /** The drawings of every view shown, in the dock or outside it; a view whose `drawings` throws gives none. */
  drawings(): Drawing[] {
    const shown: [string, ViewHandle][] = [];
    for (const [id, widget] of views) if (widget.handle !== null && widget.isVisible) shown.push([id, widget.handle]);
    for (const [id, { element, handle }] of embeddedHandles) {
      if (element.isConnected && element.getClientRects().length > 0) shown.push([id, handle]);
    }
    return shown.flatMap(([id, handle]) => {
      try {
        return handle.drawings?.() ?? [];
      } catch (error) {
        console.error(`${id}: its drawings failed`, error);
        return [];
      }
    });
  },

  /** The view's measure `name`, found now; undefined where the view is not mounted or has no measure of that name. */
  measure(id: string, name: string): unknown {
    const measures = views.get(id)?.handle?.measures;
    return measures && Object.hasOwn(measures, name) ? measures[name]() : undefined;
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

  /** How many areas stand one under the other, by which a page that scrolls gives the view area its height. */
  rows(): number {
    return rowsOf(dock.saveLayout().main);
  },

  /** Whether the areas stand in a narrow window's column, each over its whole width. */
  stacked: narrow,

  /** Run a suite's own layout, whose areas are arranged as in a wide window and then stand as this window has them. */
  async layingOut(layOut: () => void | Promise<void>): Promise<void> {
    layingOut += 1;
    widthChanged();
    try {
      await layOut();
    } finally {
      layingOut -= 1;
      widthChanged();
    }
  },

  /**
   * Whether the active view can be split off in `direction`: it shares its area with another view, which the split
   * leaves there, and in a column no two areas stand side by side.
   */
  canSplit(direction: "right" | "down"): boolean {
    if (direction === "right" && narrow()) return false;
    const widget = views.get(active ?? "");
    const found = widget ? barOf(widget) : null;
    return found?.bar.titles.some((title) => title.owner !== widget) === true;
  },

  /**
   * Move the active view into a new area beside its own, to the right or below, or beside the area of the open view
   * `of`; false where it is alone in its area or none is active, or to the right in a column. `share` is the part of the area split it takes, half
   * where absent.
   */
  split(direction: "right" | "down", of?: string, share?: number): boolean {
    if (direction === "right" && narrow()) return false;
    const widget = views.get(active ?? "");
    const found = widget ? barOf(widget) : null;
    if (!widget || !found) return false;
    const named = of === undefined ? undefined : views.get(of);
    const ref =
      named !== undefined && named !== widget && inDock(named)
        ? named
        : found.bar.titles.map((title) => title.owner).find((owner) => owner !== widget);
    if (!ref) return false;
    keepingFocus(
      widget,
      () => barOf(widget)?.bar,
      () => {
        dock.addWidget(widget, { mode: direction === "right" ? "split-right" : "split-bottom", ref });
        if (share !== undefined && share > 0 && share < 1) dock.shareRoom(widget, ref, share);
        dock.selectWidget(widget);
      },
    );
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
    keepingFocus(
      widget,
      () => barOf(widget)?.bar,
      () => {
        dock.addWidget(widget, { mode: "tab-after", ref });
        dock.selectWidget(widget);
      },
    );
    return true;
  },

  /** Close the active view; false where none is active. The view its area shows next becomes the active one. */
  closeActive(): boolean {
    const widget = views.get(active ?? "");
    if (!widget || !inDock(widget)) return false;
    widget.close();
    return true;
  },

  /** Whether a view is active in the dock, which `closeActive` closes. */
  canClose(): boolean {
    const widget = views.get(active ?? "");
    return widget !== undefined && inDock(widget);
  },

  /** How many areas the dock shows. */
  areaCount(): number {
    return dock.areas().length;
  },

  /**
   * Make the view the next area shows the active one, the areas taken in the order the layout nests them and the
   * last followed by the first; false where there is one area. Focus in the dock moves to that area's tab.
   */
  nextGroup(): boolean {
    const bars = dock.areas();
    if (bars.length < 2) return false;
    const widget = views.get(active ?? "");
    const at = widget ? bars.findIndex((bar) => bar.titles.includes(widget.title)) : -1;
    const bar = bars[(at + 1) % bars.length];
    const owner = bar.currentTitle?.owner;
    if (!(owner instanceof ViewWidget)) return false;
    dock.selectWidget(owner);
    setActive(owner.context.id);
    if (dock.node.contains(document.activeElement)) focusTab(bar);
    return true;
  },

  /**
   * Maximise the active view's area, so that it fills the dock and the other areas wait, or restore the areas
   * where one is maximised; false where there is one area and none is maximised.
   */
  maximise(): boolean {
    const widget = views.get(active ?? "");
    if (maximised !== null) {
      if (widget) keepingFocus(widget, () => barOf(widget)?.bar, restoreAreas);
      else restoreAreas();
      return true;
    }
    const found = widget && inDock(widget) ? barOf(widget) : null;
    const tree = saveShown();
    const path = widget && tree ? pathTo(tree, widget.context.id) : null;
    if (!widget || !found || !tree || path === null || path.length === 0) return false;
    const widgets = found.bar.titles.map((title) => title.owner);
    const currentIndex = found.bar.currentIndex;
    maximised = { tree, path };
    keepingFocus(
      widget,
      () => barOf(widget)?.bar,
      () => {
        dock.restoreLayout({ main: { type: "tab-area", widgets, currentIndex } });
        dock.selectWidget(widget);
        setActive(widget.context.id);
      },
    );
    return true;
  },

  /** Whether an area is maximised. */
  maximised: (): boolean => maximised !== null,

  /** Close the other views of the active view's area; false where it holds no other. */
  closeOthers(): boolean {
    const widget = views.get(active ?? "");
    const found = widget && inDock(widget) ? barOf(widget) : null;
    const others = found ? found.bar.titles.map((title) => title.owner).filter((owner) => owner !== widget) : [];
    if (others.length === 0) return false;
    for (const other of others) other.close();
    return true;
  },

  /**
   * Close every view of the project item `item`, `<kind>/<name>`, in each suite's arrangement, as a model renamed or
   * deleted leaves the project; an area or an arrangement left with no view goes too.
   */
  forget(item: string): void {
    const gone = (id: string): boolean => parseViewId(id).subject.item === item;
    if (maximised !== null && idsOf(maximised.tree).some(gone)) restoreAreas();
    for (const [suite, tree] of [...kept]) {
      const left = graft(tree, null, null, gone);
      if (left === null) kept.delete(suite);
      else kept.set(suite, left);
    }
    workspace.close(item, new Set());
  },

  /**
   * Close each view of `item` in the dock whose id `keep` does not hold, as a node selected closes the views its tool
   * no longer names; an area left with no view goes too.
   */
  close(item: string, keep: ReadonlySet<string>): void {
    for (const widget of [...views.values()]) {
      if (inDock(widget) && itemOf(widget) === item && !keep.has(widget.context.id)) widget.dispose();
    }
    prune();
  },

  /** Make the view shown by the area whose tab bar holds `element` the active one; false where none holds it. */
  activateArea(element: Element): boolean {
    const bar = [...dock.tabBars()].find((each) => each.node.contains(element));
    const owner = bar?.currentTitle?.owner;
    if (!(owner instanceof ViewWidget)) return false;
    dock.selectWidget(owner);
    setActive(owner.context.id);
    return true;
  },

  /** Focus the active view's tab; false where none is active. */
  focusActive(): boolean {
    const widget = views.get(active ?? "");
    const found = widget && inDock(widget) ? barOf(widget) : null;
    if (!found) return false;
    focusTab(found.bar);
    return true;
  },

  /** Listen for an area's menu button pressed, which the frame answers with the area's menu. */
  onMenu: (listener: (button: HTMLButtonElement) => void): (() => void) => dock.onMenu(listener),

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
