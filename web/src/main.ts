// The workbench's host, started by index.html: attach the dock, ask the server for the plugins, load
// them, then open the project's own list of them where the tab shows no view.

import "@lumino/widgets/style/index.css";
import "./host.css";
import { commands } from "./platform/commands";
import { load, loaded } from "./platform/loader";
import { server } from "./platform/server";
import { state } from "./platform/state";
import { mounts, revs, workspace } from "./platform/workspace";

const FIRST_VIEW = "about:open";

// The kept scripts and the tests read the page through this object alone.
const nanopnp = {
  ready: false,
  error: null as string | null,
  execute: (id: string, args?: Record<string, unknown>) => commands.execute(id, args),
  state() {
    return {
      theme: state.theme(),
      selection: state.selection(),
      activeView: workspace.activeView(),
      groups: workspace.groups(),
      mounts: { ...mounts },
      revs: { ...revs },
      probes: workspace.probes(),
      properties: (workspace.properties()?.sections ?? []).flatMap((section) =>
        section.fields.map(({ id, label, value }) => ({ id, label, value })),
      ),
      commands: commands.list().map((command) => command.id),
      plugins: loaded.map(({ name, version, error }) => ({ name, version, error })),
    };
  },
};
(window as unknown as { __nanopnp: typeof nanopnp }).__nanopnp = nanopnp;

const status = document.getElementById("status");
const say = (text: string): void => {
  if (status) status.textContent = text;
};

async function start(): Promise<void> {
  document.documentElement.dataset.theme = state.theme();
  commands.listen();
  const host = document.getElementById("workspace-host");
  if (host === null) throw new Error("the page has no workspace-host");
  workspace.attach(host);
  const listing = await server.listing();
  await load(listing.plugins);
  const refused = loaded.filter((each) => each.error !== null);
  const count = loaded.length - refused.length;
  say(
    `${count} plugin${count === 1 ? "" : "s"} loaded` +
      (refused.length > 0 ? `; refused: ${refused.map((each) => each.name).join(", ")}` : ""),
  );
  if (workspace.empty() && commands.has(FIRST_VIEW)) await commands.execute(FIRST_VIEW);
  nanopnp.ready = true;
}

start().catch((error: unknown) => {
  const text = error instanceof Error ? error.message : String(error);
  console.error("the workbench failed to start", error);
  nanopnp.error = text;
  say(`The workbench failed to start: ${text}`);
});
