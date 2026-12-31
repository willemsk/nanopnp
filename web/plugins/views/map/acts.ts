// What the map does when it is asked: each action of its keys, and those of its strip, as a picture of the map saved, the
// ruler measured or the linked maps' camera shared.

import type { Hovered } from "../../../src/scenes";
import { pin, unpin } from "../cameras";
import { fileName, saveFile } from "../chrome";
import { reasonOf } from "../words";
import type { Camera } from "./draw";
import { choices, describe, handleNamed, positionOf, same } from "./finding";
import type { KeyAction } from "./gestures";
import { handleOf } from "./layout";
import type { MapState } from "./state";
import {
  BRING_MARGIN_PX,
  COARSE_NM,
  css,
  FINE_NM,
  frozenLook,
  hintOf,
  hundredths,
  inLight,
  isPickAnswer,
  type Measured,
  nm,
  PICTURE_SCALE,
  RULER_READ,
} from "./words";

// A tool of the marks pressed: one held says its reason; *Paste vertices* reads the clipboard and sends its text.
export function pressTool(on: MapState, id: string): void {
  const each = on.marks?.tools?.find((tool) => tool.id === id);
  if (each === undefined) return;
  if (each.held) {
    on.line.set(`${each.label}: ${each.held}`);
    return;
  }
  on.target = null;
  if (each.clipboard) {
    void pasteClipboard(on);
    return;
  }
  void on.write("tool", { id });
}

async function pasteClipboard(on: MapState): Promise<void> {
  let text: string;
  try {
    text = await navigator.clipboard.readText();
  } catch {
    on.line.set("The browser blocked access to the clipboard. Press Ctrl+V in the Vertices table instead.");
    return;
  }
  void on.write("paste", { text });
}

// A pick written, said in the readout once the scene read back draws it; where it answers the field the part picked
// sets, the properties pane shows that field, focused.
export const pickTo = (on: MapState, id: string | null): void => {
  on.pickSaid = true;
  void on.write("pick", { id }).then((answer) => {
    if (on.disposed || !isPickAnswer(answer)) return;
    void on.workbench.commands
      .execute("app:show-field", { item: answer.item, path: answer.field })
      .catch((error: unknown) => on.line.set(`Not shown: ${reasonOf(error)}`));
  });
};

// *Link* pins the map: linked maps share the camera last moved in any of them. A map mounted linked says nothing.
export function link(map: MapState, on: boolean, say = true): void {
  if (on) {
    pin("map", map.context.id, (given) => {
      const shared = given as Camera;
      map.camera = { centre: [shared.centre[0], shared.centre[1]], scale: shared.scale };
      map.fitted = false;
      map.zoomed = null;
      map.schedule();
    });
    map.cameraMoved();
  } else unpin(map.context.id);
  // An unlinked map keeps false, so that a subject opened linked stays unlinked once the user unlinks it.
  map.kept.linked = on;
  map.keep();
  map.tools?.set("link", on);
  if (say) map.line.set(on ? "Linked. Linked maps share one view." : "Unlinked.");
}

// A picture of the map: the drawing at twice its size in the light look, and the axes, bars, key, labels and
// marks painted over it as laid out, on white; the page's look is given back after.
export async function savePicture(on: MapState): Promise<void> {
  const shownScene = on.scene;
  if (shownScene === null || on.camera === null || on.saving) return;
  on.saving = true;
  try {
    const light = inLight(() => frozenLook(on.root, "light"));
    on.drawing.restyle(light);
    on.drawing.look(on.camera);
    const address = on.drawing.capture(PICTURE_SCALE);
    const image = new Image();
    image.src = address;
    await image.decode();
    const box = on.root.getBoundingClientRect();
    const picture = document.createElement("canvas");
    const painter = picture.getContext("2d");
    if (painter === null) throw new Error("The browser could not draw the picture.");
    inLight(() => {
      if (on.camera !== null) {
        on.furniture.draw(shownScene, light, on.at, on.camera, on.shown);
        on.drawMarks();
      }
      // The picture of a low map is taller than the map where the notes that scroll in the page need it.
      on.furniture.whole((height) => {
        picture.width = Math.round(box.width * PICTURE_SCALE);
        picture.height = Math.round(height * PICTURE_SCALE);
        painter.scale(PICTURE_SCALE, PICTURE_SCALE);
        painter.fillStyle = css(light.background);
        painter.fillRect(0, 0, box.width, height);
        painter.drawImage(image, on.at.plot.left, on.at.plot.top, on.at.plot.width, on.at.plot.height);
        on.furniture.paint(painter, on.root.getBoundingClientRect(), (name) => shownScene.table(name));
      });
    });
    const blob = await new Promise<Blob | null>((done) => picture.toBlob(done, "image/png"));
    if (blob === null) throw new Error("The browser could not draw the picture.");
    saveFile(blob, fileName(shownScene.head.title || "map", "png"));
    on.line.set("Picture saved.");
  } catch (error) {
    on.line.set(`Could not save the picture. ${reasonOf(error)}`);
  } finally {
    on.saving = false;
    on.drawing.restyle(on.look);
    on.schedule();
  }
}

