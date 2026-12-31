// What one map holds while it is open: its elements, its scene, its camera and its marks, which every part of the view
// takes. The marks are the opener's: a light read lists them, a named write moves one, and the view draws what it
// reads back.

import type { Marks, MarkTool, MarkWrites, Place } from "../../../src/scenes";
import type { Parameters, ViewContext, WorkbenchApi } from "../../../src/workbench-api";
import { isPinned, moved } from "../cameras";
import { choosers, commandTools, readout, type strip } from "../chrome";
import { sourceOf } from "../source";
import { reasonOf } from "../words";
import { type Camera, Drawing, type Look } from "./draw";
import { Furniture } from "./furniture";
import { type Chosen, type Layout, layout, type MarksDrawn, toPlane, UNMEASURED } from "./layout";
import type { MapScene } from "./scene";
import {
  type Kept,
  keysOf,
  lookOf,
  type Measured,
  MOST_REFITS,
  PAN_SHARE,
  REST_MS,
  SAID,
  SCALE_LIMITS,
  type Tool,
} from "./words";

/**
 * One map as it stands: its elements, its camera, its marks and what the keys and the pointer are doing with them, and
 * the functions that move the camera, draw a frame and write a mark. Its functions are fields, so that one handed on
 * keeps its `this`.
 */
export class MapState {
  readonly line = readout();
  readonly chooser: ReturnType<typeof choosers>;
  readonly root: HTMLDivElement;
  readonly plot: HTMLDivElement;
  readonly drawing: Drawing;
  readonly furniture: Furniture;

  // A scene with no layer says why where the drawing would stand, and its tools are disabled.
  readonly empty: HTMLDivElement;
  readonly emptySaid: HTMLParagraphElement;
  blank = false;

  readonly keptKey: string;
  readonly kept: Kept;
  readonly own: Parameters;

  scene: MapScene | null = null;
  look: Look;
  camera: Camera | null = null;
  // Whether the camera is still the window's fit, which a resize fits again.
  fitted = true;
  // The window of the place *Zoom to* chose, while the camera is still its fit: a resize, as the readout's line
  // saying it, fits it again.
  zoomed: [number, number, number, number] | null = null;
  at: Layout;
  frameAsked = 0;
  disposed = false;

  // The marks: the server's, and what the keys and the pointer are doing with them.
  marks: Marks | null = null;
  marksAsked = 0;
  marksListening: { key: string; stop: (() => void)[] };
  tool: Tool = "select";
  pending: MarksDrawn["pending"] = null;
  chosen: Chosen | null = null;
  dragged: MarksDrawn["dragged"] = null;
  // A mark held under the pointer: each pixel keeps its point through a resize till the release, so that the
  // readout growing as the press chooses the mark neither fits the map again nor moves the mark from under it.
  holding = false;
  // The pointer is over the plot: the readout below it changes height as it reads out, and the map must
  // not move under the pointer for that.
  hovering = false;
  // While a vertex is dragged, and until the scene is read again after its write, the marks draw the
  // outline's edges and the scene's layer that draws it is hidden.
  reshaping: { layer: string | null; settling: boolean } | null = null;
  // How many scenes the map has drawn: a scene drawn after a corner's write began holds the corner.
  sceneDraws = 0;
  // Where the arrows have moved the chosen mark to: each step is written from here.
  target: { chosen: Chosen; at: [number, number] } | null = null;
  // A probe or a cut just written, said in the readout once the marks read back hold it.
  placed: { mark: "probe" | "cut"; at: [number, number] } | null = null;
  // The box a Shift and a drag is drawing, its first corner and the pointer in pixels of the plot.
  box: [number, number, number, number] | null = null;
  // A pick just written, said in the readout once the scene read back draws it (WCAG 2.2 4.1.3).
  pickSaid = false;
  writing: Promise<unknown>;
  // The ruler: its ends, the point its second end follows while it is set, and the server's texts once it has
  // measured them. The page's alone: nothing is written.
  ruler: { ends: [number, number][]; to: [number, number] | null; texts: Measured | null } | null = null;
  rulerAsked = 0;
  // The value under the pointer, as the scene's `values` read last answered it: one read in flight, the newest point
  // waiting.
  hovered: { r_nm: number; z_nm: number; value: number | null; text: string } | null = null;
  hoverInFlight = false;
  hoverWaiting: [number, number] | null = null;
  // What stands beside the plot, as last measured, and how often in a row it was measured anew: a title that wraps in
  // one layout alone would lay the map out for ever.
  content = UNMEASURED;
  refits = 0;

