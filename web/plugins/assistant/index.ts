// The workbench's own plugin `assistant`: the assistant of the open project. Its Python side, the reads and writes of
// `suites/assistant.py`, keeps the service, the switch, the key, the conversations and the turn. No screen is built
// yet, so it registers nothing here; its folder is what has the server serve that side.

import type { Plugin } from "../../src/workbench-api";

const plugin: Plugin = {
  name: "assistant",
  api: 0,
  activate() {},
};

export default plugin;