// The ruler's ends measured by the server, its texts said in the readout and its distance drawn beside it.
export function measure(on: MapState): void {
  const measuring = on.ruler;
  if (measuring === null || measuring.ends.length !== 2) return;
  const [[r0, z0], [r1, z1]] = measuring.ends;
  measuring.to = null;
  on.rulerAsked += 1;
  const asked = on.rulerAsked;
  on.workbench.server
    .read<Measured>(RULER_READ, { r0_nm: r0, z0_nm: z0, r1_nm: r1, z1_nm: z1 })
    .then((texts) => {
      if (on.disposed || asked !== on.rulerAsked || on.ruler !== measuring) return;
      measuring.texts = texts;
      on.line.set(`Ruler: Δr = ${texts.dr}, Δz = ${texts.dz}, distance ${texts.distance}.`);
      on.drawMarks();
    })
    .catch((error: unknown) => {
      if (!on.disposed && asked === on.rulerAsked) on.line.set(`Could not measure the distance. ${reasonOf(error)}`);
    });
}

// The marks' own clear: the server takes its marks away, and the map lets go of what it chose.
export function clearMarks(on: MapState): void {
  on.chosen = null;
  on.pending = null;
  on.target = null;
  on.ruler = null;
  on.rulerAsked += 1;
  if (on.tool === "move") on.setTool("move");
  void on.write("clear", {});
  on.line.set("Marks cleared.");
  on.drawMarks();
}

// The value under the pointer, read where the scene names a `values` read: said after r and z where the readout
// still says that point and no newer point waits.
export function readValue(on: MapState, r: number, z: number): void {
  const name = on.scene?.head.values;
  if (!name) return;
  if (on.hoverInFlight) {
    on.hoverWaiting = [r, z];
    return;
  }
  on.hoverInFlight = true;
  on.workbench.server
    .read<Hovered>(name, { ...on.own, r_nm: r, z_nm: z })
    .then((found) => {
      if (on.disposed) return;
      on.hovered = { r_nm: r, z_nm: z, value: found.value, text: found.text };
      const said = `r = ${nm(r)}, z = ${nm(z)}`;
      if (on.hoverWaiting === null && on.line.element.textContent === said) on.line.set(`${said}, ${found.text}`);
    })
    // A point the read refuses says r and z alone.
    .catch(() => undefined)
    .finally(() => {
      on.hoverInFlight = false;
      const next = on.hoverWaiting;
      on.hoverWaiting = null;
      if (next !== null && !on.disposed) readValue(on, ...next);
    });
}

// A handle chosen outside the view: the camera fits the scene's window and the handle's segment.
function bringIn(on: MapState, id: string): void {
  const handle = handleNamed(on, id);
  if (handle === undefined || on.camera === null || on.scene === null) return;
  if (handleOf(handle, handle.at_nm, on.camera, on.at.plot).grip !== null) return;
  const [r0, r1, z0, z1] = on.scene.head.window_nm;
  const [low, high] = handle.span_nm;
  const [rs, zs] = handle.axis === "r" ? [[handle.at_nm], [low, high]] : [[low, high], [handle.at_nm]];
  const box = [Math.min(r0, ...rs), Math.max(r1, ...rs), Math.min(z0, ...zs), Math.max(z1, ...zs)];
  // A margin keeps a grip on the box's edge whole inside the plot, within reach of the pointer.
  const scale = Math.min(
    Math.max(on.at.plot.width - 2 * BRING_MARGIN_PX, 1) / Math.max(box[1] - box[0], 1e-9),
    Math.max(on.at.plot.height - 2 * BRING_MARGIN_PX, 1) / Math.max(box[3] - box[2], 1e-9),
  );
  on.camera = { centre: [(box[0] + box[1]) / 2, (box[2] + box[3]) / 2], scale };
  on.fitted = false;
  on.zoomed = null;
  on.cameraMoved();
  on.schedule();
}

