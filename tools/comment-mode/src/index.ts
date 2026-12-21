// Comment Mode, the workbench's development plugin. Its Python side registers it only where NANOPNP_DEV_TOOLS=1, so a
// user's workbench, the browser suite and the design renders never load it. Accel Shift K, or the palette's
// Comment Mode, freezes the window with the host's picture of it and lists the comments pinned on it; Save writes
// them as a bundle through the plugin's write `save`. See tools/comment-mode/README.md.
//
// It imports only the types of the interface, from the workbench's own file, so nothing of the workbench is bundled.

import type { Plugin } from "../../../web/src/workbench-api";
import { Frozen } from "./frozen";
import { listen } from "./telemetry";

const plugin: Plugin = {
  name: "comments",
  api: 0,
  activate(workbench) {
    listen();
    let open: Frozen | null = null;
    let freezing = false;
    workbench.commands.register({
      id: "comments:toggle",
      label: "Comment Mode",
      keys: ["Accel Shift K"],
      async run() {
        if (open !== null) {
          open.close();
          return;
        }
        if (freezing) return;
        freezing = true;
        try {
          open = await Frozen.open(workbench, () => {
            open = null;
          });
        } catch (error) {
          workbench.notify(`Comment Mode could not freeze the window: ${String(error)}`);
        } finally {
          freezing = false;
        }
      },
    });
  },
};

export default plugin;
