// The equations's renderer, a stub of item 1: it reads its scene and says what it holds. WP8.05's
// lane B replaces it.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { frame, readout } from "../chrome";
import { Source } from "../source";

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, bottom } = frame(element, "equations");
  const line = readout();
  bottom.append(line.element);
  const source = new Source(workbench, context, "read", (scene) => {
    body.textContent = Object.keys(scene).join(", ");
    workbench.drawn(context.id);
  });
  await source.read();
  return { dispose: () => source.dispose() };
}
