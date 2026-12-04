// The workspace: Lumino's DockPanel, with its three accessibility gaps closed through its renderers and a
// little code around it, and the workspace commands Lumino does not have (split, move, resize by keyboard).

import { MessageLoop } from "@lumino/messaging";
import { DockLayout, DockPanel, TabBar, type Title, type Widget } from "@lumino/widgets";
import { h, type VirtualElement } from "@lumino/virtualdom";
import { saved, View, type Area, type Workbench } from "./workbench";

const STEP = 24;

/** Tabs point to their panels; the close cross is for the pointer only (Delete or Alt+Shift+W closes). */
class TabRenderer extends TabBar.Renderer {
  createTabARIA(data: TabBar.IRenderData<Widget>) {
    return { ...super.createTabARIA(data), "aria-controls": data.title.owner.id };
  }
  renderCloseIcon(): VirtualElement {
    return h.div({ className: "lm-TabBar-tabCloseIcon", "aria-hidden": "true", title: "Close (Delete)" });
  }
}

/** Split handles are named, focusable separators; the code below moves them by arrow keys. */
class Renderer extends DockPanel.Renderer {
  private bars = 0;
  readonly tabBarRenderer = new TabRenderer();
  createTabBar(document?: Document | ShadowRoot): TabBar<Widget> {
    const bar = new TabBar<Widget>({ document, renderer: this.tabBarRenderer });
    bar.addClass("lm-DockPanel-tabBar");
    bar.id = `group-${++this.bars}`;
    bar.node.setAttribute("aria-label", "Views");
    return bar;
  }
  createHandle(): HTMLDivElement {
    const handle = super.createHandle();
    handle.setAttribute("role", "separator");
    handle.tabIndex = 0;
    handle.setAttribute("aria-valuemin", "0");
    handle.setAttribute("aria-valuemax", "100");
    return handle;
  }
}

export class Workspace extends DockPanel {
  private active: View | null = null;
  constructor(private readonly bench: Workbench, private readonly changed: () => void) {
    super({ renderer: new Renderer(), spacing: 6 });
    this.id = "workspace";
    this.node.dataset.region = "workspace";
    this.node.setAttribute("role", "region");
    this.node.setAttribute("aria-label", "Workspace");
    this.layoutModified.connect(() => this.settle());
    const pick = (event: Event) => {
      const bar = [...this.tabBars()].find((b) => b.node.contains(event.target as Node));
      const owner = bar ? bar.currentTitle?.owner : [...this.widgets()].find((w) => w.node.contains(event.target as Node));
      if (owner instanceof View && owner !== this.active) this.setActive(owner);
    };
    this.node.addEventListener("focusin", pick);
    this.node.addEventListener("pointerdown", pick);
    this.node.addEventListener("keydown", (event) => this.keys(event));
  }

  activeView(): View | null { return this.active && !this.active.isDisposed ? this.active : null; }

  open(view: View): void {
    if (!view.parent) this.addWidget(view, this.active && this.active.parent ? { mode: "tab-after", ref: this.active } : {});
    this.activateWidget(view);
    this.setActive(view);
    if (!document.activeElement?.closest('[data-region="tree"]')) this.focusTab(view);
  }

  setActive(view: View | null): void {
    this.active = view;
    saved.active = view?.context.id ?? null;
    for (const bar of this.tabBars()) bar.node.classList.toggle("is-active", !!view && bar.titles.includes(view.title as Title<Widget>));
    this.bench.save();
    this.changed();
  }

  barOf(view: View): TabBar<Widget> | undefined { return [...this.tabBars()].find((b) => b.titles.includes(view.title as Title<Widget>)); }

  focusTab(view: View | null = this.activeView()): void {
    if (!view) return;
    MessageLoop.flush();
    const bar = this.barOf(view);
    (bar?.contentNode.children[bar.titles.indexOf(view.title as Title<Widget>)] as HTMLElement | undefined)?.focus();
  }

  /** The active view into a new group beside or below its own. */
  split(mode: "split-right" | "split-bottom"): void {
    const view = this.activeView();
    const ref = view && this.barOf(view)?.titles.find((t) => t.owner !== view)?.owner;
    if (!view || !ref) return;
    this.addWidget(view, { mode, ref });
    this.activateWidget(view);
    this.setActive(view);
    this.focusTab(view);
  }

  /** The active view to the next group; a group it empties closes. */
  moveNext(): void {
    const view = this.activeView();
    const bars = [...this.tabBars()];
    if (!view || bars.length < 2) return;
    const next = bars[(bars.indexOf(this.barOf(view)!) + 1) % bars.length];
    this.addWidget(view, { mode: "tab-after", ref: next.titles[next.titles.length - 1].owner });
    this.activateWidget(view);
    this.setActive(view);
    this.focusTab(view);
  }

  close(view: View | null = this.activeView()): void {
    if (!view) return;
    const bar = this.barOf(view);
    const refocus = this.node.contains(document.activeElement);
    view.close();
    view.dispose();
    const next = (bar && !bar.isDisposed && (bar.currentTitle?.owner as View)) || ([...this.widgets()].find((w) => w instanceof View && w.isVisible) as View) || null;
    this.setActive(next);
    if (refocus) this.focusTab(next);
  }

