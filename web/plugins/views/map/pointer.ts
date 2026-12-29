// The pointer on the map: a click places, picks or moves, a drag pans, moves a mark or draws a box of vertices, and a
// move reads out. A dragged cut tells the plugin where it is as it moves (D6).

import { moving } from "../marks";
import { measure, pickTo, readValue } from "./acts";
import { describe, edgeAt, handleNamed, hasLayer, hitAt, lineAt, nearestProbe } from "./finding";
import { gestures } from "./gestures";
import { toPlane } from "./layout";
import { readMarks } from "./reading";
import type { MapState } from "./state";
import { hintOf, hundredths, nm, within } from "./words";

// The vertices' outline drawn by the marks in place of the scene's layer, and given back.
function reshape(on: MapState): void {
  const layer = on.marks?.vertices?.layer ?? null;
  on.reshaping = { layer: layer !== null && hasLayer(on, layer) ? layer : null, settling: false };
  if (on.reshaping.layer !== null && on.shown(on.reshaping.layer)) {
    on.drawing.show(on.reshaping.layer, false);
    on.schedule();
  }
}

function reshaped(on: MapState): void {
  if (on.reshaping === null) return;
  const { layer } = on.reshaping;
  on.reshaping = null;
  if (layer !== null && hasLayer(on, layer)) {
    on.drawing.show(layer, on.shown(layer));
    on.schedule();
  }
  on.drawMarks();
}