  // While a pointer pans or zooms a map whose drawing is slow, each frame moves the last drawing and
  // the furniture follows; the map is drawn again once the gesture rests.
  gesturing = false;
  resting = 0;

  // The strip: the probe's and the cut's tools where the marks take them, and the fit.
  stripKey = "";
  tools: ReturnType<typeof strip> | null = null;
  // The commands the scene gives, as a plot group's Python, drawn after the tools as icons alone (WB-122).
  commanded = "";

  // *Zoom to*: the scene's places, each fitting the camera to its window; nothing is written.
  readonly places: { element: HTMLElement; draw(given: Place[] | undefined): void };

  // Whether a picture of the map is being drawn.
  saving = false;

  constructor(
    readonly context: ViewContext,
    readonly workbench: WorkbenchApi,
    readonly top: HTMLElement,
    body: HTMLElement,
    bottom: HTMLElement,
  ) {
    bottom.append(this.line.element);
    this.chooser = choosers((name, values) => this.workbench.server.write(name, values), this.line.set, reasonOf);
    this.root = document.createElement("div");
    this.root.className = "np-map";
    this.root.tabIndex = 0;
    this.root.setAttribute("role", "application");
    this.root.setAttribute("aria-roledescription", "map");
    this.root.setAttribute("aria-label", "Map of the (r, z) plane");
    this.root.setAttribute("aria-keyshortcuts", keysOf({}));
    this.plot = document.createElement("div");
    this.plot.className = "np-map-plot";
    this.root.append(this.plot);
    body.append(this.root);
    this.drawing = new Drawing(this.plot, {
      redraw: () => this.schedule(),
      failed: (error) => this.workbench.views.refused(this.context.id, error === null ? null : reasonOf(error)),
    });
    this.furniture = new Furniture(this.root);
    this.empty = document.createElement("div");
    this.empty.className = "np-map-empty";
    this.empty.hidden = true;
    this.emptySaid = document.createElement("p");
    this.empty.append(this.emptySaid);
    this.root.append(this.empty);

    this.keptKey = `map:${this.context.id}`;
    this.kept = structuredClone((this.workbench.state.get(this.keptKey) as Kept | undefined) ?? {});
    this.own = sourceOf(this.context.subject).parameters;
    this.look = lookOf(this.root, this.workbench.state.theme());
    this.at = layout(0, 0, null, [1, 1]);
    this.marksListening = { key: "", stop: [] };
    this.writing = Promise.resolve();

    this.places = ((): { element: HTMLElement; draw(given: Place[] | undefined): void } => {
      const element = document.createElement("div");
      element.className = "np-views-choosers";
      const chooser = document.createElement("label");
      chooser.className = "np-views-chooser";
      const words = document.createElement("span");
      words.textContent = "Zoom to";
      const select = document.createElement("select");
      select.dataset.places = "";
      chooser.append(words, select);
      element.append(chooser);
      element.hidden = true;
      let drawn = "";
      let listed: Place[] = [];
      select.addEventListener("change", () => {
        const place = listed.find((each) => each.id === select.value);
        // The list shows its prompt again, so that the same place can be chosen once more.
        select.value = "";
        const framed = place === undefined ? null : this.framing(place.window_nm);
        if (place === undefined || framed === null) return;
        this.camera = framed;
        this.fitted = false;
        this.zoomed = place.window_nm;
        this.cameraMoved();
        this.schedule();
        this.line.set(`Zoomed to ${place.label}.`);
      });
      return {
        element,
        draw(given) {
          const key = JSON.stringify(given ?? []);
          if (key === drawn) return;
          drawn = key;
          listed = given ?? [];
          const prompt = document.createElement("option");
          prompt.value = "";
          prompt.textContent = "Choose a place";
          prompt.disabled = true;
          select.replaceChildren(
            prompt,
            ...listed.map((place) => {
              const option = document.createElement("option");
              option.value = place.id;
              option.textContent = place.label;
              return option;
            }),
          );
          select.value = "";
          element.hidden = listed.length === 0;
        },
      };
    })();
  }

  readonly keep = (): void => this.workbench.state.set(this.keptKey, this.kept);

  // A scene, a layer or a theme may bring other content: it is measured anew, from the first guess where nothing stood
  // beside the plot, for which no room is kept to measure it in.
  readonly remeasure = (): void => {
    this.refits = 0;
    if (this.content.bars <= 0 && this.content.key <= 0) this.content = UNMEASURED;
  };

