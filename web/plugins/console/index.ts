// The workbench's own plugin `console`: the Python console of the bottom panel. Its Python side, the
// reads and writes of `suites/console.py`, serves the console's process; its tab is drawn here.

import type { Plugin } from "../../src/workbench-api";

const plugin: Plugin = {
  name: "console",
  api: 0,
  activate() {},
};

export default plugin;
