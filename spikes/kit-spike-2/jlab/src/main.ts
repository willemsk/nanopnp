// The application: a JupyterFrontEnd with the project's own shell. The host's own part is two plugins (the
// workbench service and the frame's commands); each federated extension adds its plugins, registered and
// started the way JupyterLab's generated index.js does it.

import "@lumino/widgets/style/index.css";
import "./shared/tokens.css";
import "./style.css";
import { JupyterFrontEnd, type JupyterFrontEndPlugin } from "@jupyterlab/application";
import { BoxLayout, BoxPanel, Widget } from "@lumino/widgets";
import { IWorkbench } from "@kitspike/workbench";
import type { Federated } from "./bootstrap";
import { api } from "./shared/api";
import { Activity, Bottom, connect, Properties, Region, ResultsTree, TitleBar, ui } from "./frame";
import { Workspace } from "./dock";
import { saved, View, Workbench } from "./workbench";

/** The shell: the designed frame. JupyterLab's areas map to its regions; only `main` takes views. */
class Shell extends Widget implements JupyterFrontEnd.IShell {
  workspace!: Workspace;
  constructor() { super(); this.id = "shell"; this.layout = new BoxLayout({ direction: "top-to-bottom", spacing: 0 }); }
  addRegion(widget: Widget): void { (this.layout as BoxLayout).addWidget(widget); }
  activateById(id: string): void {
    const view = [...this.workspace.widgets()].find((w) => w.id === id);
    if (view instanceof View) this.workspace.open(view);
  }
  add(widget: Widget): void { if (widget instanceof View) this.workspace.open(widget); }
  get currentWidget(): Widget | null { return this.workspace.activeView(); }
  *widgets(): IterableIterator<Widget> { yield* this.workspace.widgets(); }
}

class App extends JupyterFrontEnd<Shell> {
  readonly name = "nanopnp";
  readonly namespace = "nanopnp";
  readonly version = "0.1.0";
}

