// The workspace: Lumino's dock, the views in it, and their life. A view is a Lumino widget whose
// element the host hands to the plugin's mount() once; moves, splits and hidden tabs never rebuild it.

import { MessageLoop } from "@lumino/messaging";
import type { DockLayout, TabBar } from "@lumino/widgets";
import { Widget } from "@lumino/widgets";
import type { ViewContext, ViewHandle, ViewKind, ViewProperty } from "../shared/workbench-api";
import { AccessibleDock, resizeGroup, tabId } from "./dock-a11y";
import { store } from "./state";

export const mounts: Record<string, number> = {};
export const revs: Record<string, number> = {};
const kinds = new Map<string, ViewKind>();
const views = new Map<string, ViewWidget>();
const dock = new AccessibleDock();
dock.id = "workspace-dock";

class ViewWidget extends Widget {
  handle: ViewHandle | null = null;
  readonly content = document.createElement("div");
  private mounted = false;

  constructor(readonly context: ViewContext, readonly kind: ViewKind) {
    super();
    this.id = `view-${context.id.replace(/[^\w-]/g, "_")}`;
    this.title.label = kind.title(context);
    this.title.caption = `${this.title.label} (${context.id})`;
    this.title.closable = true;
    this.addClass("thin-View");
    this.node.setAttribute("role", "tabpanel");
    this.node.setAttribute("aria-labelledby", tabId(this.title));
    this.content.className = "thin-ViewContent";
    this.node.append(this.content);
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
        if (store.get().active === this.context.id) store.set({}, "properties");
      })
      .catch((error) => {
        this.content.textContent = `This view failed to open: ${error?.message ?? error}`;
        this.content.classList.add("thin-ViewError");
      });
  }
  protected onAfterShow(): void {
    // Enter on a focused tab makes it current without an activate request.
    if (barOf(this)?.node.contains(document.activeElement)) setActive(this.context.id);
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
      console.error(`${this.context.id}: resize failed`, error);
    }
  }
  dispose(): void {
    if (this.isDisposed) return;
    try {
      this.handle?.dispose();
    } catch (error) {
      console.error(`${this.context.id}: dispose failed`, error);
    }
    views.delete(this.context.id);
    super.dispose();
    if (store.get().active === this.context.id) setActive(firstVisible());
    save();
    store.set({}, "views");
  }
}

function firstVisible(): string | null {
  for (const bar of dock.tabBars()) if (bar.currentTitle) return (bar.currentTitle.owner as ViewWidget).context.id;
  return null;
}

function setActive(id: string | null): void {
  if (store.get().active !== id) store.set({ active: id }, "active");
}

const barOf = (widget: Widget): TabBar<Widget> | undefined => [...dock.tabBars()].find((bar) => bar.titles.includes(widget.title));

function tabOf(widget: Widget): HTMLElement | undefined {
  const bar = barOf(widget);
  return bar?.contentNode.children[bar.titles.indexOf(widget.title)] as HTMLElement | undefined;
}

/** Focus the tab of a view, so the keyboard follows it. Lumino renders tabs on the next message loop turn. */
function focusTab(widget: Widget): void {
  MessageLoop.flush();
  tabOf(widget)?.focus();
}

function make(id: string): ViewWidget | null {
  const [kind, run, quantity] = id.split(":");
  const viewKind = kinds.get(kind);
  if (!viewKind || !run || !quantity) return null;
  const widget = new ViewWidget({ id, kind, run, quantity }, viewKind);
  views.set(id, widget);
  return widget;
}

const activeWidget = (): ViewWidget | null => views.get(store.get().active ?? "") ?? null;

// The layout as JSON: Lumino's own config with view ids in place of widgets.
type Area = { type: "tab-area"; widgets: string[]; currentIndex: number } | { type: "split-area"; orientation: string; sizes: number[]; children: Area[] };

function toJSON(area: DockLayout.AreaConfig | null): Area | null {
  if (!area) return null;
  if (area.type === "tab-area") return { type: "tab-area", widgets: area.widgets.map((w) => (w as ViewWidget).context.id), currentIndex: area.currentIndex };
  return { type: "split-area", orientation: area.orientation, sizes: [...area.sizes], children: area.children.map(toJSON) as Area[] };
}

function fromJSON(area: Area): DockLayout.AreaConfig {
  if (area.type === "tab-area") {
    const widgets = area.widgets.map(make).filter((w): w is ViewWidget => w !== null);
    return { type: "tab-area", widgets, currentIndex: Math.min(area.currentIndex, Math.max(0, widgets.length - 1)) };
  }
  return { type: "split-area", orientation: area.orientation as "horizontal" | "vertical", sizes: area.sizes, children: area.children.map(fromJSON) };
}

function save(): void {
  if (!dock.isDisposed) store.saveLayout(toJSON(dock.saveLayout().main));
}