  /** Grow (or shrink) the active group by moving the handle on its trailing edge, else its leading one. */
  grow(delta: number): void {
    const view = this.activeView();
    const bar = view && this.barOf(view);
    if (!view || !bar) return;
    const a = bar.node.getBoundingClientRect(), b = view.node.getBoundingClientRect();
    const box = { left: a.left, top: a.top, right: a.right, bottom: b.bottom };
    const handles = this.shown();
    const near = (x: number, y: number) => Math.abs(x - y) <= 8;
    for (const handle of handles) {
      const r = handle.getBoundingClientRect();
      const vertical = handle.getAttribute("data-orientation") === "horizontal";
      const overlaps = vertical ? r.top < box.bottom && r.bottom > box.top : r.left < box.right && r.right > box.left;
      if (!overlaps) continue;
      if (vertical && near(r.left, box.right)) return this.moveHandleBy(handle, delta);
      if (!vertical && near(r.top, box.bottom)) return this.moveHandleBy(handle, delta);
      if (vertical && near(r.right, box.left)) return this.moveHandleBy(handle, -delta);
      if (!vertical && near(r.bottom, box.top)) return this.moveHandleBy(handle, -delta);
    }
  }

  moveHandleBy(handle: HTMLDivElement, delta: number): void {
    const horizontal = handle.getAttribute("data-orientation") === "horizontal";
    (this.layout as DockLayout).moveHandle(handle, handle.offsetLeft + (horizontal ? delta : 0), handle.offsetTop + (horizontal ? 0 : delta));
    MessageLoop.flush();
    this.settle();
  }

  shown(): HTMLDivElement[] {
    return [...this.handles()].filter((h) => !h.classList.contains("lm-mod-hidden"));
  }

  /** After any change: the separators' orientation, value and name, the saved layout, the active view. */
  settle(): void {
    const box = this.node.getBoundingClientRect();
    for (const handle of this.shown()) {
      const across = handle.getAttribute("data-orientation") === "horizontal";
      handle.setAttribute("aria-orientation", across ? "vertical" : "horizontal");
      handle.setAttribute("aria-label", across ? "Resize the groups left and right" : "Resize the groups above and below");
      const r = handle.getBoundingClientRect();
      const now = across ? ((r.left + r.width / 2 - box.left) / box.width) * 100 : ((r.top + r.height / 2 - box.top) / box.height) * 100;
      handle.setAttribute("aria-valuenow", String(Math.round(now)));
    }
    if (this.active?.isDisposed || (this.active && !this.active.parent)) this.active = null;
    if (!this.active) {
      const bar = [...this.tabBars()].find((b) => b.node.contains(document.activeElement)) ?? this.tabBars().next().value;
      if (bar?.currentTitle) this.active = bar.currentTitle.owner as View;
    }
    this.node.classList.toggle("is-empty", this.isEmpty);
    saved.layout = this.isEmpty ? null : serialize(this.saveLayout().main!);
    this.setActive(this.active);
  }

  restore(layout: Area | null, active: string | null): void {
    const area = layout && realize(layout, this.bench);
    if (area) this.restoreLayout({ main: area });
    const view = (active && this.bench.open.get(active)) || null;
    if (view) this.activateWidget(view);
    this.setActive(view);
    this.settle();
  }

  private keys(event: KeyboardEvent): void {
    const target = event.target as HTMLElement;
    if (target.getAttribute("role") === "separator") {
      const across = target.getAttribute("data-orientation") === "horizontal";
      const step = { ArrowLeft: across ? -STEP : 0, ArrowRight: across ? STEP : 0, ArrowUp: across ? 0 : -STEP, ArrowDown: across ? 0 : STEP }[event.key];
      if (!step) return;
      event.preventDefault();
      this.moveHandleBy(target as HTMLDivElement, step);
      return;
    }
    if (event.key === "Delete" && target.getAttribute("role") === "tab") {
      const bar = [...this.tabBars()].find((b) => b.contentNode.contains(target));
      const title = bar?.titles[[...bar.contentNode.children].indexOf(target)];
      if (title?.owner instanceof View) { event.preventDefault(); this.close(title.owner); }
    }
  }
}

const serialize = (a: DockLayout.AreaConfig): Area =>
  a.type === "tab-area" ? { ...a, widgets: a.widgets.map((w) => (w as View).context.id) } : { ...a, children: a.children.map(serialize) };

function realize(a: Area, bench: Workbench): DockLayout.AreaConfig | null {
  if (a.type === "tab-area") {
    const widgets = a.widgets.map((id) => bench.make(id)).filter((w): w is View => !!w);
    return widgets.length ? { type: "tab-area", widgets, currentIndex: Math.min(a.currentIndex, widgets.length - 1) } : null;
  }
  const kept = a.children.map((c, i) => [realize(c, bench), a.sizes[i]] as const).filter(([c]) => c);
  if (kept.length === 0) return null;
  if (kept.length === 1) return kept[0][0];
  return { type: "split-area", orientation: a.orientation, children: kept.map(([c]) => c!), sizes: kept.map(([, s]) => s) };
}
