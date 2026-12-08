// The molecule: the vendored Mol* draws the scene's MolViewSpec document (D8). Mol* is loaded by
// one script element at the first mount and the viewer is built once per view; each file the document
// names is read from the address the scene gives and handed to Mol* as a blob. Arrows turn the molecule
// 10°, Shift and the arrows pan, + and - zoom, 0 fits; the strip's buttons do the same.

import type { MoleculeScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { frame, readout, strip } from "../chrome";
import { Source } from "../source";
import { rules, script, sheet } from "./assets";

type Vec3 = [number, number, number];

interface CameraSnapshot {
  position: ArrayLike<number>;
  target: ArrayLike<number>;
  up: ArrayLike<number>;
  [key: string]: unknown;
}

interface Stream<T> {
  subscribe(listener: (value: T) => void): { unsubscribe(): void };
}

interface Canvas3D {
  camera: { getSnapshot(): CameraSnapshot; setState(snapshot: CameraSnapshot, durationMs?: number): void };
  didDraw: Stream<unknown>;
  setProps(props: Record<string, unknown>): void;
  requestDraw(force?: boolean): void;
  requestCameraReset(options?: { durationMs?: number }): void;
  handleResize(): void;
}

interface Viewer {
  plugin: {
    canvas3d?: Canvas3D;
    layout: { events: { updated: { next(): void } } };
    behaviors: { state: { isBusy: Stream<boolean> } };
  };
  loadMvsData(data: string, format: "mvsj", options?: Record<string, unknown>): Promise<void>;
  dispose(): void;
}

interface Molstar {
  Viewer: { create(element: HTMLElement, options: Record<string, unknown>): Promise<Viewer> };
}

/**
 * The viewer's panels and its viewport's buttons, all off: the view is the canvas alone, its tools the
 * strip's. Mol*'s buttons showed no focus and no pressed state, and its controls panel is Mol*'s whole
 * interface (WCAG 2.2 2.4.7, 4.1.2).
 */
const OPTIONS = {
  layoutIsExpanded: false,
  layoutShowControls: false,
  layoutShowRemoteState: false,
  layoutShowSequence: false,
  layoutShowLog: false,
  layoutShowLeftPanel: false,
  viewportShowExpand: false,
  viewportShowSelectionMode: false,
  viewportShowAnimation: false,
  viewportShowControls: false,
  viewportShowSettings: false,
  viewportShowScreenshotControls: false,
  viewportShowToggleFullscreen: false,
  viewportShowReset: false,
  viewportShowTrajectoryControls: false,
};

/** Software GL draws a cartoon slowly enough that the ambient occlusion, outline and shadow stay off. */
const OFF = { name: "off", params: {} };
const POSTPROCESSING = { postprocessing: { occlusion: OFF, outline: OFF, shadow: OFF } };

const TURN_RAD = (10 * Math.PI) / 180;
const PAN = 0.1;
const ZOOM = 0.8;
const MOVE_MS = 0;

/**
 * Mol* fills its element, which stands positioned and sized. A scene is one snapshot, so the control
 * that steps through snapshots has nothing to step; Mol*'s logo link takes a focus no ring shows. The
 * canvas covers the holder, so the holder's focus ring is drawn over it.
 */
const RULES = `
.np-views-molecule-holder, .np-views-molecule-viewer { position: absolute; inset: 0; }
.np-views-molecule-holder:focus { outline: none; }
.np-views-molecule-holder:focus-visible::after {
  content: ""; position: absolute; inset: 0; z-index: 10; pointer-events: none;
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-molecule-viewer .msp-viewport-controls,
.np-views-molecule-viewer .msp-state-snapshot-viewport-controls,
.np-views-molecule-viewer .msp-logo,
.np-views-molecule-viewer .msp-logo-link { display: none; }
`;

let canvasesSeen = 0;

const vec = (value: ArrayLike<number>): Vec3 => [value[0], value[1], value[2]];
const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: Vec3, b: Vec3): Vec3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const scale = (a: Vec3, s: number): Vec3 => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a: Vec3, b: Vec3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: Vec3, b: Vec3): Vec3 => [
  a[1] * b[2] - a[2] * b[1],
  a[2] * b[0] - a[0] * b[2],
  a[0] * b[1] - a[1] * b[0],
];
const unit = (a: Vec3): Vec3 => scale(a, 1 / (Math.hypot(...a) || 1));

