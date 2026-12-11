// The workbench's own plugin `meso`: the Meso suite's tools, each served, over a continuum model (D2). The plugin's
// Python side lists the tools and serves each form; this module registers them.

import type { Plugin } from "../../src/workbench-api";

const plugin: Plugin = {
  name: "meso",
  api: 0,
  activate() {},
};

export default plugin;
