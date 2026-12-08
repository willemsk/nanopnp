// The host's own commands, owned by `app` and `workspace`: the dialogs, the panels, the suites and the
// dock's moves. Each is in the palette, and a chord the user may rebind in the settings.

import { commands } from "../platform/commands";
import { toolbox } from "../platform/tools";
import { workspace } from "../platform/workspace";
import type { Command } from "../workbench-api";
import { setChangedOnly } from "./ChangedOnly";
import { LIMITS } from "./PaneHead";
import { type Dialog, FRAME_DEFAULTS, store } from "./store";
import { openGlossary } from "./Term";

export const SUITES = [
  { id: "molecular", title: "Molecular", group: "Build" },
  { id: "meso", title: "Meso", group: "Build" },
  { id: "continuum", title: "Continuum", group: "Build" },
  { id: "physics", title: "Physics", group: "Build" },
  { id: "study", title: "Study", group: "Use" },
  { id: "analysis", title: "Analysis", group: "Use" },
] as const;

/**
 * Lay out a suite's default views: those its tools open beside their panes, in the tools' order (WB-71). A
 * kind no plugin registered is skipped. With no project open the view area shows the start instead.
 */
export function layOutDefault(suite: string): void {
  if (store.get().project?.name == null) return;
  for (const tool of toolbox.of(suite)) {
    for (const view of tool.views?.(null) ?? []) {
      try {
        workspace.open(view.kind, Object.keys(view.subject).length > 0 ? view.subject : undefined);
      } catch (error) {
        console.warn(`the default view ${view.kind} of ${tool.id} did not open`, error);
      }
    }
  }
}

/** How far a command moves a panel's or an area's separator, in pixels: as far as a side pane's *Wider*. */
const SIZE_STEP = 64;

const open = (dialog: Dialog, opening = ""): void => store.set({ dialog, opening });
const hasProject = (): boolean => store.get().project?.name != null;
const frame = (patch: Partial<ReturnType<typeof store.get>["frame"]>): void =>
  store.set({ frame: { ...store.get().frame, ...patch } });

function refuse(done: boolean, why: string): void {
  if (!done) throw new Error(why);
}

const APP: Command[] = [
  { id: "app:palette", label: "Command palette", group: "app", keys: ["Accel K"], run: () => open("palette") },
  { id: "app:settings", label: "Settings", group: "app", keys: ["Accel Alt S"], run: () => open("settings") },
  { id: "app:help", label: "Help", group: "app", keys: ["F1"], run: () => open("help") },
  {
    id: "app:glossary",
    label: "Glossary",
    group: "app",
    run: (args) => openGlossary(typeof args?.term === "string" ? args.term : ""),
  },
  { id: "app:new-project", label: "New project…", group: "app", run: () => open("new-project") },
  { id: "app:open-project", label: "Open project…", group: "app", keys: ["Accel O"], run: () => open("open-project") },
  {
    id: "app:import-case",
    label: "Import case…",
    group: "app",
    run: () => open("import-case"),
  },
  { id: "app:export", label: "Export project…", group: "app", enabled: hasProject, run: () => open("export") },
  { id: "app:reload", label: "Reload this tab", group: "app", run: () => window.location.reload() },
  {
    id: "app:quit",
    label: "Quit",
    group: "app",
    run: () => (store.setting("confirm") === false ? void store.write("quit").catch(() => undefined) : open("quit")),
  },
  {
    id: "app:toggle-rail",
    label: "Show or hide the project tree",
    group: "app",
    keys: ["Accel B"],
    run: () => frame({ rail_folded: !store.get().frame.rail_folded }),
  },
  {
    id: "app:toggle-bottom",
    label: "Show or hide the bottom panel",
    group: "app",
    keys: ["Accel J"],
    run: () => frame({ bottom_folded: !store.get().frame.bottom_folded }),
  },
  // A drag's single-pointer path (WCAG 2.2 2.5.7), as the side panes' size menus are.
  ...(
    [
      ["taller", 1],
      ["shorter", -1],
    ] as const
  ).map(
    ([word, sign]): Command => ({
      id: `app:bottom-${word}`,
      label: `Make the bottom panel ${word}`,
      group: "app",
      run: () => {
        const [low, high] = LIMITS.bottom_px;
        const to = store.get().frame.bottom_px + sign * SIZE_STEP;
        frame({ bottom_folded: false, bottom_px: Math.min(high, Math.max(low, to)) });
      },
    }),
  ),
  ...(["queue", "log", "problems", "changes"] as const).map(
    (tab): Command => ({
      id: `app:show-${tab}`,
      label: `Show the ${tab === "changes" ? "changed values" : tab}`,
      group: "app",
      keys: tab === "problems" ? ["Alt Shift P"] : undefined,
      run: () => frame({ bottom_folded: false, bottom_tab: tab }),
    }),
  ),
  {
    id: "app:changed-only",
    label: "Show only the changed values in the tree and the form",
    group: "app",
    run: () => setChangedOnly(),
  },
  ...SUITES.map(
    ({ id, title }, index): Command => ({
      id: `app:suite-${id}`,
      label: `Go to ${title}`,
      group: "app",
      keys: [`Accel Alt ${index + 1}`],
      run: () => store.set({ suite: id }),
    }),
  ),
];

