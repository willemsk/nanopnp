// The dock: Lumino's DockPanel with its accessibility repaired through its own renderers, and its layout
// read and written as the project file's tree of view ids. Nothing of Lumino is patched.
//   - A tab names the panel it controls; its close icon is hidden, and Delete on the tab closes it.
//   - A split handle is a named, focusable separator with its orientation and value, moved by the arrows.

import { type DockLayout, DockPanel, TabBar, type Widget } from "@lumino/widgets";

/** A tab area of the saved tree: its views' ids in order, and the index of the one shown. */
export interface SavedTabs {
  tabs: string[];
  current: number;
}

/** A split of the saved tree: its areas side by side (`horizontal`) or stacked, and each one's share. */
export interface SavedSplit {
  split: "horizontal" | "vertical";
  children: SavedArea[];
  sizes: number[];
}

export type SavedArea = SavedTabs | SavedSplit;

/** How far an arrow moves a separator, in pixels; with Shift, four times as far. */
const STEP = 16;

class TabRenderer extends TabBar.Renderer {
  createTabARIA(data: TabBar.IRenderData<Widget>) {
    return {
      ...super.createTabARIA(data),
      "aria-controls": data.title.owner.id,
      ...(data.title.closable ? { "aria-keyshortcuts": "Delete" } : {}),
    };
  }

  renderCloseIcon(data: TabBar.IRenderData<Widget>) {
    const icon = super.renderCloseIcon(data);
    return { ...icon, attrs: { ...icon.attrs, "aria-hidden": "true" } } as typeof icon;
  }
}

const tabRenderer = new TabRenderer();

class Renderer extends DockPanel.Renderer {
  dock: Dock | null = null;

  createTabBar(document?: Document | ShadowRoot): TabBar<Widget> {
    const bar = new TabBar<Widget>({ document, renderer: tabRenderer });
    bar.addClass("lm-DockPanel-tabBar");
    bar.contentNode.setAttribute("aria-label", "Views in this area");
    return bar;
  }

  createHandle(): HTMLDivElement {
    const handle = super.createHandle();
    handle.setAttribute("role", "separator");
    handle.setAttribute("tabindex", "0");
    handle.setAttribute("aria-label", "Resize the areas");
    handle.setAttribute("aria-valuemin", "0");
    handle.setAttribute("aria-valuemax", "100");
    handle.addEventListener("keydown", (event) => {
      const across = handle.dataset.orientation === "horizontal";
      const step = event.shiftKey ? STEP * 4 : STEP;
      const moves: Record<string, number> = across
        ? { ArrowLeft: -step, ArrowRight: step }
        : { ArrowUp: -step, ArrowDown: step };
      const delta = moves[event.key];
      if (delta === undefined || this.dock === null) return;
      event.preventDefault();
      event.stopPropagation();
      this.dock.moveHandle(handle, delta);
    });
    return handle;
  }
}

/** The dock, its renderers carrying the repairs. */
export class Dock extends DockPanel {
  constructor() {
    const renderer = new Renderer();
    super({ renderer, tabsMovable: true });
    renderer.dock = this;
    this.node.addEventListener("keydown", (event) => this.closeOnDelete(event));
  }

  /** Move a separator by `delta` pixels along its split. */
  moveHandle(handle: HTMLDivElement, delta: number): void {
    (this.layout as DockLayout).moveHandle(handle, handle.offsetLeft + delta, handle.offsetTop + delta);
    this.syncHandles();
  }

  /** The separators, each with its orientation and position read back into ARIA. */
  separators(): HTMLDivElement[] {
    return [...this.handles()].filter((handle) => !handle.classList.contains("lm-mod-hidden"));
  }

  syncHandles(): void {
    const { clientWidth: width, clientHeight: height } = this.node;
    for (const handle of this.separators()) {
      const across = handle.dataset.orientation === "horizontal";
      handle.setAttribute("aria-orientation", across ? "vertical" : "horizontal");
      const at = across ? handle.offsetLeft / (width || 1) : handle.offsetTop / (height || 1);
      handle.setAttribute("aria-valuenow", String(Math.round(at * 100)));
    }
  }

  processMessage(message: Parameters<DockPanel["processMessage"]>[0]): void {
    super.processMessage(message);
    if (["resize", "update-request", "fit-request", "layout-modified"].includes(message.type)) this.syncHandles();
  }

  private closeOnDelete(event: KeyboardEvent): void {
    if (event.key !== "Delete") return;
    const tab = (event.target as HTMLElement).closest?.(".lm-TabBar-tab");
    if (!tab) return;
    for (const bar of this.tabBars()) {
      const index = [...bar.contentNode.children].indexOf(tab);
      if (index < 0 || !bar.titles[index].closable) continue;
      event.preventDefault();
      bar.titles[index].owner.close();
      const next = this.node.querySelector<HTMLElement>(".lm-TabBar-tab.lm-mod-current");
      next?.focus();
      return;
    }
  }
}

/** Write the dock's layout as the saved tree, each widget named by `idOf`; null where it holds none. */
export function saveTree(dock: DockPanel, idOf: (widget: Widget) => string | null): SavedArea | null {
  const walk = (area: DockLayout.AreaConfig): SavedArea | null => {
    if (area.type === "tab-area") {
      const tabs = area.widgets.map(idOf);
      const kept = tabs.filter((id): id is string => id !== null);
      if (kept.length === 0) return null;
      const shown = tabs[area.currentIndex];
      return { tabs: kept, current: Math.max(0, shown ? kept.indexOf(shown) : 0) };
    }
    const children: SavedArea[] = [];
    const sizes: number[] = [];
    area.children.forEach((child, index) => {
      const saved = walk(child);
      if (saved === null) return;
      children.push(saved);
      sizes.push(area.sizes[index]);
    });
    if (children.length === 0) return null;
    if (children.length === 1) return children[0];
    return { split: area.orientation, children, sizes };
  };
  const main = dock.saveLayout().main;
  return main ? walk(main) : null;
}

/**
 * Read the saved tree back into the dock, each id made a widget by `widgetOf`; an id it cannot make
 * is left out, and an area left empty with it.
 */
export function restoreTree(dock: DockPanel, tree: SavedArea, widgetOf: (id: string) => Widget | null): void {
  const walk = (area: SavedArea): DockLayout.AreaConfig | null => {
    if ("tabs" in area) {
      const widgets = area.tabs.map(widgetOf).filter((widget): widget is Widget => widget !== null);
      if (widgets.length === 0) return null;
      const shown = widgetOf(area.tabs[area.current] ?? "");
      const currentIndex = Math.max(0, shown ? widgets.indexOf(shown) : 0);
      return { type: "tab-area", widgets, currentIndex };
    }
    const children: DockLayout.AreaConfig[] = [];
    const sizes: number[] = [];
    area.children.forEach((child, index) => {
      const made = walk(child);
      if (made === null) return;
      children.push(made);
      sizes.push(area.sizes[index] ?? 1);
    });
    if (children.length === 0) return null;
    if (children.length === 1) return children[0];
    return { type: "split-area", orientation: area.split, children, sizes };
  };
  const main = walk(tree);
  if (main !== null) dock.restoreLayout({ main });
}
