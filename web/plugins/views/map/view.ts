// The map's renderer, a stub of item 1: it reads its scene and says what it holds. WP8.05's
// lane A replaces it.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { frame, readout } from "../chrome";
import { Source } from "../source";

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, bottom } = frame(element, "map");
  const line = readout();
  bottom.append(line.element);
  const source = new Source(workbench, context, "arrays", (scene) => {
    body.textContent = `${Object.keys(scene.arrays).length} arrays, ${(scene.head.layers as unknown[]).length} layers`;
    workbench.drawn(context.id);
  });
  await source.read();
  return { dispose: () => source.dispose() };
}