  readonly shown = (id: string): boolean =>
    this.kept.layers?.[id] ?? this.scene?.head.layers.find((each) => each.id === id)?.shown ?? true;

  readonly hasColumn = (found: MapScene): boolean =>
    found.head.layers.some(
      (layer) =>
        ((layer.kind === "surface" || layer.kind === "grid") && Boolean(layer.bar)) ||
        (layer.kind === "cells" && (Boolean(layer.bar) || Boolean(layer.legend?.length))) ||
        (layer.kind === "lines" && Boolean(layer.keyed)) ||
        (layer.kind === "regions" && Boolean(layer.fill)),
    ) || found.head.notes.length > (found.head.layers.length === 0 ? 1 : 0);

  // The camera that fits a window, `[r_low, r_high, z_low, z_high]` in nm, to the plot; null before it is laid out.
  readonly framing = ([r0, r1, z0, z1]: [number, number, number, number]): Camera | null => {
    if (this.at.plot.width <= 0 || this.at.plot.height <= 0) return null;
    const scale = Math.min(this.at.plot.width / Math.max(r1 - r0, 1e-9), this.at.plot.height / Math.max(z1 - z0, 1e-9));
    // A window on one side of the axis starts at its left edge, the plot's spare width to its right: the space at
    // r < 0 holds nothing.
    const r = r0 >= 0 ? r0 + this.at.plot.width / (2 * scale) : (r0 + r1) / 2;
    return { centre: [r, (z0 + z1) / 2], scale };
  };

  readonly fit = (): void => {
    const framed = this.scene === null ? null : this.framing(this.scene.head.window_nm);
    if (framed === null) return;
    this.camera = framed;
    this.fitted = true;
    this.zoomed = null;
  };

  readonly place = (): void => {
    const { width, height } = this.root.getBoundingClientRect();
    const before = this.at.plot;
    const [r0, r1, z0, z1] = this.scene?.head.window_nm ?? [0, 1, 0, 1];
    this.at = layout(width, height, this.scene !== null && this.hasColumn(this.scene) ? this.content : null, [
      r1 - r0,
      z1 - z0,
    ]);
    Furniture.place(this.plot, this.at.plot);
    // The note of a scene with no layer stands in the plot's frame, clear of the axes and the column.
    Furniture.place(this.empty, this.at.plot);
    this.drawing.resize(this.at.plot.width, this.at.plot.height);
    if ((this.holding || this.hovering) && this.camera !== null) {
      // The plot keeps its top left corner as it resizes: each pixel keeps its point, so the held mark stays
      // under the pointer rather than moving by half the readout's new line.
      const { centre, scale } = this.camera;
      this.camera = {
        centre: [
          centre[0] + (this.at.plot.width - before.width) / (2 * scale),
          centre[1] + (before.height - this.at.plot.height) / (2 * scale),
        ],
        scale,
      };
    } else if (this.fitted || this.camera === null) this.fit();
    else if (this.zoomed !== null) this.camera = this.framing(this.zoomed) ?? this.camera;
  };

  readonly drawMarks = (): void => {
    // *Move* takes a chosen mark: with none, it is disabled and its mode left.
    const movable = this.chosen !== null && this.chosen.kind !== "pick";
    this.tools?.able("move", movable);
    if (!movable && this.tool === "move") {
      this.tool = "select";
      this.tools?.set("move", false);
    }
    if (this.camera === null) return;
    const outline = this.reshaping !== null && (this.reshaping.layer === null || this.shown(this.reshaping.layer));
    const drawnRuler =
      this.ruler === null
        ? null
        : {
            ends: this.ruler.ends,
            to: this.pending?.mark === "ruler" ? this.pending.at : this.ruler.to,
            text: this.ruler.texts?.distance ?? null,
          };
    this.furniture.drawMarks(
      {
        marks: this.marks,
        pending: this.pending,
        chosen: this.chosen,
        dragged: this.dragged,
        outline,
        ruler: drawnRuler,
        box: this.box,
      },
      this.camera,
      this.at.plot,
    );
  };

  // The column and the key fit their content: once drawn, a content of another size lays the map out again.
  readonly fitColumn = (): void => {
    const { width, height } = this.root.getBoundingClientRect();
    const found = this.furniture.measure(width, height);
    if (found === null) return;
    const moved = (["bars", "key", "foot"] as const).some((part) => !(Math.abs(found[part] - this.content[part]) < 1));
    this.refits = moved ? this.refits + 1 : 0;
    if (!moved || this.refits > MOST_REFITS) return;
    this.content = found;
    this.place();
    this.schedule();
  };

