// The workbench's own plugin `assistant`: the assistant of the open project. Its Python side, the reads and writes of
// `suites/assistant.py`, keeps the service, the switch, the key, the conversations and the turn. The frame draws the
// assistant's column itself (ADR-004), and this module registers the view `assistant:sent`, *Sent data*, which lists
// what a conversation, its subject's `conversation`, sent to its service.

import type { Plugin } from "../../src/workbench-api";
import { mountSent } from "./sent";

const plugin: Plugin = {
  name: "assistant",
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: "assistant:sent",
      title: () => "Sent data",
      mount: (element, context) => mountSent(element, context, workbench),
    });
  },
};

export default plugin;