/** `a` turned by `angle` about the unit axis `axis` (Rodrigues). */
function turned(a: Vec3, axis: Vec3, angle: number): Vec3 {
  const cos = Math.cos(angle);
  const sin = Math.sin(angle);
  return add(add(scale(a, cos), scale(cross(axis, a), sin)), scale(axis, dot(axis, a) * (1 - cos)));
}

/** The document with each string the scene's `files` names swapped for its blob's address. */
function swapped(document: unknown, addresses: Map<string, string>): unknown {
  if (typeof document === "string") return addresses.get(document) ?? document;
  if (Array.isArray(document)) return document.map((each) => swapped(each, addresses));
  if (document && typeof document === "object") {
    return Object.fromEntries(Object.entries(document).map(([key, value]) => [key, swapped(value, addresses)]));
  }
  return document;
}

const once = <T>(stream: Stream<T>, test: (value: T) => boolean): Promise<void> =>
  new Promise((done) => {
    let fired = false;
    const subscription = stream.subscribe((value) => {
      if (fired || !test(value)) return;
      fired = true;
      done();
      setTimeout(() => subscription.unsubscribe(), 0);
    });
  });

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, top, bottom } = frame(element, "molecule");
  const line = readout();
  bottom.append(line.element);
  const holder = document.createElement("div");
  holder.className = "np-views-molecule-holder";
  holder.tabIndex = 0;
  holder.setAttribute("role", "application");
  holder.setAttribute("aria-roledescription", "molecule");
  holder.title = "Arrows turn the molecule 10°, Shift and the arrows pan it, + and - zoom, 0 fits";
  const host = document.createElement("div");
  host.className = "np-views-molecule-viewer";
  holder.append(host);
  body.append(holder);

  rules("molecule", RULES);
  sheet(workbench.plugin.asset("molstar/molstar.css"));
  await script(workbench.plugin.asset("molstar/molstar.js"));
  const molstar = (window as unknown as { molstar?: Molstar }).molstar;
  if (!molstar) throw new Error("Mol* loaded but did not start: the view cannot draw the molecule.");

  let builds = 0;
  let draws = 0;
  let contextLost = 0;
  let canvas: HTMLCanvasElement | null = null;
  let canvasCreated = 0;
  let viewer: Viewer | null = null;
  let shownKey: string | null = null;
  let blobs: string[] = [];
  let loading: Promise<void> = Promise.resolve();
  let disposed = false;

  const build = async (): Promise<Viewer> => {
    if (viewer) return viewer;
    builds += 1;
    const made = await molstar.Viewer.create(host, OPTIONS);
    if (disposed) {
      made.dispose();
      throw new Error("The molecule's view was closed while its viewer was built.");
    }
    viewer = made;
    made.plugin.canvas3d?.didDraw.subscribe(() => {
      draws += 1;
    });
    canvas = host.querySelector("canvas");
    if (canvas) {
      canvasesSeen += 1;
      canvasCreated = canvasesSeen;
      canvas.addEventListener("webglcontextlost", () => {
        contextLost += 1;
      });
    }
    return made;
  };

  const show = async (scene: MoleculeScene): Promise<void> => {
    if (disposed) return;
    const made = await build();
    const addresses = new Map<string, string>();
    try {
      // Every read settles before a failure is thrown, so each address made is revoked below.
      const read = await Promise.allSettled(
        Object.entries(scene.files).map(async ([name, address]) => {
          const answer = await fetch(address, { credentials: "same-origin" });
          if (!answer.ok) throw new Error(`The molecule's file ${address} was refused: ${answer.status}.`);
          addresses.set(name, URL.createObjectURL(await answer.blob()));
        }),
      );
      const failed = read.find((each): each is PromiseRejectedResult => each.status === "rejected");
      if (failed) throw failed.reason;
      if (disposed) throw new Error("The molecule's view was closed while its files were read.");
      const key = JSON.stringify([scene.document, Object.keys(scene.files).sort()]);
      await made.loadMvsData(JSON.stringify(swapped(scene.document, addresses)), "mvsj", {
        replaceExisting: true,
        keepCamera: key === shownKey,
      });
      await once(made.plugin.behaviors.state.isBusy, (busy) => !busy);
      shownKey = key;
    } catch (error) {
      for (const address of addresses.values()) URL.revokeObjectURL(address);
      throw error;
    }
    const canvas3d = made.plugin.canvas3d;
    for (const old of blobs) URL.revokeObjectURL(old);
    blobs = [...addresses.values()];
    if (canvas3d) {
      canvas3d.setProps(POSTPROCESSING);
      const colour = /^#([0-9a-f]{6})$/i.exec(scene.background);
      if (colour) canvas3d.setProps({ renderer: { backgroundColor: Number.parseInt(colour[1], 16) } });
      made.plugin.layout.events.updated.next();
      canvas3d.handleResize();
      const drawn = once(canvas3d.didDraw, () => true);
      canvas3d.requestDraw(true);
      await drawn;
    }
    holder.setAttribute("aria-label", "Molecule");
    workbench.drawn(context.id);
  };

  const source = new Source<"read", MoleculeScene>(workbench, context, "read", (scene) => {
    loading = loading
      .then(() => show(scene))
      .catch((error: unknown) => {
        if (!disposed) workbench.views.refused(context.id, error instanceof Error ? error.message : String(error));
      });
  });

  // Turn, pan and zoom the camera about its target by the keys.
  const move = (key: string, shift: boolean): boolean => {
    const camera = viewer?.plugin.canvas3d?.camera;
    if (!camera) return false;
    const snapshot = camera.getSnapshot();
    const target = vec(snapshot.target);
    const away = sub(vec(snapshot.position), target);
    const up = unit(vec(snapshot.up));
    const right = unit(cross(away, up));
    let position = away;
    let newTarget = target;
    let newUp = up;
    const arrow = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[key];
    if (arrow && shift) {
      const step = Math.hypot(...away) * PAN;
      const shiftBy = add(scale(right, -arrow[0] * step), scale(up, -arrow[1] * step));
      newTarget = add(target, shiftBy);
    } else if (arrow && arrow[0] !== 0) {
      position = turned(away, up, -arrow[0] * TURN_RAD);
    } else if (arrow) {
      position = turned(away, right, arrow[1] * TURN_RAD);
      newUp = unit(turned(up, right, arrow[1] * TURN_RAD));
    } else if (key === "+" || key === "=") {
      position = scale(away, ZOOM);
    } else if (key === "-" || key === "_") {
      position = scale(away, 1 / ZOOM);
    } else if (key === "0") {
      viewer?.plugin.canvas3d?.requestCameraReset({ durationMs: MOVE_MS });
      viewer?.plugin.canvas3d?.requestDraw(true);
      return true;
    } else {
      return false;
    }
    camera.setState({ ...snapshot, position: add(newTarget, position), target: newTarget, up: newUp }, MOVE_MS);
    viewer?.plugin.canvas3d?.requestDraw(true);
    return true;
  };

  // The keys' moves by single presses, for a pointer that cannot drag (WCAG 2.2 2.5.7).
  const tools = strip("Molecule tools", [
    { id: "turn-left", icon: "turn-left", label: "Turn left", keys: "←", run: () => move("ArrowLeft", false) },
    { id: "turn-right", icon: "turn-right", label: "Turn right", keys: "→", run: () => move("ArrowRight", false) },
    { id: "turn-up", icon: "turn-up", label: "Turn up", keys: "↑", run: () => move("ArrowUp", false) },
    { id: "turn-down", icon: "turn-down", label: "Turn down", keys: "↓", run: () => move("ArrowDown", false) },
    { id: "zoom-in", icon: "zoom-in", label: "Zoom in", keys: "+", run: () => move("+", false) },
    { id: "zoom-out", icon: "zoom-out", label: "Zoom out", keys: "−", run: () => move("-", false) },
    { id: "fit", icon: "fit", label: "Fit", keys: "0", run: () => move("0", false) },
  ]);
  top.append(tools.element);

  holder.addEventListener("keydown", (event) => {
    if (move(event.key, event.shiftKey)) event.preventDefault();
  });

  await source.read();
  await loading;

  return {
    resize() {
      if (!viewer) return;
      viewer.plugin.layout.events.updated.next();
      viewer.plugin.canvas3d?.handleResize();
      viewer.plugin.canvas3d?.requestDraw(true);
    },
    probe() {
      return {
        builds,
        canvases: host.querySelectorAll("canvas").length,
        canvasCreated,
        contextLost,
        draws,
      };
    },
    dispose() {
      disposed = true;
      source.dispose();
      viewer?.dispose();
      viewer = null;
      for (const old of blobs) URL.revokeObjectURL(old);
      blobs = [];
    },
  };
}
