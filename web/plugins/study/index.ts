// The workbench's own plugin `study`: the Study suite's tools, each served, under a study (D2). The plugin's Python
// side lists the tools, builds each form and takes each value; this module only registers them.

import type { Plugin } from "../../src/workbench-api";

const NAME = "study";

/** A tool as the read `tools` lists it. */
interface Listed {
  id: string;
  title: string;
  paths: string[];
  topics: string[];
}

const plugin: Plugin = {
  name: NAME,
  api: 0,
  async activate(workbench) {
    const listed = await workbench.server.read<Listed[]>("tools");
    for (const tool of listed) {
      workbench.tools.register({
        id: tool.id,
        suite: NAME,
        title: tool.title,
        paths: tool.paths,
        topics: tool.topics,
        served: { read: `${NAME}/pane`, write: `${NAME}/set` },
      });
    }
  },
};

export default plugin;
