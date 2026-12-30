// The dock: Lumino's DockPanel with its accessibility repaired through its own renderers, and its layout
// read and written as the project file's tree of view ids. No private member of Lumino is touched, and one fault of
// it is mended by a patch file that every install applies: the places of a drag in a bar that is scrolled
// (web/patches/, REV-8.16-3).
//   - A tab names the panel it controls; its close mark is hidden from a screen reader, and Delete on the tab closes it.
//   - A split handle is a named, focusable separator with its orientation and value, moved by the arrows.
//   - A pressed tab becomes current on a release over it, not on the press (WCAG 2.5.2).
//   - Each tab bar ends in a button that opens its area's menu, which the frame draws.
//   - Tab follows the areas as the layout nests them, each tab before its panel and the separator between two
//     neighbours, whatever the document order Lumino gives them (WCAG 2.4.3).

import { ConflatableMessage, type Message, MessageLoop } from "@lumino/messaging";
import { type DockLayout, DockPanel, TabBar, type Title, Widget } from "@lumino/widgets";
import { iconNode } from "../frame/icons";

/** A tab area of the saved tree: its views' ids in order, and the index of the one shown. */
interface SavedTabs {
  tabs: string[];
  current: number;
}

/** A split of the saved tree: its areas side by side (`horizontal`) or stacked, and each one's share. */
interface SavedSplit {
  split: "horizontal" | "vertical";
  children: SavedArea[];
  sizes: number[];
}

export type SavedArea = SavedTabs | SavedSplit;

/** How far an arrow moves a separator, in pixels; with Shift, four times as far. */
const STEP = 16;

/** The name of the button that ends each tab bar and opens its area's menu. */
export const AREA_MENU = "Arrange this area";

/** Focus the current tab of a bar, which the bar first draws: a tab just closed or moved is not the one focused. */
export function focusTab(bar: TabBar<Widget>): void {
  MessageLoop.sendMessage(bar, Widget.Msg.UpdateRequest);
  const tab = bar.contentNode.children[bar.currentIndex];
  if (tab instanceof HTMLElement) tab.focus();
}

/**
 * Close, move or maximise a view by `change`, and focus the tab that `bar` then names where the focus was on the view
 * or on its area's tabs, which are drawn anew: it would else fall to the page (WCAG 2.2 2.4.3). A dialog that holds
 * the focus, as the palette, gives it back a frame after it closes, to a tab the change has replaced.
 */
export function keepingFocus(view: Widget, bar: () => TabBar<Widget> | undefined, change: () => void): void {
  const focused = document.activeElement;
  const held = view.node.contains(focused) || (bar()?.node.contains(focused) ?? false);
  const inDialog = focused?.closest("[role='dialog']") != null;
  change();
  const give = (): void => {
    const to = bar();
    if (to) focusTab(to);
  };
  if (held) {
    if (!view.node.contains(document.activeElement)) give();
  } else if (inDialog) {
    requestAnimationFrame(() =>
      requestAnimationFrame(() => {
        if (document.activeElement === document.body) give();
      }),
    );
  }
}

class TabRenderer extends TabBar.Renderer {
  createTabARIA(data: TabBar.IRenderData<Widget>) {
    return {
      ...super.createTabARIA(data),
      "aria-controls": data.title.owner.id,
      ...(data.title.closable ? { "aria-keyshortcuts": "Delete" } : {}),
    };
  }

  // The mark is the element Lumino made: a copy of it is no `VirtualElement`, and its virtual DOM leaves it out.
  renderCloseIcon(data: TabBar.IRenderData<Widget>) {
    const icon = super.renderCloseIcon(data);
    Object.assign(icon.attrs, { "aria-hidden": "true" });
    return icon;
  }
}

const tabRenderer = new TabRenderer();

/**
 * Lumino 2.11.0 makes a pressed tab current on `pointerdown`. This bar holds the change the press asks for and
 * makes it on a release over the pressed tab, wherever a drag within the bar moved it; a release elsewhere, Escape,
 * or a drag out of the bar leaves the current tab as it was. Keys and code set the current tab at once.
 */
class PressedTabBar extends TabBar<Widget> {
  /** True while Lumino handles a `pointerdown`: the change of tab it makes then is held, not made. */
  private pressed = false;
  private held: { title: Title<Widget>; tab: Element } | null = null;
  /** The current tab last brought into the sight of a bar that scrolls. */
  private revealed: Title<Widget> | null = null;

