// The object a plugin is handed: WorkbenchApi, made of the host's parts. One per plugin, so what a
// plugin registers is known by its owner.

import { api } from "../shared/api";
import type { WorkbenchApi } from "../shared/workbench-api";
import { commands } from "./commands";
import { store } from "./state";
import { revs, workspace } from "./workspace";

/** The cut's range: the server's window in z, nm. */
export const Z_RANGE = [-10, 15] as const;

export function setCut(run: string, z: number): void {
  if (!Number.isFinite(z)) return;
  const clamped = Math.min(Z_RANGE[1], Math.max(Z_RANGE[0], z));
  store.set({ cuts: { ...store.get().cuts, [run]: clamped } }, "cut");
}

export function workbenchFor(owner: string): WorkbenchApi {
  return {
    version: 1,
    data: {
      tree: api.tree, map: api.map, cut: api.cut, field3d: api.field3d, mesh: api.mesh, raster: api.raster,
      outline: api.outline, probe: api.probe, contour: api.contour, structure: api.structure,
    },
    views: {
      register: (kind) => workspace.registerKind(kind),
      open: (kind, run, quantity) => workspace.open(kind, run, quantity),
      active: () => workspace.active(),
      changed: (viewId) => store.get().active === viewId && store.set({}, "properties"),
    },
    commands: {
      register: (command) => commands.register(command, owner),
      execute: (id, args) => commands.execute(id, args),
      list: () => commands.list(),
    },
    state: {
      cut: (run) => store.get().cuts[run] ?? 0,
      setCut,
      theme: () => store.get().theme,
      selection: () => store.get().selection,
      on: (event, listener) => store.on(event, listener),
    },
    drawn(viewId) {
      revs[viewId] = (revs[viewId] ?? 0) + 1;
    },
  };
}
