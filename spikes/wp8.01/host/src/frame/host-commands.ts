// The host's own commands: the workspace's, the theme, the density, the palette, and moving between regions (F6).

import { commands } from "../platform/commands";
import { palette } from "../platform/Palette";
import { store } from "../platform/state";
import { workspace } from "../platform/workspace";

/** A press of Grow or Shrink moves a separator 64 px, four of its arrow key's steps. */
const GROW = 64;
const FOCUSABLE = 'button:not([disabled]), input:not([disabled]), select, a[href], [tabindex="0"]';

function region(step: 1 | -1): void {
  const regions = [...document.querySelectorAll<HTMLElement>("[data-region]")];
  const at = regions.findIndex((r) => r.contains(document.activeElement));
  // From outside every region, F6 starts at the first and Shift+F6 at the last.
  const from = at >= 0 ? at : step > 0 ? -1 : regions.length;
  for (let k = 1; k <= regions.length; k++) {
    const next = regions[((from + step * k) % regions.length + regions.length) % regions.length];
    const target =
      next.dataset.region === "workspace"
        ? workspace.focusTarget()
        : [...next.querySelectorAll<HTMLElement>(FOCUSABLE)].find((el) => el.offsetParent !== null && el.tabIndex >= 0);
    if (target) return target.focus();
  }
}

export function registerHostCommands(): void {
  const host = (c: Parameters<typeof commands.register>[0]) => commands.register(c, "host");
  host({ id: "workspace:split-right", label: "Split right", group: "workspace", keys: ["Accel \\"], enabled: workspace.canSplit, run: () => workspace.split("split-right") });
  host({ id: "workspace:split-down", label: "Split down", group: "workspace", keys: ["Accel Shift \\"], enabled: workspace.canSplit, run: () => workspace.split("split-bottom") });
  host({ id: "workspace:move-next", label: "Move view to next group", group: "workspace", keys: ["Alt Shift ArrowRight"], enabled: workspace.canMove, run: () => workspace.moveNext() });
  host({ id: "workspace:grow", label: "Grow the active view's group", group: "workspace", keys: ["Alt Shift ="], enabled: workspace.canResize, run: () => workspace.resize(GROW) });
  host({ id: "workspace:shrink", label: "Shrink the active view's group", group: "workspace", keys: ["Alt Shift -"], enabled: workspace.canResize, run: () => workspace.resize(-GROW) });
  host({ id: "workspace:close", label: "Close view", group: "workspace", keys: ["Alt W"], enabled: () => workspace.active() !== null, run: () => workspace.close() });
  host({ id: "workspace:activate", label: "Activate view", group: "workspace", run: (args) => workspace.activate(String(args?.view ?? "")) });
  host({
    id: "app:toggle-theme",
    label: "Toggle dark theme",
    group: "app",
    keys: ["Alt Shift T"],
    run: () => {
      const theme = store.get().theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = theme;
      store.set({ theme }, "theme");
    },
  });
  host({
    id: "app:toggle-density",
    label: "Toggle compact density",
    group: "app",
    keys: ["Alt Shift D"],
    run: () => {
      const density = store.get().density === "compact" ? "comfortable" : "compact";
      if (density === "compact") document.documentElement.dataset.density = "compact";
      else delete document.documentElement.dataset.density;
      store.set({ density }, "density");
    },
  });
  host({ id: "app:palette", label: "Show all commands", group: "app", keys: ["Accel K", "Accel Shift P"], run: () => palette.open() });
  host({
    id: "app:edit-cut",
    label: "Edit the cut position z",
    group: "app",
    keys: ["Alt Z"],
    enabled: () => workspace.active() !== null,
    run: () => {
      const input = document.querySelector<HTMLInputElement>('[data-region="properties"] [data-cut] input');
      input?.focus();
      input?.select();
    },
  });
  host({ id: "app:next-region", label: "Next region", group: "app", keys: ["F6"], run: () => region(1) });
  host({ id: "app:previous-region", label: "Previous region", group: "app", keys: ["Shift F6"], run: () => region(-1) });
}
