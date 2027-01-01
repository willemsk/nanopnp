// The map of the (r, z) plane (D3 to D7): it reads its scene from its
// subject's source, draws it on one WebGL canvas, and draws its axes, bars, points, labels and marks
// over it. The canvas is kept while the view is moved, hidden and shown again, unless the drawing rested. Its state is
// `MapState`'s, and the parts beside this file act on it.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { isPinned, unpin } from "../cameras";
import { frame, nextButton, nextHeld } from "../chrome";
import { moving } from "../marks";
import { inWords } from "../words";
import { act, link } from "./acts";
import { describe, pickedTitles } from "./finding";
import { keyAction } from "./gestures";
import { vertexHalf } from "./layout";
import { listenPointer } from "./pointer";
import { dropRanges, over, properties } from "./properties";
import { readMarks } from "./reading";
import { sceneOf } from "./scene";
import { MapState } from "./state";
import { refreshStrip } from "./tools";
import { hintOf, lookOf, MapSource } from "./words";

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, top, bottom, stale } = frame(element, "map");
  const on = new MapState(context, workbench, top, body, bottom);
  // The button that leads to what is missing, under that note or, over a drawing, under the column's first.
  const onward = (): HTMLButtonElement | null =>
    nextButton((id, args) => workbench.commands.execute(id, args), on.line.set, on.scene?.head.next);

  const onKey = (event: KeyboardEvent): void => {
    if (event.target !== on.root) return;
    const action = keyAction(event);
    if (action !== null && act(on, action)) {
      event.preventDefault();
      event.stopPropagation();
    }
  };
  on.root.addEventListener("keydown", onKey);
  on.root.addEventListener("focus", () => {
    if (on.pending === null && on.chosen === null) on.line.set(hintOf(on.marks?.writes ?? {}));
  });
  const stopPointer = listenPointer(on);

  // The pointer's readout stays while the pointer moves onto it, and clears once it leaves the view
  // (WCAG 2.2 1.4.13).
  const leftView = (): void => {
    if (on.pending === null && on.chosen === null && on.dragged === null) on.line.set("");
  };
  element.addEventListener("pointerleave", leftView);

  const source = new MapSource(
    workbench,
    context,
    (read) => {
      const found = sceneOf(read);
      const first = on.scene === null;
      const marksBefore = on.scene?.head.marks;
      const windowBefore = on.scene?.head.window_nm;
      on.scene = found;
      dropRanges(on, found.head.bars);
      on.root.setAttribute("aria-label", `Map of ${found.head.title || "the (r, z) plane"}`);
      on.chooser.draw(found.head.choosers);
      stale(found.head.stale);
      on.places.draw(found.head.places);
      if (JSON.stringify(found.head.commands ?? []) !== on.commanded) on.command();
      on.blank = found.head.layers.length === 0;
      on.empty.hidden = !on.blank;
      on.emptySaid.textContent = on.blank ? (found.head.notes[0] ?? "Nothing to draw.") : "";
      const focus = nextHeld(on.empty);
      on.empty.replaceChildren(on.emptySaid, ...[on.blank ? onward() : null].filter((each) => each !== null));
      focus();
      on.furniture.next = on.blank ? null : onward();
      on.tools?.enable(!on.blank);
      // A scene read after a dragged corner's write draws the outline again; one read during the drag
      // keeps it hidden.
      on.sceneDraws += 1;
      if (on.reshaping?.settling === true) on.reshaping = null;
      const hidden = on.reshaping?.layer ?? null;
      on.drawing.setScene(found, on.look, (id) => on.shown(id) && id !== hidden);
      const moved = windowBefore?.some((each, k) => each !== found.head.window_nm[k]) === true;
      // A map mounted linked keeps the shared camera its pin applied rather than fitting over it.
      const shared = first && on.camera !== null && isPinned(context.id);
      on.remeasure();
      on.place();
      if ((first && !shared) || (on.fitted && moved)) on.fit();
      on.schedule();
      if (first || found.head.marks !== marksBefore || (on.marks === null && found.head.marks)) void readMarks(on);
      if (on.pickSaid) {
        on.pickSaid = false;
        const titles = pickedTitles(on);
        on.line.set(
          on.chosen?.kind === "pick"
            ? describe(on, on.chosen)
            : titles.length > 0
              ? `${inWords(titles)} selected.`
              : "Nothing selected.",
        );
      }
      workbench.views.changed(context.id);
    },
    () => over(on),
  );

  const stopTheme = workbench.state.on("theme", () => {
    on.look = lookOf(on.root, workbench.state.theme());
    on.drawing.restyle(on.look);
    on.remeasure();
    on.schedule();
  });
  const observer = new ResizeObserver(() => {
    on.refits = 0;
    on.place();
    on.schedule();
  });
  observer.observe(on.root);
  refreshStrip(on);
  // A bar's end shows its box in the properties pane.
  on.furniture.endPressed = (bar, end) =>
    void workbench.commands.execute("app:show-property", { field: `bar:${bar}:${end}` });
  // A subject opened `linked: yes`, as each of two maps side by side, mounts linked until the user unlinks it.
  if (on.kept.linked ?? context.subject.linked === "yes") link(on, true, false);

  await source.read();

  return {
    resize() {
      on.place();
      on.schedule();
    },
    rest: () => on.drawing.rest(),
    wake: () => on.drawing.wake(),
    drawings() {
      return on.drawing.read();
    },
    properties: () => properties(on, source),
    // A coloured layer's values are as many as its points, megabytes on a charge map: the probe names the layers.
    measures: { values: () => on.drawing.coloured(), objects: () => on.drawing.objects(), kept: () => on.drawing.kept },
    probe() {
      const plot = on.plot.getBoundingClientRect();
      return {
        layers: on.scene?.head.layers.map((layer) => layer.id) ?? [],
        shown: on.scene?.head.layers.filter((layer) => on.shown(layer.id)).map((layer) => layer.id) ?? [],
        triangles: on.drawing.triangles(),
        outlined: on.drawing.outlined(),
        edged: on.drawing.edged(),
        picked:
          on.scene?.head.layers
            .filter((layer) => (layer.kind === "lines" || layer.kind === "regions") && layer.role === "picked")
            .map((layer) => layer.id) ?? [],
        range: on.scene ? Object.values(on.scene.head.bars).map((bar) => [bar.low, bar.high]) : [],
        bars: Object.fromEntries(
          Object.entries(on.scene?.head.bars ?? {}).map(([name, bar]) => [
            name,
            {
              scale: bar.scale,
              span: bar.span,
              ticks: bar.ticks,
              low: bar.low,
              high: bar.high,
              low_text: bar.low_text,
              high_text: bar.high_text,
              reversed: bar.reversed,
            },
          ]),
        ),
        coloured: on.drawing.colouredLayers(),
        linked: isPinned(context.id),
        probes: on.marks?.probes ?? [],
        hovered: on.hovered,
        ruler: on.ruler === null ? null : { ends: on.ruler.ends, texts: on.ruler.texts },
        readout: on.line.element.textContent,
        cuts: on.marks?.cuts.map(({ id, axis, at_nm }) => ({ id, axis, at_nm })) ?? [],
        scene: on.sceneDraws,
        vertices: on.marks?.vertices?.points ?? null,
        selected: on.marks?.vertices?.selected ?? [],
        vertexHalf:
          on.camera === null || !on.marks?.vertices
            ? null
            : vertexHalf(on.marks.vertices.points, on.marks.vertices.closed !== false, on.camera),
        box: on.box,
        places: on.scene?.head.places ?? [],
        tools: on.markTools().map(({ id, held }) => ({ id, held: held ?? null })),
        handles: on.marks?.handles?.map(({ id, axis, at_nm, span_nm }) => ({ id, axis, at_nm, span_nm })) ?? [],
        chosen: on.chosen,
        pending: on.pending,
        tool: on.tool,
        outline: on.reshaping !== null,
        theme: on.look.theme,
        camera: on.camera,
        plot: { left: plot.left, top: plot.top, width: plot.width, height: plot.height },
        pixels: on.drawing.pixels,
        frames: on.drawing.frames,
        shifted: on.drawing.shifted,
        frameMs: Math.round(on.drawing.frameMs * 10) / 10,
        // How many canvases the view made: one, kept while it is moved, hidden and shown again, unless it rested.
        canvasCreated: on.drawing.canvases,
        contextLost: on.drawing.contextLost,
      };
    },
    dispose() {
      on.disposed = true;
      unpin(context.id);
      window.clearTimeout(on.resting);
      if (on.frameAsked) cancelAnimationFrame(on.frameAsked);
      if (on.dragged?.kind === "cut") moving(on.dragged.id, null);
      observer.disconnect();
      stopPointer();
      element.removeEventListener("pointerleave", leftView);
      stopTheme();
      for (const stop of on.marksListening.stop) stop();
      on.root.removeEventListener("keydown", onKey);
      source.dispose();
      on.drawing.dispose();
    },
  };
}