export async function main(extensions: Federated[]): Promise<void> {
  const shell = new Shell();
  // JupyterFrontEnd makes a ServiceManager that polls a Jupyter server unless it is given one: this one is empty.
  const app = new App({ shell, serviceManager: {} as never });
  const bench = new Workbench(app.commands);
  document.documentElement.dataset.theme = saved.theme;
  connect(bench);

  const workbench: JupyterFrontEndPlugin<Workbench> = {
    id: "@kitspike/jlab-host:workbench", description: "The workbench service plugins receive.", autoStart: true, provides: IWorkbench,
    activate: () => bench,
  };
  const frame: JupyterFrontEndPlugin<void> = {
    id: "@kitspike/jlab-host:frame", description: "The designed frame and the workspace commands.", autoStart: true, requires: [IWorkbench],
    activate: () => {
      const dock = new Workspace(bench, () => bench.emit("frame"));
      bench.dock = dock;
      shell.workspace = dock;
      const title = new Region("header", "title", null, TitleBar);
      const activity = new Region("nav", "activity", "Suites", Activity);
      const tree = new Region("nav", "tree", "Project", ResultsTree);
      const props = new Region("aside", "properties", "Properties", Properties);
      const bottom = new Region("footer", "bottom", "Run queue", Bottom);
      const body = new BoxPanel({ direction: "left-to-right", spacing: 0 });
      BoxPanel.setSizeBasis(title, 36);
      BoxPanel.setSizeBasis(bottom, 31);
      BoxPanel.setSizeBasis(activity, 72);
      BoxPanel.setSizeBasis(tree, 248);
      BoxPanel.setSizeBasis(props, 264);
      BoxPanel.setStretch(dock, 1);
      BoxPanel.setStretch(body, 1);
      for (const w of [activity, tree, dock, props]) body.addWidget(w);
      for (const w of [title, body, bottom]) shell.addRegion(w);
      const focus = (selector: string, select = false) => () => {
        const el = document.querySelector<HTMLInputElement>(selector);
        el?.focus();
        if (select) el?.select();
      };
      const reg = (id: string, label: string, keys: string[], run: (args: Record<string, unknown>) => unknown, group?: "workspace" | "app") =>
        bench.commands.register({ id, label, keys, group, run: (args) => run(args ?? {}) });
      reg("workspace:split-right", "Split the active view to the right", ["Alt Shift ArrowRight"], () => dock.split("split-right"), "workspace");
      reg("workspace:split-down", "Split the active view down", ["Alt Shift ArrowDown"], () => dock.split("split-bottom"), "workspace");
      reg("workspace:move-next", "Move the active view to the next group", ["Alt Shift M"], () => dock.moveNext(), "workspace");
      reg("workspace:close", "Close the active view", ["Alt Shift W"], () => dock.close(), "workspace");
      reg("workspace:activate", "Show a view", [], (args) => { const v = bench.open.get(String(args.view)); if (v) dock.open(v); }, "workspace");
      reg("workspace:grow", "Grow the active group", ["Alt Shift ="], () => dock.grow(40), "workspace");
      reg("workspace:shrink", "Shrink the active group", ["Alt Shift -"], () => dock.grow(-40), "workspace");
      reg("workspace:focus-tree", "Focus the results tree", ["Alt 1"], focus('[data-region="tree"] [role="treegrid"]'), "workspace");
      reg("workspace:focus-view", "Focus the active view's tab", ["Alt 2"], () => dock.focusTab(), "workspace");
      reg("workspace:focus-cut", "Edit the cut position z", ["Alt 3"], focus(".cut-z input", true), "workspace");
      reg("app:toggle-theme", "Switch between light and dark", ["Alt Shift L"], () => bench.setTheme(saved.theme === "dark" ? "light" : "dark"), "app");
      reg("app:palette", "Search the commands", ["Accel K"], () => { ui.palette = true; ui.refresh(); }, "app");
    },
  };
  app.registerPlugins([workbench, frame]);

  // The federated extensions' plugins, as JupyterLab's index.js takes them from each container.
  const owners = new Map<string, Federated>();
  for (const info of extensions) {
    try {
      const container = window._JUPYTERLAB[info.package];
      if (info.style) (await container.get(info.style as string))();
      const module = (await container.get(info.extension))();
      const plugins: JupyterFrontEndPlugin<unknown>[] = [].concat(module.__esModule || module.default ? module.default : module);
      for (const plugin of plugins) owners.set(plugin.id, info);
      app.registerPlugins(plugins);
    } catch (error) {
      console.error(`plugin ${info.name}:`, error);
    }
  }

  bench.tree = await api.tree();
  await app.start({ bubblingKeydown: false, ignorePlugins: [] });
  const dock = shell.workspace;
  dock.restore(saved.layout, saved.active);
  api.onRunFinished((run) => bench.finished(run));
  api.onCommand((id, args) => void app.commands.execute(id, args as never).catch((e) => console.error(e)));
  bench.emit("frame");

  const activated = [...owners].filter(([id]) => app.isPluginActivated(id)).map(([, info]) => ({ name: info.name, version: info.version }));
  // Ready once React has drawn the frame: the tree's rows exist and take keys.
  const spike = {
    ready: false,
    execute: (id: string, args?: Record<string, unknown>) => app.commands.execute(id, (args ?? {}) as never),
    state: () => ({
      theme: saved.theme,
      selection: saved.selection,
      activeView: dock.activeView()?.context.id ?? null,
      groups: [...dock.tabBars()].map((bar) => {
        const a = bar.node.getBoundingClientRect();
        const b = bar.currentTitle?.owner.node.getBoundingClientRect() ?? a;
        return { id: bar.id, views: bar.titles.map((t) => (t.owner as View).context.id), active: (bar.currentTitle?.owner as View | undefined)?.context.id ?? null, box: [a.x, a.y, a.width, b.bottom - a.y] };
      }),
      cut: { ...saved.cut },
      runs: bench.runs(),
      mounts: { ...bench.mounts },
      revs: { ...bench.revs },
      plugins: activated.filter((p, i, all) => all.findIndex((q) => q.name === p.name) === i),
      commands: app.commands.listCommands(),
      probes: Object.fromEntries([...bench.open].filter(([, v]) => v.handle?.probe).map(([id, v]) => [id, v.handle!.probe!()])),
    }),
  };
  (window as any).__spike = spike;
  const settle = () => (document.querySelector('[data-region="tree"] [role="row"]') ? (spike.ready = true) : requestAnimationFrame(settle));
  settle();
}