export function act(on: MapState, action: KeyAction): boolean {
  if (on.camera === null) return false;
  switch (action.kind) {
    case "arrow": {
      const step = action.fine ? FINE_NM : COARSE_NM;
      if (on.pending !== null) {
        const [r, z] = on.pending.at;
        const dr = on.pending.mark === "cut" ? action.dr || action.dz : action.dr;
        const dz = on.pending.mark === "cut" ? 0 : action.dz;
        on.pending = { mark: on.pending.mark, at: [hundredths(r + dr * step), hundredths(z + dz * step)] };
        const where = `r = ${nm(on.pending.at[0])}, z = ${nm(on.pending.at[1])}`;
        on.line.set(
          on.pending.mark === "ruler"
            ? `The ruler's ${on.ruler?.ends.length === 1 ? "second" : "first"} end at ${where}. Enter sets it.`
            : on.pending.mark === "probe"
              ? `Probe at ${where}. Enter places it.`
              : `Cut at r = ${nm(on.pending.at[0])}. Enter places it.`,
        );
        on.drawMarks();
        return true;
      }
      // Several vertices selected step together, one write a press.
      if (on.chosen?.kind === "vertex" && on.selectedCount() > 1 && on.marks?.writes.shift) {
        void on.write("shift", { dr_nm: action.dr * step, dz_nm: action.dz * step });
        return true;
      }
      if (on.chosen !== null && on.chosen.kind !== "pick") {
        // A relative grip's value counts from its drawn place, which already holds the server's last move: each
        // step starts there, not from the step before.
        const relative = on.chosen.kind === "handle" && handleNamed(on, on.chosen.id)?.relative === true;
        const kept = on.target !== null && same(on.target.chosen, on.chosen) && !relative;
        const start = kept && on.target !== null ? on.target.at : positionOf(on, on.chosen);
        if (start === null) return true;
        if (on.chosen.kind === "handle") {
          const handle = handleNamed(on, on.chosen.id);
          if (!handle) return true;
          const delta = handle.axis === "r" ? action.dr || action.dz : action.dz || action.dr;
          const index = handle.axis === "r" ? 0 : 1;
          const next: [number, number] = [...start];
          next[index] = hundredths(start[index] + delta * step);
          on.target = { chosen: on.chosen, at: next };
          void on.write("handle", { id: handle.id, at_nm: next[index] });
        } else if (on.chosen.kind === "cut") {
          const id = on.chosen.id;
          const cut = on.marks?.cuts.find((each) => each.id === id);
          if (!cut) return true;
          const delta = cut.axis === "r" ? action.dr || action.dz : action.dz || action.dr;
          const index = cut.axis === "r" ? 0 : 1;
          const next: [number, number] = [...start];
          next[index] = hundredths(start[index] + delta * step);
          on.target = { chosen: on.chosen, at: next };
          void on.write("cut", { id, axis: cut.axis, at_nm: next[index] });
        } else {
          const next: [number, number] = [
            hundredths(start[0] + action.dr * step),
            hundredths(start[1] + action.dz * step),
          ];
          on.target = { chosen: on.chosen, at: next };
          void on.write("vertex", { index: on.chosen.index, r_nm: next[0], z_nm: next[1] });
        }
        return true;
      }
      on.panShare(action.dr, action.dz);
      return true;
    }
    case "zoom":
      on.zoomAbout(action.factor, on.at.plot.width / 2, on.at.plot.height / 2);
      return true;
    case "fit":
      on.fit();
      on.cameraMoved();
      on.schedule();
      return true;
    case "start": {
      if (!on.marks?.writes[action.mark]) {
        on.line.set(`This map does not support ${action.mark}s.`);
        return true;
      }
      if (on.ruler !== null && on.ruler.ends.length < 2) on.ruler = null;
      on.chosen = null;
      on.pending = { mark: action.mark, at: [hundredths(on.camera.centre[0]), hundredths(on.camera.centre[1])] };
      on.line.set(
        `${action.mark === "probe" ? "Probe" : "Cut"} at the centre. Arrows move it, Enter places it, Escape cancels.`,
      );
      on.drawMarks();
      return true;
    }
    case "ruler": {
      on.chosen = null;
      on.target = null;
      on.rulerAsked += 1;
      on.ruler = { ends: [], to: null, texts: null };
      on.pending = { mark: "ruler", at: [hundredths(on.camera.centre[0]), hundredths(on.camera.centre[1])] };
      on.line.set("The ruler's first end is at the centre. Arrows move it, Enter sets it, Escape cancels.");
      on.drawMarks();
      return true;
    }
    case "move": {
      if (!on.movesMarks(on.marks?.writes ?? {})) {
        on.line.set("This map has no marks to move.");
        return true;
      }
      if (on.chosen === null || on.chosen.kind === "pick") {
        on.line.set("No mark is chosen. Press [ or ], or click a mark, to choose one.");
        return true;
      }
      on.setTool("move");
      return true;
    }
    case "place": {
      if (on.pending === null && on.chosen?.kind === "pick") {
        pickTo(on, on.chosen.id);
        return true;
      }
      if (on.pending === null) return false;
      if (on.pending.mark === "ruler") {
        const end = on.pending.at;
        on.ruler ??= { ends: [], to: null, texts: null };
        on.ruler.ends.push(end);
        if (on.ruler.ends.length === 1) {
          on.pending = { mark: "ruler", at: end };
          on.line.set(
            `The ruler's second end is at r = ${nm(end[0])}, z = ${nm(end[1])}. Arrows move it, Enter sets it.`,
          );
        } else {
          on.pending = null;
          measure(on);
        }
        on.drawMarks();
        return true;
      }
      const [r, z] = on.pending.at;
      on.placed = { mark: on.pending.mark, at: [r, z] };
      if (on.pending.mark === "probe") void on.write("probe", { r_nm: r, z_nm: z });
      else void on.write("cut", { axis: "r", at_nm: r });
      on.pending = null;
      on.drawMarks();
      return true;
    }
    case "leave": {
      if (on.pending === null && on.chosen === null) {
        // Escape takes a half-set ruler away, and with no mode pressed a set one.
        if (on.ruler !== null && (on.ruler.ends.length < 2 || on.tool === "select")) {
          on.ruler = null;
          on.rulerAsked += 1;
          on.line.set(hintOf(on.marks?.writes ?? {}));
          on.drawMarks();
          return true;
        }
        if (on.tool === "select") return false;
        on.setTool(on.tool);
        return true;
      }
      if (on.chosen?.kind === "vertex" && on.marks?.writes.choose) void on.write("choose", { index: null });
      if (on.pending?.mark === "ruler") on.ruler = null;
      on.pending = null;
      on.chosen = null;
      on.target = null;
      on.line.set(hintOf(on.marks?.writes ?? {}));
      on.drawMarks();
      return true;
    }
    case "choose": {
      const listed = choices(on);
      if (listed.length === 0) {
        on.line.set("This map has no marks to move.");
        return true;
      }
      on.pending = null;
      const now = listed.findIndex((each) => same(each, on.chosen));
      const next =
        now < 0 ? (action.step > 0 ? 0 : listed.length - 1) : (now + action.step + listed.length) % listed.length;
      on.chosen = listed[next];
      on.target = null;
      if (on.chosen.kind === "handle") bringIn(on, on.chosen.id);
      if (on.chosen.kind === "vertex" && on.marks?.writes.choose) void on.write("choose", { index: on.chosen.index });
      on.line.set(describe(on, on.chosen));
      on.drawMarks();
      return true;
    }
    case "extend": {
      if (!on.marks?.writes.select) return false;
      if (on.chosen?.kind !== "vertex") {
        on.line.set("No vertex is chosen. Press [ or ], or click a vertex, to choose one.");
        return true;
      }
      on.target = null;
      void on.write("select", { extend: action.step });
      return true;
    }
    case "insert": {
      if (on.chosen?.kind !== "vertex" || !on.marks?.writes.insert) return false;
      on.target = null;
      void on.write("insert", { edge: on.chosen.index });
      return true;
    }
    case "remove": {
      if (on.chosen?.kind !== "vertex" || !on.marks?.writes.remove) return false;
      on.target = null;
      // Where the marks have a tool that deletes, Delete removes every selected vertex, held with its reason.
      if (on.marks.tools?.some((each) => each.id === "delete") && on.marks.writes.tool) {
        pressTool(on, "delete");
        return true;
      }
      void on.write("remove", { index: on.chosen.index });
      return true;
    }
  }
}
