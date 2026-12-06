// The dock's accessibility gaps, closed through Lumino's own renderers and a little code around
// them; nothing of Lumino is patched.
//   1. A tab names the panel it controls (aria-controls); the panel is a tabpanel labelled by its tab.
//   2. The close icon is hidden from assistive technology; Delete on a focused tab closes it.
//   3. A split handle is a named, focusable separator with an orientation and a value, moved by arrows.
//   4. Tab follows the groups as the layout nests them, each tab before its panel, whatever the
//      document order Lumino gives them (WCAG 2.4.3).
//   5. A press on a tab makes it current on release over it, not on the press (WCAG 2.5.2).

import { DockLayout, DockPanel, TabBar, Title, Widget } from "@lumino/widgets";
import type { VirtualElement } from "@lumino/virtualdom";
import { h } from "@lumino/virtualdom";

class TabRenderer extends TabBar.Renderer {
  createTabARIA(data: TabBar.IRenderData<Widget>) {
    return {
      ...super.createTabARIA(data),
      "aria-controls": data.title.owner.id,
      ...(data.title.closable ? { "aria-keyshortcuts": "Delete" } : {}),
    };
  }
  renderCloseIcon(): VirtualElement {
    return h.div({ className: "lm-TabBar-tabCloseIcon", "aria-hidden": "true" });
  }
}

const tabs = new TabRenderer();

/** The id Lumino gives the tab of a title; one renderer serves every tab bar, so it is stable across moves. */
export const tabId = (title: Title<Widget>): string => tabs.createTabKey({ title } as TabBar.IRenderData<Widget>);

const currentIndex = Object.getOwnPropertyDescriptor(TabBar.prototype, "currentIndex")!;

/**
 * Lumino 2.11.0 makes a pressed tab current on `pointerdown`, before the release (WCAG 2.5.2). This
 * bar holds the change the press asks for and makes it on a release over the pressed tab, wherever a
 * drag of it moved it; a release elsewhere, or Escape, leaves the current tab as it was. Keys and code
 * set the current tab at once, as before.
 */
class PressedTabBar extends TabBar<Widget> {
  private pressing = false;
  private held: { title: Title<Widget>; tab: Element } | null = null;

  get currentIndex(): number {
    return currentIndex.get!.call(this);
  }
  set currentIndex(value: number) {
    if (this.pressing) {
      const tab = this.contentNode.children[value];
      this.held = value !== this.currentIndex && tab ? { title: this.titles[value], tab } : null;
    } else currentIndex.set!.call(this, value);
  }

  handleEvent(event: Event): void {
    if (event.type === "pointerdown") {
      this.held = null;
      this.pressing = true;
      try {
        super.handleEvent(event);
      } finally {
        this.pressing = false;
      }
      return;
    }
    const held = this.held;
    if (held && event.type === "pointerup") {
      this.held = null;
      const { clientX: x, clientY: y } = event as PointerEvent;
      const at = held.tab.getBoundingClientRect();
      const over = x >= at.left && x < at.right && y >= at.top && y < at.bottom;
      super.handleEvent(event);
      // A drag within the bar moves the title on a timer; the current title follows it there.
      if (over && this.titles.includes(held.title)) {
        this.currentTitle = held.title;
        held.title.owner.activate();
      }
      return;
    }
    super.handleEvent(event);
    if (held && event.type === "keydown" && !(this as unknown as { _dragData: unknown })._dragData) this.held = null;
  }
}

const STEP = 16;

class DockRenderer extends DockPanel.Renderer {
  dock: DockPanel | null = null;
  createTabBar(document?: Document | ShadowRoot): TabBar<Widget> {
    const bar = new PressedTabBar({ document, renderer: tabs });
    bar.addClass("lm-DockPanel-tabBar");
    bar.contentNode.setAttribute("aria-label", "Views in this group");
    return bar;
  }
  createHandle(): HTMLDivElement {
    const handle = super.createHandle();
    Object.entries({ role: "separator", tabindex: "0", "aria-label": "Resize the groups", "aria-valuemin": "0", "aria-valuemax": "100" })
      .forEach(([name, value]) => handle.setAttribute(name, value));
    handle.addEventListener("keydown", (event) => {
      const across = handle.dataset.orientation === "horizontal";
      const delta = { ArrowLeft: across ? -STEP : 0, ArrowRight: across ? STEP : 0, ArrowUp: across ? 0 : -STEP, ArrowDown: across ? 0 : STEP }[event.key];
      if (!delta || !this.dock) return;
      event.preventDefault();
      event.stopPropagation();
      const d = event.shiftKey ? delta * 4 : delta;
      (this.dock.layout as DockLayout).moveHandle(handle, handle.offsetLeft + d, handle.offsetTop + d);
    });
    return handle;
  }
}

