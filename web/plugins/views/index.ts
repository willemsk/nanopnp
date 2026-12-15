// The workbench's own plugin `views`: the six views every suite opens, the map of the (r, z) plane,
// the plot, the molecule, the equations, a table alone and a field revolved about the axis in 3D (D1). Each draws the scene its
// subject's `source` reads (D2, `scenes.d.ts`). A kind's renderer is a chunk of its own, imported at
// its first mount, so a page that opens none loads this module and the style sheets alone. A kind
// describes its keys at the element that takes them, not at its panel.

import type { Plugin, ViewContext, ViewHandle, WorkbenchApi } from "../../src/workbench-api";

/** What a kind's chunk exports: its mount, given the workbench as well as the host's two. */
export type Mount = (element: HTMLElement, context: ViewContext, workbench: WorkbenchApi) => Promise<ViewHandle>;

const TITLES: Record<string, string> = {
  map: "Map",
  plot: "Plot",
  molecule: "Molecule",
  equations: "Equations",
  table: "Table",
  revolved: "Revolution",
};

const chunks: Record<string, () => Promise<{ mount: Mount }>> = {
  map: () => import("./map/view"),
  plot: () => import("./plot/view"),
  molecule: () => import("./molecule/view"),
  equations: () => import("./equations/view"),
  table: () => import("./table/view"),
  revolved: () => import("./revolved/view"),
};

const plugin: Plugin = {
  name: "views",
  api: 0,
  activate(workbench) {
    for (const [noun, load] of Object.entries(chunks)) {
      workbench.views.register({
        kind: `views:${noun}`,
        title: (context) => context.subject.title ?? TITLES[noun],
        async mount(element, context) {
          const { mount } = await load();
          return mount(element, context, workbench);
        },
      });
    }
  },
};

export default plugin;
