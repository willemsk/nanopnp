// The wrapper that fits the portable plugin to JupyterLab's mechanism: a JupyterFrontEndPlugin that asks for
// the workbench by its token and hands it to the plugin's own activate.
import { IWorkbench } from "@kitspike/workbench";
import type { WorkbenchApi } from "./shared/workbench-api";
import plugin from "./index";

export default {
  id: `@kitspike/${plugin.name}:plugin`,
  description: `The ${plugin.name} plugin, written for workbench API ${plugin.api}.`,
  autoStart: true,
  requires: [IWorkbench],
  activate: (_app: unknown, workbench: WorkbenchApi) => {
    if (workbench.version !== plugin.api) throw new Error(`${plugin.name} needs workbench API ${plugin.api}`);
    return plugin.activate(workbench);
  },
};