/** Lumino sets a handle's orientation and position when it lays out; read them back into ARIA after. */
export function syncHandles(dock: DockPanel): void {
  const { clientWidth: width, clientHeight: height } = dock.node;
  for (const handle of dock.node.querySelectorAll<HTMLElement>(":scope > .lm-DockPanel-handle")) {
    const across = handle.dataset.orientation === "horizontal";
    handle.setAttribute("aria-orientation", across ? "vertical" : "horizontal");
    const at = across ? handle.offsetLeft / (width || 1) : handle.offsetTop / (height || 1);
    handle.setAttribute("aria-valuenow", String(Math.round(at * 100)));
  }
}

/**
 * Move each separator on an edge of a widget's group by `delta` px, outward where positive: the
 * separator's drag, by a single press of a command (WCAG 2.5.7). Lumino keeps every handle of the
 * dock on its node, so the edges are found by position. Returns the number of separators moved.
 */
export function resizeGroup(dock: DockPanel, widget: Widget, bar: TabBar<Widget> | undefined, delta: number): number {
  const a = widget.node.getBoundingClientRect();
  const b = bar?.node.getBoundingClientRect() ?? a;
  const box = { left: Math.min(a.left, b.left), right: Math.max(a.right, b.right), top: Math.min(a.top, b.top), bottom: Math.max(a.bottom, b.bottom) };
  const near = (x: number, y: number) => Math.abs(x - y) <= 12;
  let moved = 0;
  for (const handle of dock.node.querySelectorAll<HTMLDivElement>(":scope > .lm-DockPanel-handle")) {
    if (handle.classList.contains("lm-mod-hidden") || handle.offsetWidth === 0) continue;
    const r = handle.getBoundingClientRect();
    let d = 0;
    if (handle.dataset.orientation === "horizontal" && r.bottom > box.top && r.top < box.bottom) {
      d = near(r.left, box.right) ? delta : near(r.right, box.left) ? -delta : 0;
    } else if (handle.dataset.orientation === "vertical" && r.right > box.left && r.left < box.right) {
      d = near(r.top, box.bottom) ? delta : near(r.bottom, box.top) ? -delta : 0;
    }
    if (!d) continue;
    (dock.layout as DockLayout).moveHandle(handle, handle.offsetLeft + d, handle.offsetTop + d);
    moved++;
  }
  return moved;
}

/** Delete on a focused tab closes its view, the close icon's keyboard path. */
function closeOnDelete(dock: DockPanel, event: KeyboardEvent): void {
  if (event.key !== "Delete") return;
  const tab = (event.target as HTMLElement).closest?.(".lm-TabBar-tab");
  for (const bar of dock.tabBars()) {
    const index = [...bar.contentNode.children].indexOf(tab as Element);
    if (index < 0 || !bar.titles[index].closable) continue;
    event.preventDefault();
    bar.titles[index].owner.close();
    // Focus stays in the dock: on the tab now current in this group, or, where the group closed, on any group's.
    const next = !bar.isDisposed && bar.currentIndex >= 0 ? bar.contentNode.children[bar.currentIndex] : dock.node.querySelector(".lm-TabBar-tab.lm-mod-current");
    (next as HTMLElement | null)?.focus();
    return;
  }
}

const FOCUSABLE = "a[href], button:not([disabled]), input:not([disabled]):not([type=hidden]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex='-1'])";

/** The elements Tab stops at under `root`, in document order: rendered, not `visibility: hidden` (Mol*
 *  hides some of its buttons so), and not in an inert subtree. */
const tabbables = (root: ParentNode): HTMLElement[] =>
  [...root.querySelectorAll<HTMLElement>(FOCUSABLE)].filter((element) => element.checkVisibility({ visibilityProperty: true }) && !element.closest("[inert]"));

type Box = { left: number; right: number; top: number; bottom: number };
const union = (boxes: Box[]): Box | null =>
  boxes.length ? { left: Math.min(...boxes.map((b) => b.left)), right: Math.max(...boxes.map((b) => b.right)), top: Math.min(...boxes.map((b) => b.top)), bottom: Math.max(...boxes.map((b) => b.bottom)) } : null;