  readonly render = (): void => {
    this.frameAsked = 0;
    if (this.scene === null || this.camera === null) return;
    if (this.gesturing && this.drawing.slow() && this.drawing.shift(this.camera)) {
      this.furniture.draw(this.scene, this.look, this.at, this.camera, this.shown);
      this.drawMarks();
      return;
    }
    this.drawing.look(this.camera);
    if (!this.drawing.render()) return;
    this.furniture.draw(this.scene, this.look, this.at, this.camera, this.shown);
    this.drawMarks();
    // A pan or a zoom changes neither the bars' texts nor the key: they are measured once it rests.
    if (!this.gesturing) this.fitColumn();
    this.workbench.drawn(this.context.id);
  };

  readonly schedule = (): void => {
    if (this.frameAsked === 0) this.frameAsked = requestAnimationFrame(this.render);
  };

  readonly gestured = (): void => {
    this.gesturing = true;
    window.clearTimeout(this.resting);
    this.resting = window.setTimeout(() => {
      this.gesturing = false;
      this.schedule();
    }, REST_MS);
  };

  readonly command = (): void => {
    const given = this.scene?.head.commands ?? [];
    this.tools?.tail(
      commandTools((id, args) => this.workbench.commands.execute(id, args), this.line.set, reasonOf, given),
    );
    this.commanded = JSON.stringify(given);
  };

  readonly setTool = (next: Tool): void => {
    this.tool = this.tool === next ? "select" : next;
    for (const each of ["pan", "probe", "cut", "ruler", "move"] as const) this.tools?.set(each, this.tool === each);
    // A ruler left half set is dropped with its mode.
    if (this.tool !== "ruler" && this.ruler !== null && this.ruler.ends.length < 2 && this.pending?.mark !== "ruler")
      this.ruler = null;
    this.line.set(SAID[this.tool]);
    this.drawMarks();
  };

  readonly movesMarks = (writes: Marks["writes"]): boolean => Boolean(writes.cut || writes.vertex || writes.handle);

  readonly selectedCount = (): number => this.marks?.vertices?.selected?.length ?? 0;

  // The marks' tools, each on the strip by the id `marks:<id>`, held with its reason in place as the marks change.
  readonly markTools = (): MarkTool[] =>
    this.marks?.writes.tool || this.marks?.writes.paste ? (this.marks.tools ?? []) : [];

  // Each write carries the marks' context, such as the project and the model the map shows.
  readonly write = <K extends keyof MarkWrites>(kind: K, values: MarkWrites[K]): Promise<unknown> => {
    const name = this.marks?.writes[kind];
    if (!name) {
      this.line.set("This map does not support this action.");
      return Promise.resolve(null);
    }
    const sent = { ...(this.marks?.context ?? {}), ...(values as Record<string, unknown>) };
    this.writing = this.writing
      .then(() => this.workbench.server.write(name, sent))
      .catch((error: unknown) => {
        this.line.set(`Refused: ${reasonOf(error)}`);
        return null;
      });
    return this.writing;
  };

  // A camera the user moved is passed to the maps linked with this one.
  readonly cameraMoved = (): void => {
    if (this.camera !== null && isPinned(this.context.id)) moved("map", this.context.id, structuredClone(this.camera));
  };

  readonly panBy = (dr: number, dz: number): void => {
    if (this.camera === null) return;
    this.camera = { centre: [this.camera.centre[0] + dr, this.camera.centre[1] + dz], scale: this.camera.scale };
    this.fitted = false;
    this.zoomed = null;
    this.cameraMoved();
    this.schedule();
  };

  readonly panShare = (dr: number, dz: number): void => {
    if (this.camera === null) return;
    this.panBy(
      (dr * PAN_SHARE * this.at.plot.width) / this.camera.scale,
      (dz * PAN_SHARE * this.at.plot.height) / this.camera.scale,
    );
  };

  readonly zoomAbout = (factor: number, x: number, y: number): void => {
    if (this.camera === null) return;
    const [r, z] = toPlane(this.camera, this.at.plot, x, y);
    const scale = Math.min(SCALE_LIMITS[1], Math.max(SCALE_LIMITS[0], this.camera.scale * factor));
    const applied = scale / this.camera.scale;
    this.camera = {
      centre: [r - (r - this.camera.centre[0]) / applied, z - (z - this.camera.centre[1]) / applied],
      scale,
    };
    this.fitted = false;
    this.zoomed = null;
    this.cameraMoved();
    this.schedule();
  };
}
