import "@lumino/widgets/style/index.css";
import "./shared/tokens.css";
import "./style.css";
import { CommandRegistry } from "@lumino/commands";
import { MessageLoop } from "@lumino/messaging";
import { BoxPanel, DockLayout, DockPanel, TabBar, Widget } from "@lumino/widgets";
import { api, DEMO, type Tree } from "./shared/api";
import type { Scale } from "./shared/plots";
import { Properties } from "./props";
import { ResultsTree } from "./tree";
import { mounts, revs, View } from "./views";

type Area = { type: "tab-area"; widgets: string[]; currentIndex: number } | { type: "split-area"; orientation: "horizontal" | "vertical"; children: Area[]; sizes: number[] };
interface Saved {
  theme: "light" | "dark";
  selection: string | null;
  expanded: string[];
  layout: Area | null;
  active: string | null;
  cut: Record<string, number>;
  maps: Record<string, { scale: Scale; contours: boolean }>;
}

// One state per browser tab, in sessionStorage when there is one.
const KEY = "nanopnp-spike-lumino";
const s: Saved = { theme: "light", selection: null, expanded: ["p1", "p2"], layout: null, active: null, cut: {}, maps: {} };
try {
  Object.assign(s, JSON.parse(sessionStorage.getItem(KEY) ?? "{}"));
} catch {}
let ready = false;
let data: Tree = { projects: [] };
let active: View | null = null;
const views = new Map<string, View>();

function save(): void {
  if (!ready) return;
  s.layout = dock.isEmpty ? null : serialize(dock.saveLayout().main!);
  s.active = active?.id ?? null;
  try {
    sessionStorage.setItem(KEY, JSON.stringify(s));
  } catch {}
}

const serialize = (a: DockLayout.AreaConfig): Area =>
  a.type === "tab-area" ? { ...a, widgets: a.widgets.map((w) => w.id) } : { ...a, children: a.children.map(serialize) };
const realize = (a: Area): DockLayout.AreaConfig =>
  a.type === "tab-area" ? { ...a, widgets: a.widgets.map(make) } : { ...a, children: a.children.map(realize) };

const host = {
  z: (run: string) => s.cut[run] ?? 0,
  options: (id: string) => s.maps[id] ?? { scale: "Viridis" as Scale, contours: true },
  describe(run: string, quantity: string) {
    const p = data.projects.find((p) => run.startsWith(p.id + "-"));
    const r = p?.runs.find((r) => r.id === run);
    return { label: r?.quantities.find((q) => q.id === quantity)?.label ?? quantity, context: `${p?.label ?? ""} · ${r?.label ?? run}` };
  },
  activated: (view: View) => setActive(view),
  close(view: View) {
    const bar = barOf(view);
    const refocus = dock.node.contains(document.activeElement);
    view.dispose();
    views.delete(view.id);
    delete s.maps[view.id];
    if (active === view) {
      setActive((bar && !bar.isDisposed && (bar.currentTitle?.owner as View)) || (dock.selectedWidgets().next().value as View) || null);
      if (refocus) active ? focusView(active) : tree.focus();
    }
    save();
  },
  setCut(run: string, z: number) {
    s.cut[run] = z;
    views.forEach((v) => v.run === run && void v.draw());
    save();
  },
  setOptions(id: string, options: { scale: Scale; contours: boolean }) {
    s.maps[id] = options;
    void views.get(id)?.draw();
    save();
  },
  open(kind: "cut" | "table") {
    if (active) focusView(open(`${kind}:${active.run}:${active.quantity}`));
  },
};

// The three regions under the header: tree, workspace (a DockPanel), properties.
const tree = new ResultsTree({
  get selection() { return s.selection; },
  set selection(id) { s.selection = id; },
  get expanded() { return s.expanded; },
  set expanded(ids) { s.expanded = ids; },
  changed: save,
  open: (id: string) => open(`map:${id}`),
});
const props = new Properties(host);

