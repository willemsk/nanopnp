// The dock's accessibility gaps, closed through Lumino's own renderers and a little code around
// them; nothing of Lumino is patched.
//   1. A tab names the panel it controls (aria-controls); the panel is a tabpanel labelled by its tab.
//   2. The close icon is hidden from assistive technology; Delete on a focused tab closes it.
//   3. A split handle is a named, focusable separator with an orientation and a value, moved by arrows.
//   4. Tab on a focused tab enters its panel first, whatever the document order of the groups.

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

const STEP = 16;

class DockRenderer extends DockPanel.Renderer {
  dock: DockPanel | null = null;
  createTabBar(document?: Document | ShadowRoot): TabBar<Widget> {
    const bar = new TabBar<Widget>({ document, renderer: tabs });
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

/** Delete on a focused tab closes its view, the close icon's keyboard path. */
function closeOnDelete(dock: DockPanel, event: KeyboardEvent): void {
  if (event.key !== "Delete") return;
  const tab = (event.target as HTMLElement).closest?.(".lm-TabBar-tab");
  for (const bar of dock.tabBars()) {
    const index = [...bar.contentNode.children].indexOf(tab as Element);
    if (index < 0 || !bar.titles[index].closable) continue;
    event.preventDefault();
    bar.titles[index].owner.close();
  }
}

const FOCUSABLE = "a[href], button:not([disabled]), input:not([disabled]):not([type=hidden]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex='-1'])";

/** Tab on a focused tab enters the panel it controls: Lumino lays tab bars, panels and separators
 *  out by position, so the next element in the document may be another group's separator. */
function tabIntoPanel(dock: DockPanel, event: KeyboardEvent): void {
  if (event.key !== "Tab" || event.shiftKey || event.altKey || event.ctrlKey || event.metaKey) return;
  const tab = (event.target as HTMLElement).closest?.(".lm-TabBar-tab");
  if (!tab) return;
  for (const bar of dock.tabBars()) {
    const index = [...bar.contentNode.children].indexOf(tab);
    if (index < 0) continue;
    const panel = bar.titles[index].owner.node;
    const first = [...panel.querySelectorAll<HTMLElement>(FOCUSABLE)].find((element) => element.offsetParent !== null || element.getClientRects().length > 0);
    if (!first) return;
    event.preventDefault();
    first.focus();
    return;
  }
}

/** A DockPanel whose renderers carry the repairs. */
export class AccessibleDock extends DockPanel {
  constructor() {
    const renderer = new DockRenderer();
    super({ renderer, tabsMovable: true });
    renderer.dock = this;
    this.node.addEventListener("keydown", (event) => closeOnDelete(this, event));
    this.node.addEventListener("keydown", (event) => tabIntoPanel(this, event));
  }
  processMessage(msg: Parameters<DockPanel["processMessage"]>[0]): void {
    super.processMessage(msg);
    if (["resize", "update-request", "fit-request", "layout-modified"].includes(msg.type)) syncHandles(this);
  }
}