  protected onUpdateRequest(message: Message): void {
    super.onUpdateRequest(message);
    if (this.currentTitle !== this.revealed) this.reveal();
  }

  protected onResize(message: Widget.ResizeMessage): void {
    super.onResize(message);
    this.reveal();
  }

  /** Scroll the bar alone, never the page, until the current tab is whole in it. */
  private reveal(): void {
    this.revealed = this.currentTitle;
    const content = this.contentNode;
    const tab = content.children[this.currentIndex];
    if (!tab || content.scrollWidth <= content.clientWidth) return;
    const at = tab.getBoundingClientRect(),
      bar = content.getBoundingClientRect();
    if (at.left < bar.left) content.scrollLeft -= bar.left - at.left;
    else if (at.right > bar.right) content.scrollLeft += at.right - bar.right;
  }

  get currentIndex(): number {
    return super.currentIndex;
  }

  set currentIndex(value: number) {
    if (this.pressed) {
      const tab = this.contentNode.children[value];
      this.held = value !== this.currentIndex && tab ? { title: this.titles[value], tab } : null;
    } else super.currentIndex = value;
  }

  /** Lumino's dock calls this when a tab is dragged out of the bar: the press's change is dropped. */
  releaseMouse(): void {
    this.held = null;
    super.releaseMouse();
  }

  handleEvent(event: Event): void {
    if (event.type === "pointerdown") {
      this.held = null;
      this.pressed = true;
      try {
        super.handleEvent(event);
      } finally {
        this.pressed = false;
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
      if (over && this.titles.includes(held.title)) {
        this.currentTitle = held.title;
        held.title.owner.activate();
      }
      return;
    }
    // Escape ends the press: Lumino lets the tab go, and the release that would have made it current never comes.
    if (event.type === "keydown" && (event as KeyboardEvent).key === "Escape") this.held = null;
    super.handleEvent(event);
  }
}

const FOCUSABLE =
  "a[href], button:not([disabled]), input:not([disabled]):not([type=hidden]), select:not([disabled]), " +
  "textarea:not([disabled]), [tabindex]:not([tabindex='-1'])";

/**
 * The elements Tab stops at under `root`, in document order: rendered, visible, not in an inert subtree
 * and not taken out of the order by a negative `tabindex`, as a toolbar's other buttons are.
 */
const tabbables = (root: ParentNode): HTMLElement[] =>
  [...root.querySelectorAll<HTMLElement>(FOCUSABLE)].filter(
    (element) =>
      element.tabIndex >= 0 && element.checkVisibility({ visibilityProperty: true }) && !element.closest("[inert]"),
  );

type Box = { left: number; right: number; top: number; bottom: number };

const union = (boxes: Box[]): Box | null =>
  boxes.length
    ? {
        left: Math.min(...boxes.map((box) => box.left)),
        right: Math.max(...boxes.map((box) => box.right)),
        top: Math.min(...boxes.map((box) => box.top)),
        bottom: Math.max(...boxes.map((box) => box.bottom)),
      }
    : null;

/** The separator of a split of `orientation` that lies between the boxes of two neighbouring areas. */
function parting(handles: HTMLElement[], orientation: string, a: Box, b: Box): HTMLElement | undefined {
  return handles.find((handle) => {
    if (handle.dataset.orientation !== orientation) return false;
    const at = handle.getBoundingClientRect();
    return orientation === "horizontal"
      ? at.left >= a.right - 2 &&
          at.right <= b.left + 2 &&
          at.bottom > Math.min(a.top, b.top) &&
          at.top < Math.max(a.bottom, b.bottom)
      : at.top >= a.bottom - 2 &&
          at.bottom <= b.top + 2 &&
          at.right > Math.min(a.left, b.left) &&
          at.left < Math.max(a.right, b.right);
  });
}

class Renderer extends DockPanel.Renderer {
  dock: Dock | null = null;