let groups = 0;
class Renderer extends DockPanel.Renderer {
  createTabBar(document?: Document | ShadowRoot): TabBar<Widget> {
    const bar = super.createTabBar(document);
    bar.id = `group-${++groups}`;
    bar.name = "Views";
    return bar;
  }
}
const dock = new DockPanel({ renderer: new Renderer(), spacing: 6 });
dock.node.dataset.region = "workspace";
dock.node.setAttribute("role", "main");
dock.node.setAttribute("aria-label", "Workspace");
dock.layoutModified.connect(() => {
  const bar = [...dock.tabBars()].find((b) => b.node.contains(document.activeElement));
  if (bar?.currentTitle) setActive(bar.currentTitle.owner as View);
  dock.node.classList.toggle("is-empty", dock.isEmpty);
  save();
});
const pick = (event: Event) => {
  const bar = [...dock.tabBars()].find((b) => b.node.contains(event.target as Node));
  const view = bar ? bar.currentTitle?.owner : [...dock.widgets()].find((w) => w.node.contains(event.target as Node));
  if (view instanceof View && view !== active) setActive(view);
};
dock.node.addEventListener("focusin", pick);
dock.node.addEventListener("pointerdown", pick);

const header = new Widget({ node: document.createElement("header") });
header.node.dataset.region = "header";
header.node.innerHTML = `<h1>nanopnp <span>Results workspace</span></h1>
  ${DEMO ? `<button type="button" data-do="simulate">Simulate: run finishes</button>` : ""}
  <button type="button" data-do="theme" aria-pressed="false">Dark theme</button>
  <button type="button" data-do="help" aria-haspopup="dialog">Keyboard shortcuts</button>
  <dialog aria-labelledby="help-title"><h2 id="help-title">Keyboard shortcuts</h2><table></table>
  <form method="dialog"><button>Close</button></form></dialog>`;
header.node.addEventListener("click", (e) => {
  const action = (e.target as HTMLElement).closest<HTMLElement>("[data-do]")?.dataset.do;
  if (action === "simulate") api.simulateFinish();
  if (action === "theme") void commands.execute("theme:toggle");
  if (action === "help") header.node.querySelector("dialog")!.showModal();
});

const body = new BoxPanel({ direction: "left-to-right", spacing: 0 });
const main = new BoxPanel({ direction: "top-to-bottom", spacing: 0 });
main.id = "main";
BoxPanel.setSizeBasis(tree, 240);
BoxPanel.setSizeBasis(props, 264);
BoxPanel.setSizeBasis(header, 44);
BoxPanel.setStretch(dock, 1);
BoxPanel.setStretch(body, 1);
body.addWidget(tree);
body.addWidget(dock);
body.addWidget(props);
main.addWidget(header);
main.addWidget(body);

// Views and the active one.
function make(id: string): View {
  const view = new View(id, host);
  views.set(id, view);
  return view;
}
function open(id: string): View {
  let view = views.get(id);
  if (!view) dock.addWidget((view = make(id)), active ? { mode: "tab-after", ref: active } : {});
  dock.selectWidget(view);
  setActive(view);
  return view;
}
function setActive(view: View | null): void {
  active = view;
  for (const bar of dock.tabBars()) bar.node.classList.toggle("is-active", !!view && bar.titles.includes(view.title));
  props.render(view);
  save();
}
const barOf = (view: View) => [...dock.tabBars()].find((b) => b.titles.includes(view.title));
function focusView(view: View): void {
  MessageLoop.flush();
  const bar = barOf(view);
  (bar?.contentNode.children[bar.titles.indexOf(view.title)] as HTMLElement | undefined)?.focus();
}
function focusGroup(step: number): void {
  const bars = [...dock.tabBars()];
  const next = bars[(bars.indexOf(barOf(active!)!) + step + bars.length) % bars.length]?.currentTitle?.owner as View;
  if (next) focusView(open(next.id));
}
function split(mode: "split-right" | "split-bottom"): void {
  const ref = active && barOf(active)?.titles.find((t) => t.owner !== active)?.owner;
  if (!active || !ref) return;
  dock.addWidget(active, { mode, ref });
  focusView(open(active.id));
}
function moveToNextGroup(): void {
  const bars = [...dock.tabBars()];
  if (!active || bars.length < 2) return;
  const next = bars[(bars.indexOf(barOf(active)!) + 1) % bars.length];
  dock.addWidget(active, { mode: "tab-after", ref: next.titles[next.titles.length - 1].owner });
  focusView(open(active.id));
}
// Lumino has no keyboard resize: change the relative sizes of the split that holds the active group.
function resize(delta: number): void {
  const config = dock.saveLayout();
  const grow = (a: DockLayout.AreaConfig): boolean =>
    a.type === "split-area" &&
    a.children.some((c, i) => {
      if (c.type === "split-area") return grow(c);
      if (!active || !c.widgets.includes(active)) return false;
      const j = i + 1 < a.sizes.length ? i + 1 : i - 1;
      const d = Math.max(-a.sizes[i] + 0.1, Math.min(a.sizes[j] - 0.1, delta));
      a.sizes[i] += d;
      a.sizes[j] -= d;
      return true;
    });
  if (active && config.main && grow(config.main)) {
    dock.restoreLayout(config);
    setActive(active);
    focusView(active);
  }
}
function toggleTheme(): void {
  s.theme = s.theme === "light" ? "dark" : "light";
  applyTheme();
  views.forEach((v) => v.kind !== "table" && void v.draw());
  save();
}
function applyTheme(): void {
  document.documentElement.dataset.theme = s.theme;
  header.node.querySelector("[data-do=theme]")!.setAttribute("aria-pressed", String(s.theme === "dark"));
}

