// Start: draw the frame, attach the dock, ask the server for the plugins, load them, rebuild this
// tab's layout, then listen to the server.

import "@lumino/widgets/style/index.css";
import "./shared/tokens.css";
import "./frame/frame.css";
import "./platform/dock.css";
import { createRoot } from "react-dom/client";
import { App } from "./frame/App";
import { registerHostCommands } from "./frame/host-commands";
import { api } from "./shared/api";
import { commands } from "./platform/commands";
import { loadPlugins } from "./platform/loader";
import { savedLayout, store } from "./platform/state";
import { workbenchFor } from "./platform/workbench";
import { mounts, revs, workspace } from "./platform/workspace";

const spike = {
  ready: false,
  execute: (id: string, args?: Record<string, unknown>) => commands.execute(id, args),
  state() {
    const s = store.get();
    const runs = s.tree?.projects.flatMap((p) => p.runs.map((r) => r.id)) ?? [];
    return {
      theme: s.theme,
      selection: s.selection,
      activeView: s.active,
      groups: workspace.groups(),
      cut: Object.fromEntries(runs.map((run) => [run, s.cuts[run] ?? 0])),
      runs: { ...s.runs },
      mounts: { ...mounts },
      revs: { ...revs },
      plugins: s.plugins.filter((p) => !p.error).map(({ name, version }) => ({ name, version })),
      commands: commands.list().map((c) => c.id),
      probes: workspace.probes(),
    };
  },
};
(window as any).__spike = spike;

const say = (status: string) => store.set({ status }, "status");

async function start(): Promise<void> {
  document.documentElement.dataset.theme = store.get().theme;
  registerHostCommands();
  commands.listen();
  const host = await new Promise<HTMLElement>((resolve) => createRoot(document.getElementById("root")!).render(<App onWorkspace={resolve} />));
  workspace.attach(host);

  const tree = await api.tree();
  store.set({ tree, runs: Object.fromEntries(tree.projects.flatMap((p) => p.runs.map((r) => [r.id, r.status]))) }, "runs");

  try {
    const outcomes = await loadPlugins(await api.plugins(), workbenchFor);
    const refused = outcomes.filter((o) => o.error);
    store.set({ plugins: outcomes }, "status");
    say(refused.length ? `Plugin ${refused.map((o) => o.name).join(", ")} refused: ${refused[0].error}` : `${outcomes.length} plugin${outcomes.length === 1 ? "" : "s"} loaded`);
  } catch (error) {
    say(`The plugin list could not be read: ${(error as Error).message}`);
  }
  workspace.restore(savedLayout);

  api.onRunFinished((run) => {
    store.set({ runs: { ...store.get().runs, [run]: "solved" } }, "runs");
    say(`Run ${run} finished`);
  });
  api.onCommand((id, args) => {
    commands.execute(id, args).catch((error) => say(`${id}: ${error.message}`));
  });
  spike.ready = true;
}

start().catch((error) => {
  console.error(error);
  say(`The workbench failed to start: ${error.message}`);
});