/** The separator of a split of `orientation` that lies between the boxes of two neighbouring children. */
function parting(handles: HTMLElement[], orientation: string, a: Box, b: Box): HTMLElement | undefined {
  return handles.find((handle) => {
    if (handle.dataset.orientation !== orientation) return false;
    const r = handle.getBoundingClientRect();
    return orientation === "horizontal"
      ? r.left >= a.right - 2 && r.right <= b.left + 2 && r.bottom > Math.min(a.top, b.top) && r.top < Math.max(a.bottom, b.bottom)
      : r.top >= a.bottom - 2 && r.bottom <= b.top + 2 && r.right > Math.min(a.left, b.left) && r.left < Math.max(a.right, b.right);
  });
}

/**
 * The dock's keyboard order: the groups as Lumino's layout tree nests them, each group its tab bar's
 * stop and then its current panel's, and between two neighbours the separator that parts them. Lumino
 * puts a later group's panel before its tab bar in the document, so the document's order is not this.
 */
export function focusOrder(dock: DockPanel): HTMLElement[] {
  const bars = [...dock.tabBars()];
  const handles = tabbables(dock.node).filter((element) => element.classList.contains("lm-DockPanel-handle"));
  const walk = (area: DockLayout.AreaConfig): { box: Box | null; items: HTMLElement[] } => {
    if (area.type === "tab-area") {
      const bar = bars.find((b) => area.widgets.some((widget) => b.titles.includes(widget.title)));
      if (!bar) return { box: null, items: [] };
      const panel = bar.currentTitle?.owner.node;
      return {
        box: union([bar.node, ...(panel ? [panel] : [])].map((element) => element.getBoundingClientRect())),
        items: [...tabbables(bar.node), ...(panel ? tabbables(panel) : [])],
      };
    }
    const items: HTMLElement[] = [];
    const boxes: Box[] = [];
    let before: Box | null = null;
    for (const part of area.children.map(walk)) {
      const handle = before && part.box ? parting(handles, area.orientation, before, part.box) : undefined;
      if (handle) items.push(handle);
      items.push(...part.items);
      if (part.box) boxes.push((before = part.box));
    }
    return { box: union(boxes), items };
  };
  const main = dock.saveLayout().main;
  return main ? walk(main).items : [];
}

/**
 * Tab and Shift+Tab follow `focusOrder` in the dock, and leave it for the elements before and after
 * it in the document; Tab from outside enters it at its first stop, Shift+Tab at its last (WCAG 2.4.3).
 * A focused element that is no stop of the order, such as a canvas a library focused, is left to the
 * browser, whose next stop is one of the order's.
 */
function followOrder(dock: DockPanel, event: KeyboardEvent): void {
  if (event.key !== "Tab" || event.altKey || event.ctrlKey || event.metaKey || event.defaultPrevented) return;
  const active = document.activeElement as HTMLElement | null;
  if (!active) return;
  const back = event.shiftKey;
  const order = focusOrder(dock);
  // The stops to try, nearest first: one that refuses the focus is passed over, never looped on.
  let ahead: HTMLElement[] = [];
  if (dock.node.contains(active)) {
    const at = order.indexOf(active);
    if (at < 0) return;
    const outside = tabbables(document).filter((element) => !dock.node.contains(element));
    const side = back ? Node.DOCUMENT_POSITION_PRECEDING : Node.DOCUMENT_POSITION_FOLLOWING;
    const beside = outside.filter((element) => dock.node.compareDocumentPosition(element) & side);
    const exit = back ? [...beside.reverse(), ...outside.reverse()] : [...beside, ...outside];
    ahead = [...(back ? order.slice(0, at).reverse() : order.slice(at + 1)), ...exit];
  } else {
    const all = tabbables(document);
    const at = all.indexOf(active);
    const native = at < 0 ? undefined : all[back ? at - 1 : at + 1];
    if (native && dock.node.contains(native)) ahead = back ? [...order].reverse() : order;
  }
  if (!ahead.length) return;
  event.preventDefault();
  for (const next of ahead) {
    next.focus();
    if (document.activeElement === next) return;
  }
}

/** A DockPanel whose renderers carry the repairs. */
export class AccessibleDock extends DockPanel {
  constructor() {
    const renderer = new DockRenderer();
    super({ renderer, tabsMovable: true });
    renderer.dock = this;
    this.node.addEventListener("keydown", (event) => closeOnDelete(this, event));
    // On the document, in capture: Tab into the dock from outside is followed too.
    document.addEventListener("keydown", (event) => followOrder(this, event), true);
  }
  processMessage(msg: Parameters<DockPanel["processMessage"]>[0]): void {
    super.processMessage(msg);
    if (["resize", "update-request", "fit-request", "layout-modified"].includes(msg.type)) syncHandles(this);
  }
}
