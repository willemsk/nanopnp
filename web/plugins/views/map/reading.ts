// The map's marks read from the server, again on each of their topics, and what a choice that is gone says.

import type { Marks } from "../../../src/scenes";
import { NUMBERS } from "../source";
import { reasonOf } from "../words";
import { announce, describe } from "./finding";
import type { MapState } from "./state";
import { refreshStrip } from "./tools";
import { hintOf, keysOf } from "./words";

// Listen on the marks' topics; returns whether any is newly listened on.
const listenMarks = (on: MapState, named: string[]): boolean => {
  const topics = [...new Set([...named, NUMBERS])];
  const key = [...topics].sort().join("\n");
  if (key === on.marksListening.key) return false;
  for (const stop of on.marksListening.stop) stop();
  on.marksListening = { key, stop: topics.map((topic) => on.workbench.server.on(topic, () => void readMarks(on))) };
  return topics.length > 0;
};

export async function readMarks(on: MapState): Promise<void> {
  const name = on.scene?.head.marks;
  if (!name) {
    on.marks = null;
    on.root.setAttribute("aria-keyshortcuts", keysOf({}));
    refreshStrip(on);
    return;
  }
  on.marksAsked += 1;
  const asked = on.marksAsked;
  const heard = on.workbench.server.heard();
  try {
    const found = await on.workbench.server.read<Marks>(name, on.own);
    if (on.disposed || asked !== on.marksAsked) return;
    const before = on.marks?.vertices?.points.length ?? 0;
    on.marks = found;
    // Where the server holds the chosen vertex, the map draws its choice. A vertex the marks no longer
    // choose, deleted, its edit dropped or its tool left, is said gone, not described from the old marks.
    const count = found.vertices?.points.length ?? 0;
    if (found.writes.choose && on.dragged === null) {
      const index = found.vertices?.chosen;
      if (typeof index === "number" && index < count) {
        if (on.chosen?.kind !== "vertex" || on.chosen.index !== index) {
          on.chosen = { kind: "vertex", index };
          on.target = null;
          on.line.set(describe(on, on.chosen));
        }
      }
    }
    if (
      on.chosen?.kind === "vertex" &&
      on.dragged === null &&
      (on.chosen.index >= count || (found.writes.choose && found.vertices?.chosen !== on.chosen.index))
    ) {
      const gone = on.chosen.index;
      on.chosen = null;
      on.target = null;
      // Said only where the vertex went; a choice the server has not yet heard keeps the readout's height.
      if (!on.holding && (count < before || gone >= count)) {
        on.line.set(
          count > 0 && count < before
            ? `Vertex ${gone + 1} deleted. No vertex is chosen. ${hintOf(found.writes)}`
            : hintOf(found.writes),
        );
      }
    }
    on.root.setAttribute("aria-keyshortcuts", keysOf(found.writes));
    const fresh = listenMarks(on, found.topics ?? []);
    refreshStrip(on);
    announce(on, found);
    on.drawMarks();
    on.workbench.views.changed(on.context.id);
    on.workbench.drawn(on.context.id);
    // A write heard before its topics were listened on may be newer than the marks read.
    if (fresh && on.workbench.server.heard() !== heard) void readMarks(on);
  } catch (error) {
    if (on.disposed || asked !== on.marksAsked) return;
    on.line.set(`Could not load the marks. ${reasonOf(error)}`);
  }
}