const WORKSPACE: Command[] = [
  {
    id: "workspace:split-right",
    label: "Split the view to the right",
    group: "workspace",
    keys: ["Accel \\"],
    run: () => refuse(workspace.split("right"), "the active view is alone in its area"),
  },
  {
    id: "workspace:split-down",
    label: "Split the view down",
    group: "workspace",
    run: () => refuse(workspace.split("down"), "the active view is alone in its area"),
  },
  {
    id: "workspace:move-to-next",
    label: "Move the view to the next area",
    group: "workspace",
    run: () => refuse(workspace.moveToNext(), "the workspace has one area"),
  },
  ...(
    [
      ["grow", 1],
      ["shrink", -1],
    ] as const
  ).map(
    ([word, sign]): Command => ({
      id: `workspace:${word}-area`,
      label: `${word === "grow" ? "Grow" : "Shrink"} the active view's area`,
      group: "workspace",
      run: () => refuse(workspace.growActive(sign * SIZE_STEP), "the active view's area fills the view area"),
    }),
  ),
  {
    id: "workspace:reset-layout",
    label: "Reset the layout",
    group: "workspace",
    // `asked`: the caller has asked already, as a script that lays out a state does.
    run: (args) =>
      store.askFirst({
        asked: args?.asked === true,
        title: "Reset the layout?",
        text: "Every view of this suite closes, its default views open, and the panes go back to their sizes.",
        action: "Reset the layout",
        run: () => {
          workspace.closeAll();
          store.set({ frame: { ...FRAME_DEFAULTS } });
          layOutDefault(store.get().suite);
        },
      }),
  },
  {
    id: "workspace:show-plugins",
    label: "Show the plugins",
    group: "workspace",
    enabled: () => commands.has("about:open"),
    run: () => commands.execute("about:open"),
  },
];

const MAC = /Mac|iPhone|iPad/.test(navigator.platform);

/** A chord as the keyboard shows it: `Accel` the platform's Ctrl or ⌘. */
export const shownChord = (chord: string): string => chord.replace(/\bAccel\b/g, MAC ? "⌘" : "Ctrl");

/** The chord a command runs on now, as shown; null where it has none. */
export function chordOf(id: string): string | null {
  const bound = commands.list().find((each) => each.id === id)?.keys[0];
  return bound ? shownChord(bound) : null;
}

/** Register the host's commands, under their owners `app` and `workspace`. */
export function registerHostCommands(): void {
  for (const command of APP) commands.register(command, "app");
  for (const command of WORKSPACE) commands.register(command, "workspace");
}