// Commands and key bindings; Lumino has none for moving a tab or resizing a split by keyboard.
const commands = new CommandRegistry();
const bind = (id: string, label: string, keys: string, execute: () => void) => {
  commands.addCommand(id, { label, execute });
  commands.addKeyBinding({ command: id, keys: [keys], selector: "body" });
};
const withActive = (f: (v: View) => void) => () => active && f(active);
bind("focus:tree", "Focus the results tree", "Alt 1", () => tree.focus());
bind("focus:workspace", "Focus the active view's tab", "Alt 2", withActive(focusView));
bind("focus:properties", "Focus the cut position", "Alt 3", () => props.focus());
bind("group:next", "Focus the next group", "Alt ]", () => active && focusGroup(1));
bind("group:previous", "Focus the previous group", "Alt [", () => active && focusGroup(-1));
bind("view:split-right", "Move the view into a new group to the right", "Alt Shift ArrowRight", () => split("split-right"));
bind("view:split-down", "Move the view into a new group below", "Alt Shift ArrowDown", () => split("split-bottom"));
bind("view:move", "Move the view to the next group", "Alt Shift M", moveToNextGroup);
bind("group:grow", "Grow the active group", "Alt Shift =", () => resize(0.05));
bind("group:shrink", "Shrink the active group", "Alt Shift -", () => resize(-0.05));
bind("view:open-cut", "Open the cut line of the view's quantity", "Alt Shift C", () => host.open("cut"));
bind("view:open-table", "Open the table of the view's quantity", "Alt Shift T", () => host.open("table"));
bind("view:close", "Close the active view", "Alt Shift W", withActive((v) => v.close()));
bind("theme:toggle", "Switch between light and dark", "Alt Shift L", toggleTheme);
// In the capture phase: a TabBar takes its arrow keys whatever the modifiers.
document.addEventListener("keydown", (e) => commands.processKeydownEvent(e), true);
header.node.querySelector("dialog table")!.innerHTML =
  commands.keyBindings.map((b) => `<tr><td>${commands.label(b.command)}</td><td><kbd>${CommandRegistry.formatKeystroke(b.keys)}</kbd></td></tr>`).join("") +
  `<tr><td>Results tree: move, open and close, open a map</td><td><kbd>↑ ↓ ← → Home End</kbd>, a letter, <kbd>Enter</kbd></td></tr>
   <tr><td>Tabs of a group: move, show</td><td><kbd>← → Home End</kbd>, <kbd>Enter</kbd></td></tr>
   <tr><td>Cut position: apply, revert</td><td><kbd>Enter</kbd>, <kbd>Escape</kbd></td></tr>`;

// Start: theme, tree, the restored workspace, then ready.
applyTheme();
Widget.attach(main, document.body);
window.addEventListener("resize", () => main.update());
api.onRunFinished(async () => tree.render((data = await api.tree())));
tree.render((data = await api.tree()));
if (s.layout) dock.restoreLayout({ main: realize(s.layout) });
dock.node.classList.toggle("is-empty", dock.isEmpty);
setActive(views.get(s.active ?? "") ?? null);
ready = true;
(window as any).__spike = {
  get ready() {
    return ready;
  },
  state: () => ({
    theme: s.theme,
    selection: s.selection,
    activeView: active?.id ?? null,
    groups: [...dock.tabBars()].map((bar) => {
      const a = bar.node.getBoundingClientRect();
      const b = bar.currentTitle?.owner.node.getBoundingClientRect() ?? a;
      return { id: bar.id, views: bar.titles.map((t) => t.owner.id), active: bar.currentTitle?.owner.id ?? null, box: [a.x, a.y, a.width, b.bottom - a.y] };
    }),
    cut: { ...s.cut },
    runs: tree.runs,
    mounts: { ...mounts },
    revs: { ...revs },
  }),
};