  createTabBar(document?: Document | ShadowRoot): TabBar<Widget> {
    const bar = new PressedTabBar({ document, renderer: tabRenderer });
    bar.addClass("lm-DockPanel-tabBar");
    bar.contentNode.setAttribute("aria-label", "Views in this area");
    // The area's menu ends its bar; a press outside the tabs is no press of a tab, so Lumino passes it by.
    const menu = bar.node.ownerDocument.createElement("button");
    menu.type = "button";
    menu.className = "np-Button np-Quiet np-IconButton np-TabMenu";
    menu.setAttribute("aria-label", AREA_MENU);
    menu.setAttribute("aria-haspopup", "menu");
    menu.setAttribute("aria-expanded", "false");
    menu.title = AREA_MENU;
    const icon = iconNode("more", 16);
    if (icon) menu.append(icon);
    menu.addEventListener("click", () => this.dock?.askMenu(menu));
    bar.node.append(menu);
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
  private readonly menuListeners = new Set<(button: HTMLButtonElement) => void>();
  /** Whether the areas stand in one column, where a dragged tab lands above, below or in an area, never beside one. */
  inColumn: () => boolean = () => false;

  constructor() {
    const renderer = new Renderer();
    super({ renderer, tabsMovable: true });
    renderer.dock = this;
    this.node.addEventListener("keydown", (event) => this.closeOnDelete(event));
    // On the document, in capture: Tab into the dock from outside is followed too.
    document.addEventListener("keydown", (event) => this.followOrder(event), true);
  }

  /**
   * Lumino places a dragged tab by the pointer: near the left or right edge of the dock or of an area, beside it. In a
   * column the pointer is read at the dock's middle, near neither edge, so that its height alone places the tab, and the
   * overlay shows that place.
   */
  handleEvent(event: Event): void {
    if ((event.type === "lm-dragover" || event.type === "lm-drop") && this.inColumn()) {
      const { left, width } = this.node.getBoundingClientRect();
      Object.defineProperty(event, "clientX", { value: left + width / 2, configurable: true });
    }
    super.handleEvent(event);
  }

  /** Listen for an area's menu button pressed; returns what stops listening. */
  onMenu(listener: (button: HTMLButtonElement) => void): () => void {
    this.menuListeners.add(listener);
    return () => void this.menuListeners.delete(listener);
  }

  /** Tell the listeners that an area's menu button was pressed. */
  askMenu(button: HTMLButtonElement): void {
    for (const listener of [...this.menuListeners]) listener(button);
  }

  /** The tab bars in the order Lumino's layout tree nests their areas, which `focusOrder` follows too. */
  areas(): TabBar<Widget>[] {
    const bars = [...this.tabBars()];
    const walk = (area: DockLayout.AreaConfig): TabBar<Widget>[] =>
      area.type === "tab-area"
        ? bars.filter((bar) => area.widgets.some((widget) => bar.titles.includes(widget.title))).slice(0, 1)
        : area.children.flatMap(walk);
    const main = this.saveLayout().main;
    return main ? walk(main) : [];
  }

  /**
   * The dock's keyboard order: the areas as Lumino's layout tree nests them, each area its tab bar's stop and then
   * its current panel's, and between two neighbours the separator that parts them.
   */
  focusOrder(): HTMLElement[] {
    const bars = [...this.tabBars()];
    const handles = tabbables(this.node).filter((element) => element.classList.contains("lm-DockPanel-handle"));
    const walk = (area: DockLayout.AreaConfig): { box: Box | null; items: HTMLElement[] } => {
      if (area.type === "tab-area") {
        const bar = bars.find((each) => area.widgets.some((widget) => each.titles.includes(widget.title)));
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
        if (part.box) {
          boxes.push(part.box);
          before = part.box;
        }
      }
      return { box: union(boxes), items };
    };
    const main = this.saveLayout().main;
    return main ? walk(main).items : [];
  }

  /**
   * Tab and Shift+Tab follow `focusOrder` in the dock and leave it for the stops before and after it in the
   * document; Tab from outside enters it at its first stop, Shift+Tab at its last. A focused element that is no
   * stop of the order, such as a canvas a view focused, is left to the browser, and so is a dock a dialog hides.
   */
  private followOrder(event: KeyboardEvent): void {
    if (event.key !== "Tab" || event.altKey || event.ctrlKey || event.metaKey || event.defaultPrevented) return;
    const active = document.activeElement as HTMLElement | null;
    if (!active || !this.isAttached || this.node.closest("[aria-hidden='true'], [inert]")) return;
    if (active.closest("[aria-modal='true']")) return;
    const back = event.shiftKey;
    const order = this.focusOrder();
    // The stops to try, nearest first: one that refuses the focus is passed over, never looped on.
    let ahead: HTMLElement[] = [];
    if (this.node.contains(active)) {
      const at = order.indexOf(active);
      if (at < 0) return;
      const outside = tabbables(document).filter((element) => !this.node.contains(element));
      const side = back ? Node.DOCUMENT_POSITION_PRECEDING : Node.DOCUMENT_POSITION_FOLLOWING;
      const beside = outside.filter((element) => this.node.compareDocumentPosition(element) & side);
      const exit = back ? [...beside.reverse(), ...outside.reverse()] : [...beside, ...outside];
      ahead = [...(back ? order.slice(0, at).reverse() : order.slice(at + 1)), ...exit];
    } else {
      const all = tabbables(document);
      const at = all.indexOf(active);
      const native = at < 0 ? undefined : all[back ? at - 1 : at + 1];
      if (native && this.node.contains(native)) ahead = back ? [...order].reverse() : order;
    }
    if (!ahead.length) return;
    event.preventDefault();
    for (const next of ahead) {
      next.focus();
      if (document.activeElement === next) return;
    }
  }

  /**
   * Move a separator by `delta` pixels along its split, and report the layout modified, as Lumino's own drag does on
   * release and its layout's `moveHandle` does not: the workspace is saved on that report.
   */
  moveHandle(handle: HTMLDivElement, delta: number): void {
    (this.layout as DockLayout).moveHandle(handle, handle.offsetLeft + delta, handle.offsetTop + delta);
    // Laid out now: the layout read before Lumino's own update, as `saveLayout` does, holds the sizes before the move.
    MessageLoop.sendMessage(this, Widget.Msg.UpdateRequest);
    MessageLoop.postMessage(this, new ConflatableMessage("layout-modified"));
  }

  /**
   * Grow the area that shows `widget` by `delta` pixels, or shrink it by a negative one, through its separator on
   * the right or below, else on the left or above: a drag's single-pointer path. False where it has none.
   */
  growArea(widget: Widget, delta: number): boolean {
    const bar = [...this.tabBars()].find((each) => each.titles.includes(widget.title));
    if (!bar) return false;
    const head = bar.node.getBoundingClientRect();
    const area = {
      left: head.left,
      right: head.right,
      top: head.top,
      bottom: widget.node.getBoundingClientRect().bottom,
    };
    const near = (a: number, b: number): boolean => Math.abs(a - b) <= 8;
    const sides = [
      ["right", 1],
      ["bottom", 1],
      ["left", -1],
      ["top", -1],
    ] as const;
    for (const [side, sign] of sides) {
      const handle = this.separators().find((each) => {
        const at = each.getBoundingClientRect();
        if (side === "right" || side === "left") {
          const edge = side === "right" ? at.left : at.right;
          return (
            each.dataset.orientation === "horizontal" &&
            at.top < area.bottom &&
            at.bottom > area.top &&
            near(edge, area[side])
          );
        }
        const edge = side === "bottom" ? at.top : at.bottom;
        return (
          each.dataset.orientation === "vertical" &&
          at.left < area.right &&
          at.right > area.left &&
          near(edge, area[side])
        );
      });
      if (handle) {
        this.moveHandle(handle, sign * delta);
        return true;
      }
    }
    return false;
  }

  /** Give the area that shows `widget` the `share` of the room it and `other`'s area, split from one another, take. */
  shareRoom(widget: Widget, other: Widget, share: number): void {
    // A view just moved is laid out in the message loop's next turn: its area is measured after it.
    MessageLoop.flush();
    const boxOf = (shown: Widget): Box | null => {
      const bar = [...this.tabBars()].find((each) => each.titles.includes(shown.title));
      if (!bar) return null;
      const { left, right, top } = bar.node.getBoundingClientRect();
      return { left, right, top, bottom: shown.node.getBoundingClientRect().bottom };
    };
    const [before, own] = [boxOf(other), boxOf(widget)];
    if (before === null || own === null) return;
    const across = own.left >= before.right;
    const handle = parting(this.separators(), across ? "horizontal" : "vertical", before, own);
    const [had, taken] = across
      ? [before.right - before.left, own.right - own.left]
      : [before.bottom - before.top, own.bottom - own.top];
    if (handle === undefined) return;
    this.moveHandle(handle as HTMLDivElement, Math.round(taken - (had + taken) * share));
    // The move is laid out here too: what the caller asks of the dock next would set the halves back.
    MessageLoop.flush();
  }

  /** Give the areas of a column the same height each. */
  evenColumn(): void {
    // An area made or gone, and a height the page has just given, are laid out first: the areas are measured after it.
    MessageLoop.flush();
    MessageLoop.sendMessage(this, Widget.Msg.UpdateRequest);
    const bars = this.areas();
    const handles = this.separators().sort((one, other) => one.offsetTop - other.offsetTop);
    const last = bars.at(-1)?.currentTitle?.owner.node;
    if (last === undefined || handles.length !== bars.length - 1) return;
    const top = bars[0].node.offsetTop;
    const parted = handles.reduce((sum, each) => sum + each.offsetHeight, 0);
    const each = (last.offsetTop + last.offsetHeight - top - parted) / bars.length;
    let at = top;
    for (const handle of handles) {
      at += each;
      (this.layout as DockLayout).moveHandle(handle, handle.offsetLeft, Math.round(at));
      MessageLoop.sendMessage(this, Widget.Msg.UpdateRequest);
      at += handle.offsetHeight;
    }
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

  /** Lay the areas out in the host's new size, each split keeping its areas' shares of it. */
  resized(): void {
    MessageLoop.postMessage(this, new ConflatableMessage("host-resized"));
  }

  /** Each split's shares as the last size was given them, and those its whole pixels left. */
  private shares: number[][] = [];
  private laid = "";

  // Lumino takes a change of size from a split's areas alike, whatever their sizes: a short area beside a tall one
  // would lose the most of its own. The shares are set back through the handles, an outer split's before its inner's.
  private keepShares(): void {
    const { clientWidth, clientHeight } = this.node;
    // A host out of sight has no size to share, and keeps the shares it had.
    if (clientWidth === 0 || clientHeight === 0) return;
    const before = sharesOf(this.saveLayout().main);
    MessageLoop.sendMessage(this, Widget.Msg.UpdateRequest);
    // What the last size left, in whole pixels, stands for the shares it was given: they do not drift with each size.
    if (JSON.stringify(before) !== this.laid) this.shares = before;
    const { main } = this.saveLayout();
    if (main === null) return;
    const shares = [...this.shares];
    const { paddingLeft, paddingTop, paddingRight, paddingBottom } = getComputedStyle(this.node);
    const [left, top] = [Number.parseFloat(paddingLeft), Number.parseFloat(paddingTop)];
    const layout = this.layout as DockLayout;
    // Listed as the tree is walked here: a split's own handles, the last one unused, then its children's.
    const handles = [...this.handles()];
    const walk = (area: DockLayout.AreaConfig, x: number, y: number, width: number, height: number): void => {
      if (area.type === "tab-area") return;
      const own = handles.splice(0, area.children.length);
      const sizes = shares.shift() ?? area.sizes;
      const across = area.orientation === "horizontal";
      const room = (across ? width : height) - this.spacing * (area.children.length - 1);
      let at = across ? x : y;
      const boxes = sizes.map((share, index): [number, number, number, number] => {
        const [start, taken] = [at, share * room];
        at += taken;
        const handle = own[index];
        if (index < own.length - 1 && Math.abs((across ? handle.offsetLeft : handle.offsetTop) - at) >= 1) {
          layout.moveHandle(handle, at, at);
          MessageLoop.sendMessage(this, Widget.Msg.UpdateRequest);
        }
        at += this.spacing;
        return across ? [start, y, taken, height] : [x, start, width, taken];
      });
      area.children.forEach((child, index) => {
        walk(child, ...boxes[index]);
      });
    };
    const width = clientWidth - left - Number.parseFloat(paddingRight);
    walk(main, left, top, width, clientHeight - top - Number.parseFloat(paddingBottom));
    this.laid = JSON.stringify(sharesOf(this.saveLayout().main));
  }

  processMessage(message: Parameters<DockPanel["processMessage"]>[0]): void {
    if (message.type === "host-resized") {
      this.keepShares();
      return;
    }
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
      return;
    }
  }
}

/** Each split's areas' shares, an outer split's before its inner's. */
function sharesOf(area: DockLayout.AreaConfig | null): number[][] {
  return area?.type === "split-area" ? [area.sizes, ...area.children.flatMap(sharesOf)] : [];
}

/** How many areas stand one under the other where the dock is split the most: 1 for one area, or for none. */
export function rowsOf(area: DockLayout.AreaConfig | null): number {
  if (area?.type !== "split-area") return 1;
  const rows = area.children.map(rowsOf);
  return area.orientation === "vertical" ? rows.reduce((sum, each) => sum + each, 0) : Math.max(1, ...rows);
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
 * Read the saved tree back into the dock in place of what it shows, each id made a widget by `widgetOf`; an
 * id it cannot make is left out, and an area left empty with it.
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
  dock.restoreLayout({ main: walk(tree) });
}