export const workspace = {
  dock,
  attach(host: HTMLElement): void {
    Widget.attach(dock, host);
    new ResizeObserver(() => dock.update()).observe(host);
    dock.layoutModified.connect(save);
    // A handle moved by pointer or by key ends in an update, not always in a layout-modified signal.
    dock.node.addEventListener("pointerup", () => requestAnimationFrame(save));
    dock.node.addEventListener("keyup", (event) => (event.target as HTMLElement).getAttribute("role") === "separator" && requestAnimationFrame(save));
    dock.node.addEventListener("focusin", (event) => {
      const target = event.target as Node;
      for (const widget of views.values()) {
        const tab = tabOf(widget);
        if (widget.node.contains(target) || (tab === target && barOf(widget)!.currentTitle === widget.title)) return setActive(widget.context.id);
      }
    });
  },

  registerKind(kind: ViewKind): void {
    if (kinds.has(kind.kind)) throw new Error(`view kind ${kind.kind} is already registered`);
    kinds.set(kind.kind, kind);
  },

  /** Rebuild the layout this tab had. Views whose kind no plugin registered are left out. */
  restore(saved: unknown): void {
    const area = (saved as Area | null) ?? null;
    if (area) dock.restoreLayout({ main: fromJSON(area) });
    const active = views.get(store.get().active ?? "");
    if (active) dock.selectWidget(active);
    setActive(active ? active.context.id : firstVisible());
    save();
  },

  open(kind: string, run: string, quantity: string): void {
    const id = `${kind}:${run}:${quantity}`;
    if (!views.has(id)) {
      const widget = make(id);
      if (!widget) throw new Error(`no view kind ${kind}`);
      const ref = activeWidget();
      dock.addWidget(widget, ref ? { mode: "tab-after", ref } : {});
    }
    workspace.activate(id);
  },

  activate(id: string): void {
    const widget = views.get(id);
    if (!widget) throw new Error(`no open view ${id}`);
    dock.activateWidget(widget);
    focusTab(widget);
  },

  active: (): ViewContext | null => activeWidget()?.context ?? null,

  /** The active view's group holds another view to split from. */
  canSplit: (): boolean => (barOf(activeWidget() ?? dock)?.titles.length ?? 0) > 1,
  split(mode: "split-right" | "split-bottom"): void {
    const widget = activeWidget();
    const ref = widget && barOf(widget)?.titles.find((t) => t.owner !== widget)?.owner;
    if (!widget || !ref) return;
    dock.addWidget(widget, { mode, ref });
    workspace.activate(widget.context.id);
  },

  canMove: (): boolean => activeWidget() !== null && [...dock.tabBars()].length > 1,
  /** The active view to the next group; a group left empty closes. */
  moveNext(): void {
    const widget = activeWidget();
    if (!widget) return;
    const bars = [...dock.tabBars()];
    const next = bars[(bars.indexOf(barOf(widget)!) + 1) % bars.length];
    dock.addWidget(widget, { mode: "tab-after", ref: next.titles[next.titles.length - 1].owner });
    workspace.activate(widget.context.id);
  },

  /** The active view's group has a separator on an edge: another group beside it. */
  canResize: (): boolean => activeWidget() !== null && [...dock.tabBars()].length > 1,
  /** Move the separators on the active view's edges by `delta` px, outward where positive. */
  resize(delta: number): void {
    const widget = activeWidget();
    if (!widget || !resizeGroup(dock, widget, barOf(widget), delta)) throw new Error("the active view has no group beside it");
    requestAnimationFrame(save);
  },

  close(): void {
    const widget = activeWidget();
    if (!widget) return;
    const bar = barOf(widget);
    widget.close();
    const next = bar && !bar.isDisposed && bar.currentTitle ? (bar.currentTitle.owner as ViewWidget) : views.get(firstVisible() ?? "");
    if (next) workspace.activate(next.context.id);
  },

  groups() {
    return [...dock.tabBars()].map((bar) => {
      const top = bar.node.getBoundingClientRect();
      const body = bar.currentTitle?.owner.node.getBoundingClientRect();
      const bottom = body ? body.bottom : top.bottom;
      return {
        id: groupIds.get(bar) ?? named(bar),
        views: bar.titles.map((t) => (t.owner as ViewWidget).context.id),
        active: bar.currentTitle ? (bar.currentTitle.owner as ViewWidget).context.id : null,
        box: [top.left, top.top, top.width, bottom - top.top].map(Math.round) as [number, number, number, number],
      };
    });
  },

  probes(): Record<string, Record<string, unknown>> {
    const out: Record<string, Record<string, unknown>> = {};
    for (const [id, widget] of views) {
      try {
        const probe = widget.handle?.probe?.();
        if (probe) out[id] = probe;
      } catch {
        /* a probe that throws reports nothing */
      }
    }
    return out;
  },

  /** The active view's numbers for the properties pane; none where it gives none or throws. */
  properties(): ViewProperty[] {
    try {
      return activeWidget()?.handle?.properties?.() ?? [];
    } catch (error) {
      console.error(`${store.get().active}: properties failed`, error);
      return [];
    }
  },

  /** The element a keyboard user lands on in the workspace: the active view's tab. */
  focusTarget(): HTMLElement | null {
    const widget = activeWidget();
    return (widget && tabOf(widget)) ?? null;
  },
};

const groupIds = new WeakMap<object, string>();
let groupCount = 0;
function named(bar: object): string {
  const id = `group-${++groupCount}`;
  groupIds.set(bar, id);
  return id;
}