/** Listen for the pointer over the map; returns the function that stops. */
export function listenPointer(on: MapState): () => void {
  // A double click on the outline's edge inserts a vertex at its middle.
  const onDouble = (event: MouseEvent): void => {
    if (!on.marks?.writes.insert || on.tool !== "select") return;
    const box = on.plot.getBoundingClientRect();
    const edge = edgeAt(on, event.clientX - box.left, event.clientY - box.top);
    if (edge === null) return;
    event.preventDefault();
    on.target = null;
    void on.write("insert", { edge });
  };
  on.root.addEventListener("dblclick", onDouble);

  const stopGestures = gestures(on.root, {
    plot: () => on.plot.getBoundingClientRect(),
    hit: (x, y, shift) => hitAt(on, x, y, shift),
    pan(dx, dy) {
      if (on.camera === null) return;
      on.gestured();
      on.panBy(-dx / on.camera.scale, dy / on.camera.scale);
    },
    zoom(factor, x, y) {
      on.gestured();
      on.zoomAbout(factor, x, y);
    },
    click(x, y) {
      if (on.camera === null || on.scene === null) return;
      const [r, z] = toPlane(on.camera, on.at.plot, x, y);
      const [rh, zh] = [hundredths(r), hundredths(z)];
      if (on.tool === "pan") {
        on.camera = { centre: [r, z], scale: on.camera.scale };
        on.fitted = false;
        on.zoomed = null;
        on.cameraMoved();
        on.line.set(`Centred at r = ${nm(r)}, z = ${nm(z)}.`);
        on.schedule();
        return;
      }
      if (on.tool === "ruler") {
        const end: [number, number] = [r, z];
        if (on.ruler === null || on.ruler.ends.length !== 1) {
          on.rulerAsked += 1;
          on.ruler = { ends: [end], to: null, texts: null };
          on.line.set(`The ruler from r = ${nm(r)}, z = ${nm(z)}: a click sets its other end.`);
        } else {
          on.ruler.ends.push(end);
          measure(on);
        }
        on.pending = null;
        on.drawMarks();
        return;
      }
      // Under *Move*, a click moves the chosen cut, vertex or grip there: a single-pointer way to move a mark that
      // is otherwise dragged (WCAG 2.2 2.5.7). The mark stays chosen, and the mode is left.
      if (on.tool === "move" && on.chosen !== null && on.chosen.kind !== "pick") {
        const mark = on.chosen;
        if (mark.kind === "cut") {
          const cut = on.marks?.cuts.find((each) => each.id === mark.id);
          if (cut) void on.write("cut", { id: cut.id, axis: cut.axis, at_nm: cut.axis === "r" ? rh : zh });
        } else if (mark.kind === "handle") {
          const handle = handleNamed(on, mark.id);
          if (handle) void on.write("handle", { id: handle.id, at_nm: handle.axis === "r" ? rh : zh });
        } else void on.write("vertex", { index: mark.index, r_nm: rh, z_nm: zh });
        on.target = null;
        on.setTool("move");
        return;
      }
      // With no mode pressed, a click on empty canvas lets the chosen mark go and moves nothing.
      if (on.tool === "select" && on.chosen !== null && on.chosen.kind !== "pick") {
        const mark = on.chosen;
        // A click on the outline's edge is the first of a double click that inserts there.
        if (mark.kind === "vertex" && on.marks?.writes.insert && edgeAt(on, x, y) !== null) return;
        if (mark.kind === "vertex" && on.marks?.writes.choose) void on.write("choose", { index: null });
        on.chosen = null;
        on.target = null;
        on.line.set(hintOf(on.marks?.writes ?? {}));
        on.drawMarks();
        return;
      }
      on.chosen = null;
      on.pending = null;
      if (on.tool === "probe" || on.tool === "cut") on.placed = { mark: on.tool, at: [rh, zh] };
      if (on.tool === "probe") void on.write("probe", { r_nm: rh, z_nm: zh });
      else if (on.tool === "cut") void on.write("cut", { axis: "r", at_nm: rh });
      else if (on.marks?.writes.pick) {
        // A line within reach is picked before the region under the pointer.
        const near = lineAt(on, x, y);
        let picked: string | null = near;
        for (const layer of near === null ? on.scene.head.layers : []) {
          if (layer.kind !== "regions" || !layer.pick || !on.shown(layer.id)) continue;
          if (
            within(
              layer.rings.map((ring) => on.scene?.points(ring) ?? new Float32Array()),
              r,
              z,
            )
          )
            picked = layer.pick;
        }
        pickTo(on, picked);
      }
      on.drawMarks();
    },
    drag(hit, x, y, phase) {
      if (on.camera === null || hit.kind === "plane") return;
      if (hit.kind === "span") {
        // Shift and a press on a vertex select the run from the chosen vertex to it, the shorter way round.
        if (phase === "end" || phase === "cancel") {
          on.target = null;
          void on.write("select", { index: hit.index, span: true });
        }
        return;
      }
      if (hit.kind === "box") {
        if (phase === "start") on.box = [x, y, x, y];
        else if (phase === "move" && on.box !== null) on.box = [on.box[0], on.box[1], x, y];
        else if (phase === "end" && on.box !== null) {
          const [r0, z0] = toPlane(on.camera, on.at.plot, on.box[0], on.box[1]);
          const [r1, z1] = toPlane(on.camera, on.at.plot, x, y);
          on.box = null;
          on.target = null;
          void on.write("select", {
            box_nm: [Math.min(r0, r1), Math.max(r0, r1), Math.min(z0, z1), Math.max(z0, z1)],
          });
        } else on.box = null;
        on.drawMarks();
        return;
      }
      // The point under the pointer by the camera it was held with; a map fitted before the press fits again
      // once the mark is let go.
      const [r, z] = toPlane(on.camera, on.at.plot, x, y);
      const released = on.holding && (phase === "end" || phase === "cancel");
      on.holding = phase === "start" || phase === "move";
      if (released && on.fitted) {
        on.fit();
        on.schedule();
      }
      if (hit.kind === "handle") {
        const handle = handleNamed(on, hit.id);
        if (!handle) return;
        const position = hundredths(handle.axis === "r" ? r : z);
        if (phase === "start") {
          on.chosen = hit;
          on.target = null;
          on.dragged = { kind: "handle", id: handle.id, at: handle.at_nm };
          on.line.set(describe(on, hit));
        } else if (phase === "move") {
          on.dragged = { kind: "handle", id: handle.id, at: position };
          on.line.set(`${handle.label}: ${handle.axis} = ${nm(position)}`);
        } else if (phase === "end") {
          on.chosen = null;
          on.target = null;
          on.dragged = { kind: "handle", id: handle.id, at: position };
          void on
            .write("handle", { id: handle.id, at_nm: position })
            .then(() => readMarks(on))
            .finally(() => {
              on.dragged = null;
              on.drawMarks();
            });
        } else {
          on.dragged = null;
        }
      } else if (hit.kind === "cut") {
        const cut = on.marks?.cuts.find((each) => each.id === hit.id);
        if (!cut) return;
        // Either half's line moves the one cut, held at its radius.
        const along = cut.axis === "r" ? r : z;
        const position = hundredths(cut.mirrored ? Math.abs(along) : along);
        if (phase === "start") {
          on.chosen = hit;
          on.target = null;
          on.dragged = { kind: "cut", id: cut.id, at: cut.at_nm };
          on.line.set(describe(on, hit));
        } else if (phase === "move") {
          on.dragged = { kind: "cut", id: cut.id, at: position };
          moving(cut.id, position);
          on.line.set(`Cut ${cut.id}: ${cut.axis} = ${nm(position)}`);
        } else if (phase === "end") {
          // A drag leaves no mark chosen: only a click chooses one for the next click to move.
          on.chosen = null;
          on.target = null;
          on.dragged = { kind: "cut", id: cut.id, at: position };
          void on
            .write("cut", { id: cut.id, axis: cut.axis, at_nm: position })
            .then(() => readMarks(on))
            .finally(() => {
              on.dragged = null;
              moving(cut.id, null);
              on.drawMarks();
            });
        } else {
          on.dragged = null;
          moving(cut.id, null);
        }
      } else {
        const position: [number, number] = [hundredths(r), hundredths(z)];
        if (phase === "start") {
          on.chosen = hit;
          on.target = null;
          if (on.marks?.writes.choose) void on.write("choose", { index: hit.index });
          on.line.set(describe(on, hit));
        } else if (phase === "move") {
          on.dragged = { kind: "vertex", index: hit.index, at: position };
          if (on.reshaping === null) reshape(on);
          on.line.set(`Vertex ${hit.index + 1}: r = ${nm(position[0])}, z = ${nm(position[1])}`);
        } else if (phase === "end") {
          on.chosen = null;
          on.target = null;
          on.dragged = { kind: "vertex", index: hit.index, at: position };
          if (on.reshaping === null) reshape(on);
          const asked = on.reshaping;
          const drawnBefore = on.sceneDraws;
          void on
            .write("vertex", { index: hit.index, r_nm: position[0], z_nm: position[1] })
            .then(() => readMarks(on))
            .finally(() => {
              on.dragged = null;
              // The scene's outline returns once the scene is read again with the corner written, at
              // once where it was read meanwhile or the scene has no such layer.
              if (on.reshaping !== null && on.reshaping === asked) {
                const { layer } = on.reshaping;
                if (layer === null || !hasLayer(on, layer) || on.sceneDraws > drawnBefore) reshaped(on);
                else on.reshaping.settling = true;
              }
              on.drawMarks();
            });
        } else {
          on.dragged = null;
          reshaped(on);
        }
      }
      on.drawMarks();
    },
    hover(x, y) {
      if (on.camera === null) return;
      on.hovering = true;
      const hit = hitAt(on, x, y);
      on.root.style.cursor =
        on.tool === "pan"
          ? "grab"
          : hit.kind === "vertex"
            ? "move"
            : hit.kind === "handle"
              ? handleNamed(on, hit.id)?.axis === "z"
                ? "ns-resize"
                : "ew-resize"
              : hit.kind === "cut"
                ? on.marks?.cuts.find((each) => each.id === hit.id)?.axis === "z"
                  ? "ns-resize"
                  : "ew-resize"
                : "";
      const [r, z] = toPlane(on.camera, on.at.plot, x, y);
      if (on.tool === "ruler" && on.ruler !== null && on.ruler.ends.length === 1) {
        on.ruler.to = [r, z];
        on.drawMarks();
      }
      if (on.pending !== null || on.chosen !== null || on.dragged !== null) return;
      const probe = nearestProbe(on, x, y);
      if (probe) {
        on.line.set(`${probe.text} at r = ${nm(probe.r_nm)}, z = ${nm(probe.z_nm)}`);
        return;
      }
      on.line.set(`r = ${nm(r)}, z = ${nm(z)}`);
      readValue(on, r, z);
    },
    leave() {
      on.root.style.cursor = "";
      if (on.hovering) {
        on.hovering = false;
        if (on.fitted) {
          on.fit();
          on.schedule();
        }
      }
    },
  });
  return () => {
    stopGestures();
    on.root.removeEventListener("dblclick", onDouble);
  };
}
