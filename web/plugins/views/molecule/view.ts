// The molecule: the vendored Mol* draws the scene's MolViewSpec document (D8). Mol* is loaded by
// one script element at the first mount and the viewer is built once per view, and anew only where the browser
// does not give its context back; each file the document names is read from the address the scene gives and
// handed to Mol* as a blob, only where the document or its files' names changed; a blob is kept by its address
// while a scene names it, so a document drawn anew over the same files, as a layer changed, reads none of them
// again. Arrows turn the molecule 10°, Shift and the arrows pan, + and - zoom, 0
// fits; the strip's buttons do the same. The scene's residues `picked` are drawn selected, a residue
// clicked is written with its key, the scene's bar and its key stand under the canvas, and its switches
// are toggle buttons at the end of the strip, each press written and drawn as the scene read back says.
// The camera stays where it is while the scene's `framing`, and the camera its document places, do not change,
// and stands where the document says once either does.
// *Front*, *Top (cis)* and *Bottom (trans)* look along the scene's `axis`; *Link* pins the view, and
// pinned molecules share the camera moved in any (WB-06); *Save PNG* saves the canvas as shown (WB-112).
// A scene with no structure says its `empty` sentence in place of the canvas; where the scene names a `drop`, that
// place is a dashed zone, and a file dropped on it is sent to the drop's write with the share sent said in the
// readout, and a refusal said there too.

import type { MoleculeScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { isPinned, moved, pin, unpin } from "../cameras";
import { fileName, frame, nextButton, nextHeld, readout, rules, type StripTool, saveFile, strip } from "../chrome";
import { isIcon } from "../icons";
import { sentence } from "../sentence";
import { Source } from "../source";
import { reasonOf } from "../words";
import { script, sheet } from "./assets";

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

/** A point of the canvas, in px from its top left corner. */
type Point = [number, number];

interface Canvas3D {
  /**
   * Commit the scene's changes, at once where `isSynchronous`. Mol* fits a camera reset asked for only here, so a
   * reset asked for stands until the next commit.
   */
  commit(isSynchronous?: boolean): void;
  camera: { getSnapshot(): CameraSnapshot; setState(snapshot: Partial<CameraSnapshot>, durationMs?: number): void };
  props: { camera: { mode: "perspective" | "orthographic"; manualReset?: boolean }; sceneRadiusFactor?: number };
  boundingSphere: { radius: number };
  /** What stands at a point of the canvas, in px: nothing while a read that `asyncIdentify` began is under way. */
  identify(target: Point): { id: unknown } | undefined;
  asyncIdentify(target: Point): { tryGet(): { id: unknown } | "pending" | undefined } | undefined;
  getLoci(id: unknown): { loci: unknown };
  didDraw: Stream<unknown>;
  setProps(props: Record<string, unknown>): void;
  requestDraw(force?: boolean): void;
  requestCameraReset(options?: { durationMs?: number }): void;
  handleResize(): void;
}

/** A place in a structure, which Mol*'s properties read. */
type Location = unknown;

interface Structures {
  StructureProperties: {
    atom: {
      auth_comp_id(location: Location): string;
      x(location: Location): number;
      y(location: Location): number;
      z(location: Location): number;
    };
    chain: { auth_asym_id(location: Location): string };
    residue: { auth_seq_id(location: Location): number; pdbx_PDB_ins_code(location: Location): string };
  };
  Queries: {
    generators: {
      atoms(test: { residueTest: (context: { element: Location }) => boolean }): (query: unknown) => unknown;
    };
  };
  QueryContext: new (structure: unknown) => unknown;
  StructureSelection: { toLociWithSourceUnits(selection: unknown): unknown };
  StructureElement: {
    Loci: { is(loci: unknown): boolean; isEmpty(loci: unknown): boolean; getFirstLocation(loci: unknown): Location };
  };
}

interface Viewer {
  plugin: {
    canvas3d?: Canvas3D;
    layout: { events: { updated: { next(): void } } };
    behaviors: {
      state: { isBusy: Stream<boolean> };
      interaction: {
        click: Stream<{ current: { loci: unknown }; page?: Point }>;
        hover: Stream<{ current: { loci: unknown } }>;
      };
    };
    helpers: { viewportScreenshot?: { getImageDataUri(): Promise<string> } };
    managers: {
      camera: { focusLoci(loci: unknown, options?: { durationMs?: number }): void };
      structure: {
        selection: { fromLoci(mode: "set", loci: unknown): void; clear(): void };
        hierarchy: {
          current: {
            structures: {
              cell: { obj?: { data: unknown } };
              components: { cell: { obj?: { data: unknown } }; representations: unknown[] }[];
            }[];
          };
        };
      };
    };
  };
  loadMvsData(data: string, format: "mvsj", options?: Record<string, unknown>): Promise<void>;
  dispose(): void;
}

interface Molstar {
  Viewer: { create(element: HTMLElement, options: Record<string, unknown>): Promise<Viewer> };
  lib: { structure: Structures };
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
 * that steps through snapshots has nothing to step; Mol*'s logo link takes a focus no ring shows. Mol*'s
 * label of the residue under the pointer stood over the canvas at 1.6:1, named the file by its blob's
 * address and went only as the pointer moved: the readout names that residue instead (WCAG 2.2 1.4.3,
 * 1.4.13). The canvas covers the holder, so the holder's focus ring is drawn over it.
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
.np-views-molecule-viewer .msp-logo-link,
.np-views-molecule-viewer .msp-highlight-toast-wrapper { display: none; }
.np-views-molecule-bar { display: flex; align-items: center; gap: var(--gap); padding: 2px var(--pad); }
.np-views-molecule-bar-title { font-weight: 600; }
.np-views-molecule-bar-ramp {
  flex: 0 1 12em; min-width: 4em; height: 10px; border: 1px solid var(--canvas-plot-ink); border-radius: 2px;
}
.np-views-molecule-keys { display: flex; flex-wrap: wrap; align-items: center; gap: var(--gap); padding: 2px var(--pad); }
.np-views-molecule-key { display: inline-flex; align-items: center; gap: 4px; }
.np-views-molecule-swatch {
  width: 10px; height: 10px; border: 1px solid var(--canvas-plot-ink); border-radius: 2px;
}
/* A scene with no structure says so in place of the canvas. */
.np-views-molecule-empty {
  position: absolute; inset: 0; display: grid; place-content: center; place-items: center; padding: var(--pad);
  color: var(--muted); text-align: center; background: var(--panel);
}
.np-views-molecule-empty p { margin: 0; }
.np-views-molecule-empty[hidden] { display: none; }
.np-views-molecule-empty[data-drop] {
  inset: var(--pad); border: 2px dashed var(--line); border-radius: 4px;
}
.np-views-molecule-empty[data-over] {
  border-color: var(--accent); background: color-mix(in srgb, var(--accent) 10%, var(--panel));
}
`;

/** The side of a plane an atom must stand on, beyond this, to count as in front of the cut, in Å. */
const FRONT_A = 1.0;
/** The grid of the canvas's points `front` picks at, a side: fine enough to find a cut molecule's sparse atoms. */
const FRONT_GRID = 17;

let canvasesSeen = 0;

/** A camera in figures to a millionth of an ångström: two views whose cameras say the same stand alike. */
const cameraKey = (camera: CameraSnapshot): string =>
  [...Array.from(camera.position), ...Array.from(camera.target), ...Array.from(camera.up)]
    .map((value) => value.toFixed(6))
    .join(",");

/** A data address's bytes as a blob, decoded from base64. */
function blobOf(address: string): Blob {
  const comma = address.indexOf(",");
  const type = address.slice("data:".length, comma).split(";")[0] || "image/png";
  const text = atob(address.slice(comma + 1));
  const bytes = new Uint8Array(text.length);
  for (let k = 0; k < text.length; k += 1) bytes[k] = text.charCodeAt(k);
  return new Blob([bytes], { type });
}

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

/** The document's own camera, its first `camera` node's parameters, or null where it names none. */
function cameraOf(document: unknown): unknown {
  if (Array.isArray(document)) {
    for (const each of document) {
      const found = cameraOf(each);
      if (found !== null) return found;
    }
    return null;
  }
  if (!document || typeof document !== "object") return null;
  const node = document as { kind?: unknown; params?: unknown; children?: unknown; root?: unknown };
  if (node.kind === "camera") return node.params ?? null;
  return cameraOf(node.children ?? node.root ?? null);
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

const contextOf = (canvas: HTMLCanvasElement): WebGLRenderingContext | WebGL2RenderingContext | null =>
  canvas.getContext("webgl2") ?? canvas.getContext("webgl");

const NO_MEMORY = "The browser gave this view no graphics memory. Close another view, then show this one again.";

/** Whether the browser gives a canvas a context now, asked with one that is given back at once. */
const givesContext = (): boolean => {
  const given = contextOf(document.createElement("canvas"));
  given?.getExtension("WEBGL_lose_context")?.loseContext();
  return given !== null;
};

/** How long a canvas may take to lose its context or to get it back, in ms. */
const CONTEXT_MS = 2000;

/** Wait for an event of a canvas, for `CONTEXT_MS` at most. */
const heard = (canvas: HTMLCanvasElement, event: string): Promise<void> =>
  new Promise((done) => {
    const over = (): void => {
      clearTimeout(timer);
      canvas.removeEventListener(event, over);
      done();
    };
    const timer = setTimeout(over, CONTEXT_MS);
    canvas.addEventListener(event, over);
  });

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, top, bottom } = frame(element, "molecule");
  const line = readout();
  // The bar stands above the readout, under the canvas; hidden while the scene names none.
  const bar = document.createElement("div");
  bar.className = "np-views-molecule-bar";
  bar.dataset.bar = "";
  bar.hidden = true;
  // The key stands under the bar: each text in its colour.
  const keys = document.createElement("div");
  keys.className = "np-views-molecule-keys";
  keys.dataset.keys = "";
  keys.hidden = true;
  bottom.append(bar, keys, line.element);
  const holder = document.createElement("div");
  holder.className = "np-views-molecule-holder";
  holder.tabIndex = 0;
  holder.setAttribute("role", "application");
  holder.setAttribute("aria-roledescription", "molecule");
  holder.title = "Arrows turn the molecule 10°, Shift and the arrows pan it, + and - zoom, 0 fits";
  const host = document.createElement("div");
  host.className = "np-views-molecule-viewer";
  holder.append(host);
  // What the view says in place of the canvas where the scene has no structure.
  const empty = document.createElement("div");
  empty.className = "np-views-molecule-empty";
  empty.dataset.empty = "";
  empty.hidden = true;
  body.append(holder, empty);

  rules("molecule", RULES);
  sheet(workbench.plugin.asset("molstar/molstar.css"));
  await script(workbench.plugin.asset("molstar/molstar.js"));
  const molstar = (window as unknown as { molstar?: Molstar }).molstar;
  if (!molstar) throw new Error("Mol* loaded but did not start: the view cannot draw the molecule.");

  const lib = molstar.lib.structure;
  let builds = 0;
  let loads = 0;
  let draws = 0;
  let picked: string[] = [];
  const names = new Map<string, string>();
  let shownBackground = "";
  let scene: MoleculeScene | null = null;
  // The scene the canvas draws: `scene` is set as a scene starts to show, and its files may still be loading.
  let drawnScene: MoleculeScene | null = null;
  // How often the browser took the context: a view that rests gives its own.
  let contextLost = 0;
  let canvas: HTMLCanvasElement | null = null;
  let canvasCreated = 0;
  let viewer: Viewer | null = null;
  let shownKey: string | null = null;
  // The camera is kept while this is unchanged: the scene's framing, else its files' names, and the
  // document's own camera.
  let shownFraming: string | null = null;
  // The camera last seen drawn, which a linked view passes on once it changes.
  let cameraSeen = "";
  // Each file read, its blob's address by the address it was read from, kept while the scene drawn names it.
  let files = new Map<string, string>();
  let loading: Promise<void> = Promise.resolve();
  // The scenes read and not yet shown: the probe's `busy` while a file is read, parsed and drawn.
  let pending = 0;
  // The clicks on the molecule handled, and the residue the last of them picked as the server answered, if any.
  let clicks = 0;
  let clicked: string | null = null;
  const handled = (answer: string | null): void => {
    clicked = answer;
    clicks += 1;
  };
  // The files dropped on the empty molecule, each counted once its write is answered or refused.
  let drops = 0;
  let disposed = false;
  // Whether the view has given up its graphics memory, the newest scene read meanwhile, and what takes the context.
  let resting = false;
  let held: MoleculeScene | null = null;
  // Whether the last viewer could not be built, and the camera of the one that it was to replace.
  let unbuilt = false;
  let stood: { camera: CameraSnapshot; mode: Canvas3D["props"]["camera"]["mode"] } | null = null;
  let lender: WEBGL_lose_context | null = null;
  // Whether the loss heard next is the view's own, and a promise the loss of the present context keeps.
  let giving = false;
  let gone: Promise<void> = Promise.resolve();
  const watch = (on: HTMLCanvasElement): void => {
    gone = new Promise((done) => on.addEventListener("webglcontextlost", () => done(), { once: true }));
  };

  const build = async (): Promise<Viewer> => {
    if (viewer) return viewer;
    const again = unbuilt;
    // Each scene read asks again, and a viewer built only to be refused its context holds the page meanwhile.
    if (again && !givesContext()) throw new Error(NO_MEMORY);
    builds += 1;
    unbuilt = true;
    if (again) host.replaceChildren();
    const made = await molstar.Viewer.create(host, OPTIONS);
    if (disposed) {
      made.dispose();
      throw new Error("The molecule's view was closed while its viewer was built.");
    }
    // Where the browser gives Mol* no context, its viewer stands without a canvas and says so to no caller.
    if (!made.plugin.canvas3d) {
      made.dispose();
      throw new Error(NO_MEMORY);
    }
    unbuilt = false;
    if (again) workbench.views.refused(context.id, null);
    viewer = made;
    made.plugin.canvas3d?.didDraw.subscribe(() => {
      draws += 1;
      // A pinned view passes its camera on to the other pinned molecules once it has moved.
      const canvas3d = made.plugin.canvas3d;
      if (!canvas3d || !isPinned(context.id)) return;
      const camera = canvas3d.camera.getSnapshot();
      const key = cameraKey(camera);
      if (key === cameraSeen) return;
      cameraSeen = key;
      moved("molecule", context.id, camera);
    });
    // The residue under the pointer is named in the readout, which says the picked residues again once it
    // leaves the molecule.
    made.plugin.behaviors.interaction.hover.subscribe(({ current }) => {
      const { loci } = current;
      if (isNothing(loci)) {
        line.set(picked.length > 0 ? saidPicked(picked) : "");
        return;
      }
      const location = lib.StructureElement.Loci.getFirstLocation(loci);
      const name = nameOf(location);
      names.set(keyOf(location), name);
      line.set(scene?.writes?.pick ? `${name}: a click picks it.` : name);
    });
    // A residue clicked is written with the scene's context and its key; the server's scene then picks it.
    // Each click is counted once handled: at once where it picks nothing, else once the server has answered. Mol*'s
    // click is a behaviour subject, which hands a new listener its empty first value: that is no click. A click that
    // found nothing is looked up again, since Mol*'s finds nothing while it still reads what it drew. Each click is
    // written in its turn, as a later one may be found first, and with the context of the scene clicked.
    let replayed = false;
    let turn: Promise<void> = Promise.resolve();
    made.plugin.behaviors.interaction.click.subscribe(({ current, page }) => {
      if (!replayed) {
        replayed = true;
        return;
      }
      const { canvas3d } = made.plugin;
      const again = isNothing(current.loci) && canvas3d && page;
      const found = again ? lociAt(canvas3d, [page[0], page[1]]).catch(() => null) : current.loci;
      const from = scene;
      turn = turn.then(async () => take(await found, from)).catch(() => handled(null));
    });
    const take = (loci: unknown, from: MoleculeScene | null): void => {
      if (disposed) return;
      const pick = from?.writes?.pick;
      if (!pick || isNothing(loci)) {
        handled(null);
        return;
      }
      const location = lib.StructureElement.Loci.getFirstLocation(loci);
      const key = keyOf(location);
      names.set(key, nameOf(location));
      void workbench.server
        .write(pick, { ...(from?.context ?? {}), key })
        .then((answer) => handled(typeof answer === "string" ? answer : null))
        .catch((error: unknown) => {
          line.set(`Refused: ${reasonOf(error)}`);
          handled(null);
        });
    };
    canvas = host.querySelector("canvas");
    if (canvas) {
      canvasesSeen += 1;
      canvasCreated = canvasesSeen;
      // Asked for now: a context that is lost gives no extension.
      lender = contextOf(canvas)?.getExtension("WEBGL_lose_context") ?? null;
      canvas.addEventListener("webglcontextlost", taken);
      watch(canvas);
    }
    if (stood !== null) {
      made.plugin.canvas3d.setProps({ camera: { mode: stood.mode } });
      made.plugin.canvas3d.camera.setState({ ...stood.camera }, 0);
      stood = null;
    }
    return made;
  };

  // Whether `loci` holds no atom of a structure.
  const isNothing = (loci: unknown): boolean =>
    !lib.StructureElement.Loci.is(loci) || lib.StructureElement.Loci.isEmpty(loci);

  // What stands at a point of the canvas. After a redraw the pointer's first move has Mol* read its picture of what can
  // be picked in the background, for some frames and longer on a busy computer, and `identify` finds nothing until that
  // read is answered. Where the read is given up, `identify` makes one of its own. Nothing where the camera moved or
  // another document was loaded meanwhile: another residue may stand there now than the one clicked.
  const lociAt = async (canvas3d: Canvas3D, at: Point): Promise<unknown> => {
    const camera = cameraKey(canvas3d.camera.getSnapshot());
    const load = loads;
    const gone = (): boolean => disposed || loads !== load || cameraKey(canvas3d.camera.getSnapshot()) !== camera;
    const asked = canvas3d.asyncIdentify(at);
    let answer = asked?.tryGet();
    while (answer === "pending") {
      await new Promise(requestAnimationFrame);
      if (gone()) return null;
      answer = asked?.tryGet();
    }
    const found = answer ?? canvas3d.identify(at);
    return found ? canvas3d.getLoci(found.id).loci : null;
  };

  const keyOf = (location: Location): string => {
    const code = (lib.StructureProperties.residue.pdbx_PDB_ins_code(location) || "").trim();
    return `${lib.StructureProperties.chain.auth_asym_id(location)}:${lib.StructureProperties.residue.auth_seq_id(location)}${code}`;
  };

  // A residue in words: its name, its number and its chain.
  const nameOf = (location: Location): string => {
    const [chain, number] = keyOf(location).split(":");
    return `${lib.StructureProperties.atom.auth_comp_id(location)} ${number}, chain ${chain}`;
  };

  // What is picked, in words: a residue by its name, else by its key.
  const saidPicked = (keys: string[]): string => {
    if (keys.length === 0) return "Nothing picked.";
    const [first] = keys;
    if (keys.length === 1) return `${names.get(first) ?? `Residue ${first}`} picked.`;
    const residue = first.split(":")[1];
    if (keys.every((key) => key.split(":")[1] === residue)) {
      const name = names.get(first)?.split(",")[0] ?? `Residue ${residue}`;
      return `${name} picked in ${keys.length} chains.`;
    }
    return `${keys.length} residues picked.`;
  };

  // Select the residues of `keys`, each `<chain>:<number><insertion code>`; none clears the selection.
  const select = (made: Viewer, keys: string[]): void => {
    picked = [...keys];
    tools.able("focus", picked.length > 0);
    const selection = made.plugin.managers.structure.selection;
    const loci = lociOf(made, keys);
    if (loci === null) selection.clear();
    else selection.fromLoci("set", loci);
  };

  // The residues of `keys` as Mol*'s loci, or null where there are none or no structure.
  const lociOf = (made: Viewer, keys: string[]): unknown => {
    const structure = made.plugin.managers.structure.hierarchy.current.structures[0]?.cell.obj?.data;
    if (keys.length === 0 || !structure) return null;
    const wanted = new Set(keys);
    // A residue picked by a form is named from the structure, as a hover or a click names it.
    const query = lib.Queries.generators.atoms({
      residueTest: (at) => {
        const key = keyOf(at.element);
        if (!wanted.has(key)) return false;
        if (!names.has(key)) names.set(key, nameOf(at.element));
        return true;
      },
    });
    return lib.StructureSelection.toLociWithSourceUnits(query(new lib.QueryContext(structure)));
  };

  // `theme` is the page's plot canvas, read again as the theme changes.
  const background = (made: Viewer, given: string): void => {
    const colour =
      given === "theme" ? getComputedStyle(document.documentElement).getPropertyValue("--canvas-plot").trim() : given;
    const found = /^#([0-9a-f]{6})$/i.exec(colour);
    if (!found) return;
    made.plugin.canvas3d?.setProps({ renderer: { backgroundColor: Number.parseInt(found[1], 16) } });
    shownBackground = colour.toLowerCase();
  };

  const showBar = async (given: MoleculeScene["bar"]): Promise<void> => {
    if (!given) {
      bar.hidden = true;
      bar.replaceChildren();
      return;
    }
    const title = await sentence(workbench, document.createElement("span"), given.title);
    title.classList.add("np-views-molecule-bar-title");
    const low = document.createElement("span");
    low.dataset.end = "low";
    low.textContent = given.low;
    const ramp = document.createElement("span");
    ramp.className = "np-views-molecule-bar-ramp";
    ramp.setAttribute("aria-hidden", "true");
    ramp.style.background = `linear-gradient(to right, ${given.stops.join(", ")})`;
    const high = document.createElement("span");
    high.dataset.end = "high";
    high.textContent = given.high;
    bar.replaceChildren(title, low, ramp, high);
    bar.hidden = false;
  };

  const showKeys = (given: MoleculeScene["keys"]): void => {
    if (!given || given.length === 0) {
      keys.hidden = true;
      keys.replaceChildren();
      return;
    }
    keys.replaceChildren(
      ...given.map((each) => {
        const entry = document.createElement("span");
        entry.className = "np-views-molecule-key";
        const swatch = document.createElement("span");
        swatch.className = "np-views-molecule-swatch";
        swatch.setAttribute("aria-hidden", "true");
        swatch.style.background = each.colour;
        const text = document.createElement("span");
        text.textContent = each.text;
        entry.append(swatch, text);
        return entry;
      }),
    );
    keys.hidden = false;
  };

  // The scene's switches: toggle buttons at the strip's end, the strip built again where their ids, labels or icons change.
  let switchesKey = "";
  const showSwitches = (given: MoleculeScene["switches"]): void => {
    const listed = given ?? [];
    const key = JSON.stringify(listed.map((each) => [each.id, each.label, each.icon]));
    if (key !== switchesKey) {
      switchesKey = key;
      switchTools = listed.map(
        (each, index): StripTool => ({
          id: each.id,
          label: each.label,
          ...(isIcon(each.icon) ? { icon: each.icon } : {}),
          pressed: each.on,
          separator: index === 0,
          run: () => {
            const write = scene?.writes?.switch;
            const now = scene?.switches?.find((found) => found.id === each.id)?.on ?? false;
            if (!write) return;
            void workbench.server
              .write(write, { ...(scene?.context ?? {}), id: each.id, on: !now })
              .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`));
          },
        }),
      );
      rebuild();
    }
    for (const each of listed) tools.set(each.id, each.on);
  };

  // The document's first cut, a plane: its point and its normal, in Å.
  const cutOf = (document: unknown): { point: Vec3; normal: Vec3 } | null => {
    if (Array.isArray(document)) {
      for (const each of document) {
        const found = cutOf(each);
        if (found) return found;
      }
      return null;
    }
    if (!document || typeof document !== "object") return null;
    const node = document as { kind?: unknown; params?: { point?: number[]; normal?: number[] }; children?: unknown };
    if (node.kind === "clip" && node.params?.point && node.params.normal) {
      return { point: vec(node.params.point), normal: unit(vec(node.params.normal)) };
    }
    return cutOf(node.children ?? (node as { root?: unknown }).root ?? null);
  };

  // What a 17 by 17 grid over the canvas picks: how many points pick an atom, and how many of those
  // atoms stand over 1 Å on the camera's side of the drawn document's cut.
  const front = (): { picks: number; ahead: number; cut: boolean } => {
    const canvas3d = viewer?.plugin.canvas3d;
    const cut = cutOf(drawnScene?.document ?? null);
    const box = holder.getBoundingClientRect();
    let picks = 0;
    let ahead = 0;
    if (!canvas3d) return { picks, ahead, cut: cut !== null };
    const eye = vec(canvas3d.camera.getSnapshot().position);
    const side = cut === null ? 0 : Math.sign(dot(sub(eye, cut.point), cut.normal));
    for (let i = 0; i < FRONT_GRID; i += 1) {
      for (let j = 0; j < FRONT_GRID; j += 1) {
        const x = ((i + 0.5) / FRONT_GRID) * box.width;
        const y = ((j + 0.5) / FRONT_GRID) * box.height;
        const found = canvas3d.identify([x, y]);
        if (!found) continue;
        const { loci } = canvas3d.getLoci(found.id);
        if (isNothing(loci)) continue;
        picks += 1;
        if (cut === null) continue;
        const location = lib.StructureElement.Loci.getFirstLocation(loci);
        const atom: Vec3 = [
          lib.StructureProperties.atom.x(location),
          lib.StructureProperties.atom.y(location),
          lib.StructureProperties.atom.z(location),
        ];
        if (side * dot(sub(atom, cut.point), cut.normal) > FRONT_A) ahead += 1;
      }
    }
    return { picks, ahead, cut: cut !== null };
  };

  // The mean place of the first layer's residues, each by its first atom, in Å, as a transform moved them: a
  // layer is drawn from the structure as the transform leaves it. Null for none.
  const centroid = (): Vec3 | null => {
    const first = viewer?.plugin.managers.structure.hierarchy.current.structures[0]?.components[0];
    const structure = first?.cell.obj?.data;
    if (!structure) return null;
    const sum: Vec3 = [0, 0, 0];
    let count = 0;
    const query = lib.Queries.generators.atoms({
      residueTest: (at) => {
        const { atom } = lib.StructureProperties;
        sum[0] += atom.x(at.element);
        sum[1] += atom.y(at.element);
        sum[2] += atom.z(at.element);
        count += 1;
        return false;
      },
    });
    query(new lib.QueryContext(structure));
    return count === 0 ? null : scale(sum, 1 / count);
  };

  const show = async (next: MoleculeScene): Promise<void> => {
    if (disposed) return;
    // Held until there is a viewer to show it: one that cannot be built is built as the view is next shown.
    held = next;
    const made = await build();
    if (held === next) held = null;
    scene = next;
    await showBar(next.bar);
    showKeys(next.keys);
    showSwitches(next.switches);
    const key = JSON.stringify([next.document, Object.keys(next.files).sort()]);
    // A document that places the camera itself, as a side view onto a cut, is framed anew where that changes.
    const framing = JSON.stringify([next.framing ?? Object.keys(next.files).sort(), cameraOf(next.document)]);
    // The same document over the same files and framing is drawn again with no file read; a document drawn again
    // over the same framing keeps the camera where it is. A new framing is loaded afresh, its camera the scene's,
    // as Mol*'s own fit keeps the camera's direction.
    const first = shownKey === null;
    if (key !== shownKey || framing !== shownFraming) await load(made, next, key, framing === shownFraming);
    shownFraming = framing;
    showEmpty(next.empty ?? null);
    for (const id of ["front", "top", "bottom"]) tools.able(id, Boolean(next.axis) && !next.empty);
    const canvas3d = made.plugin.canvas3d;
    const before = picked;
    select(made, next.picked ?? []);
    // A pick, by a click, a typed residue or a row of the groups' table, is said once the scene draws it.
    if (!first && JSON.stringify(before) !== JSON.stringify(picked)) line.set(saidPicked(picked));
    if (canvas3d) {
      background(made, next.background);
      const drawn = once(canvas3d.didDraw, () => true);
      canvas3d.requestDraw(true);
      // A canvas whose context is taken draws nothing: the scene is shown again once it has one.
      await Promise.race([drawn, gone]);
      if (isLost()) return;
    }
    drawnScene = next;
    holder.setAttribute("aria-label", "Molecule");
    workbench.drawn(context.id);
  };

  const load = async (made: Viewer, scene: MoleculeScene, key: string, keep: boolean): Promise<void> => {
    loads += 1;
    const kept = keep ? made.plugin.canvas3d?.camera.getSnapshot() : undefined;
    // Mol* fits its camera to a scene drawn anew once its old drawing is gone, after the document has placed it:
    // the camera stands where the document puts it, or where it was while it is kept.
    const manual = made.plugin.canvas3d?.props.camera.manualReset ?? false;
    made.plugin.canvas3d?.setProps({ camera: { manualReset: true } });
    const addresses = new Map<string, string>();
    // The blobs this load made, by the address each was read from: a file kept is not read again.
    const fresh = new Map<string, string>();
    try {
      // Every read settles before a failure is thrown, so each address made is revoked below.
      const read = await Promise.allSettled(
        Object.entries(scene.files).map(async ([name, address]) => {
          const held = files.get(address);
          if (held !== undefined) {
            addresses.set(name, held);
            return;
          }
          const answer = await fetch(address, { credentials: "same-origin" });
          if (!answer.ok) throw new Error(`The molecule's file ${address} was refused: ${answer.status}.`);
          const blob = URL.createObjectURL(await answer.blob());
          fresh.set(address, blob);
          addresses.set(name, blob);
        }),
      );
      const failed = read.find((each): each is PromiseRejectedResult => each.status === "rejected");
      if (failed) throw failed.reason;
      if (disposed) throw new Error("The molecule's view was closed while its files were read.");
      await made.loadMvsData(JSON.stringify(swapped(scene.document, addresses)), "mvsj", {
        replaceExisting: true,
        keepCamera: keep,
      });
      await once(made.plugin.behaviors.state.isBusy, (busy) => !busy);
      shownKey = key;
      const canvas3d = made.plugin.canvas3d;
      if (canvas3d) {
        // Every change is committed now, with no fit; the camera's reach is the scene's, as Mol* sets it.
        canvas3d.commit(true);
        if (kept !== undefined) canvas3d.camera.setState({ ...kept }, MOVE_MS);
        const radius = canvas3d.boundingSphere.radius;
        if (radius > 0) canvas3d.camera.setState({ radiusMax: radius * (canvas3d.props.sceneRadiusFactor ?? 1) }, 0);
      }
    } catch (error) {
      for (const address of fresh.values()) URL.revokeObjectURL(address);
      throw error;
    } finally {
      made.plugin.canvas3d?.setProps({ camera: { manualReset: manual } });
    }
    const canvas3d = made.plugin.canvas3d;
    const named = new Map<string, string>();
    for (const address of Object.values(scene.files)) {
      const blob = files.get(address) ?? fresh.get(address);
      if (blob !== undefined) named.set(address, blob);
    }
    const using = new Set(named.values());
    for (const old of [...files.values(), ...fresh.values()]) if (!using.has(old)) URL.revokeObjectURL(old);
    files = named;
    if (canvas3d) {
      canvas3d.setProps(POSTPROCESSING);
      made.plugin.layout.events.updated.next();
      canvas3d.handleResize();
    }
  };

  // Take a step once those before it are done. One that fails as the context is taken is no refusal: the scene is shown
  // again once there is one.
  function queue(step: () => Promise<void>): void {
    pending += 1;
    loading = loading
      .then(step)
      .catch((error: unknown) => {
        if (!disposed && !isLost()) workbench.views.refused(context.id, reasonOf(error));
      })
      .finally(() => {
        pending -= 1;
      });
  }

  const source = new Source<"read", MoleculeScene>(workbench, context, "read", (next) => {
    if (resting) held = next;
    else queue(() => show(next));
  });

  // The graphics memory given up while the view is hidden and others need it (WB-146), and taken back as it is shown.
  // Mol* keeps the scene and the camera beside its context, and draws them again once that is restored.
  function isLost(): boolean {
    return canvas !== null && contextOf(canvas)?.isContextLost() === true;
  }

  function rest(): void {
    if (resting || disposed) return;
    resting = true;
    queue(async () => {
      if (!resting || canvas === null || lender === null || isLost()) return;
      const given = heard(canvas, "webglcontextlost");
      giving = true;
      lender.loseContext();
      await given;
      giving = false;
    });
  }

  function wake(): void {
    if (disposed || (!resting && (viewer !== null || pending > 0))) return;
    resting = false;
    queue(async () => {
      if (resting) return;
      if (isLost()) await takeBack();
      const next = held ?? scene;
      held = null;
      if (next !== null) await show(next);
      viewer?.plugin.layout.events.updated.next();
      viewer?.plugin.canvas3d?.handleResize();
      viewer?.plugin.canvas3d?.requestDraw(true);
    });
  }

  // The browser took the context, or gave it up as the view rests: a view that is shown takes it back at once, and a
  // hidden one as it is shown.
  function taken(): void {
    if (giving || resting || disposed) return;
    contextLost += 1;
    resting = true;
    if (holder.clientWidth > 0 && holder.clientHeight > 0) wake();
  }

  // Ask for the context back; where the browser does not give it, let the viewer go, for the scene shown next to build
  // one anew with the camera as it stood.
  async function takeBack(): Promise<void> {
    if (canvas === null) return;
    // The browser gives a context back only once its loss has been heard by every listener.
    await new Promise((done) => setTimeout(done, 0));
    const back = heard(canvas, "webglcontextrestored");
    lender?.restoreContext();
    await back;
    if (disposed) return;
    if (!isLost()) {
      watch(canvas);
      return;
    }
    const canvas3d = viewer?.plugin.canvas3d;
    if (canvas3d) stood = { camera: canvas3d.camera.getSnapshot(), mode: canvas3d.props.camera.mode };
    viewer?.dispose();
    viewer = null;
    canvas = null;
    host.replaceChildren();
    // The scene's files are loaded again over the framing that stands, which keeps the camera.
    shownKey = null;
  }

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
      viewer?.plugin.canvas3d?.commit(true);
      viewer?.plugin.canvas3d?.requestDraw(true);
      return true;
    } else {
      return false;
    }
    camera.setState({ ...snapshot, position: add(newTarget, position), target: newTarget, up: newUp }, MOVE_MS);
    viewer?.plugin.canvas3d?.requestDraw(true);
    return true;
  };

  // Look along the scene's axis from the cis side, from the trans side, or across it, the axis upright: the
  // target the axis's middle, the camera's distance kept. Across, the camera looks from the side a cut opens.
  const look = (where: "front" | "top" | "bottom"): void => {
    const canvas3d = viewer?.plugin.canvas3d;
    const axis = scene?.axis;
    if (!canvas3d || !axis) return;
    const snapshot = canvas3d.camera.getSnapshot();
    const away = sub(vec(snapshot.position), vec(snapshot.target));
    const distance = Math.hypot(...away);
    const target: Vec3 = [0, 0, (axis[0] + axis[1]) / 2];
    let position: Vec3;
    let up: Vec3 = [0, 1, 0];
    if (where === "top") position = [0, 0, target[2] + distance];
    else if (where === "bottom") position = [0, 0, target[2] - distance];
    else {
      const cut = cutOf(scene?.document ?? null);
      const across = cut === null ? away : scale(cut.normal, -1);
      const flat: Vec3 = Math.hypot(across[0], across[1]) > 0 ? unit([across[0], across[1], 0]) : [0, -1, 0];
      position = add(target, scale(flat, distance));
      up = [0, 0, 1];
    }
    canvas3d.camera.setState({ ...snapshot, position, target, up }, MOVE_MS);
    canvas3d.requestDraw(true);
  };

  const toggleOrthographic = (): void => {
    const canvas3d = viewer?.plugin.canvas3d;
    if (!canvas3d) return;
    const mode = canvas3d.props.camera.mode === "orthographic" ? "perspective" : "orthographic";
    canvas3d.setProps({ camera: { mode } });
    canvas3d.requestDraw(true);
    tools.set("orthographic", mode === "orthographic");
  };

  const focusPicked = (): void => {
    if (!viewer) return;
    const loci = lociOf(viewer, picked);
    if (loci !== null) viewer.plugin.managers.camera.focusLoci(loci, { durationMs: MOVE_MS });
  };

  // Pin the view or unpin it: a pinned view takes the camera last moved in a pinned molecule.
  const toggleLink = (): void => {
    if (isPinned(context.id)) unpin(context.id);
    else {
      const now = viewer?.plugin.canvas3d?.camera.getSnapshot();
      cameraSeen = now === undefined ? "" : cameraKey(now);
      pin("molecule", context.id, (camera) => {
        const canvas3d = viewer?.plugin.canvas3d;
        if (!canvas3d) return;
        const taken = camera as CameraSnapshot;
        cameraSeen = cameraKey(taken);
        canvas3d.camera.setState({ ...taken }, MOVE_MS);
        canvas3d.requestDraw(true);
      });
    }
    tools.set("link", isPinned(context.id));
  };

  // The canvas as shown, on its own background.
  const savePicture = async (): Promise<void> => {
    const helper = viewer?.plugin.helpers.viewportScreenshot;
    if (!helper) return;
    try {
      saveFile(blobOf(await helper.getImageDataUri()), fileName(context.subject.title ?? "Molecule", "png"));
    } catch (error) {
      workbench.notify(`The molecule's picture was not saved: ${reasonOf(error)}`);
    }
  };

  // The keys' moves by single presses, for a pointer that cannot drag (WCAG 2.2 2.5.7), the views along the
  // axis, the camera's mode, the focus, the link and the picture, then the scene's switches.
  const ownTools = (): StripTool[] => [
    { id: "turn-left", icon: "turn-left", label: "Turn left", keys: "←", run: () => move("ArrowLeft", false) },
    { id: "turn-right", icon: "turn-right", label: "Turn right", keys: "→", run: () => move("ArrowRight", false) },
    { id: "turn-up", icon: "turn-up", label: "Turn up", keys: "↑", run: () => move("ArrowUp", false) },
    { id: "turn-down", icon: "turn-down", label: "Turn down", keys: "↓", run: () => move("ArrowDown", false) },
    { id: "zoom-in", icon: "zoom-in", label: "Zoom in", keys: "+", run: () => move("+", false) },
    { id: "zoom-out", icon: "zoom-out", label: "Zoom out", keys: "−", run: () => move("-", false) },
    { id: "fit", icon: "fit", label: "Fit", keys: "0", run: () => move("0", false) },
    {
      id: "front",
      icon: "front",
      label: "Front",
      hint: "across the axis, upright",
      separator: true,
      disabled: !scene?.axis,
      run: () => look("front"),
    },
    {
      id: "top",
      icon: "top",
      label: "Top (cis)",
      hint: "along the axis from the cis side",
      disabled: !scene?.axis,
      run: () => look("top"),
    },
    {
      id: "bottom",
      icon: "bottom",
      label: "Bottom (trans)",
      hint: "along the axis from the trans side",
      disabled: !scene?.axis,
      run: () => look("bottom"),
    },
    {
      id: "orthographic",
      icon: "orthographic",
      label: "Orthographic",
      hint: "parallel lines stay parallel",
      pressed: viewer?.plugin.canvas3d?.props.camera.mode === "orthographic",
      run: toggleOrthographic,
    },
    { id: "focus", icon: "focus", label: "Focus picked", disabled: picked.length === 0, run: focusPicked },
    {
      id: "link",
      icon: "link",
      label: "Link",
      hint: "pinned molecules share the camera moved in any",
      pressed: isPinned(context.id),
      run: toggleLink,
    },
    {
      id: "save-png",
      icon: "save-png",
      label: "Save PNG",
      hint: "the picture as shown",
      run: () => void savePicture(),
    },
  ];
  let switchTools: StripTool[] = [];
  let tools = strip("Molecule tools", ownTools());
  top.append(tools.element);
  // The strip again, with the scene's switches at its end.
  function rebuild(): void {
    const made = strip("Molecule tools", [...ownTools(), ...switchTools]);
    if (switchTools.length > 0) made.element.dataset.switches = "";
    made.enable(!scene?.empty);
    tools.element.replaceWith(made.element);
    tools = made;
  }

  const showEmpty = (said: string | null): void => {
    const words = document.createElement("p");
    words.textContent = said ?? "";
    const next =
      said === null ? null : nextButton((id, args) => workbench.commands.execute(id, args), line.set, scene?.next);
    const focus = nextHeld(empty);
    empty.replaceChildren(words, ...(next === null ? [] : [next]));
    empty.hidden = said === null;
    focus();
    if (said !== null && scene?.drop) empty.dataset.drop = "";
    else delete empty.dataset.drop;
    holder.style.visibility = said === null ? "" : "hidden";
    tools.enable(said === null);
  };

  // A file dragged over the empty molecule that takes one is shown welcome; one dropped is sent as the drop names.
  const dropOf = (event: DragEvent): MoleculeScene["drop"] =>
    empty.hidden || !event.dataTransfer?.types.includes("Files") ? null : (scene?.drop ?? null);
  empty.addEventListener("dragover", (event) => {
    if (!dropOf(event)) return;
    event.preventDefault();
    if (event.dataTransfer) event.dataTransfer.dropEffect = "copy";
    empty.dataset.over = "";
  });
  empty.addEventListener("dragleave", () => {
    delete empty.dataset.over;
  });
  empty.addEventListener("drop", (event) => {
    const drop = dropOf(event);
    delete empty.dataset.over;
    if (!drop) return;
    event.preventDefault();
    const file = event.dataTransfer?.files[0];
    if (!file) return;
    line.set(`Sending ${file.name}, 0 %`);
    const progress = (sent: number): void => line.set(`Sending ${file.name}, ${Math.round(100 * sent)} %`);
    void workbench.server
      .upload<{ select?: string; tool?: string } | true | null>(drop.write, { ...drop.context }, { file }, { progress })
      .then((shows) => {
        line.set(`${file.name} taken.`);
        // A file that starts the model at another tool, as a PQR file does, has the host show it.
        if (shows === true || !shows?.select || !shows.tool) return;
        return workbench.commands
          .execute("app:show-tool", { item: shows.select, tool: shows.tool })
          .catch(() => undefined);
      })
      .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`))
      .finally(() => {
        drops += 1;
      });
  });

  holder.addEventListener("keydown", (event) => {
    if (move(event.key, event.shiftKey)) event.preventDefault();
  });

  const stopTheme = workbench.state.on("theme", () => {
    // A view that rests takes the theme as it is shown.
    if (!viewer || resting || scene?.background !== "theme") return;
    background(viewer, "theme");
    viewer.plugin.canvas3d?.requestDraw(true);
  });

  await source.read();
  await loading;

  return {
    rest,
    wake,
    resize() {
      // A canvas with no context is sized once it has one.
      if (!viewer || isLost()) return;
      viewer.plugin.layout.events.updated.next();
      viewer.plugin.canvas3d?.handleResize();
      viewer.plugin.canvas3d?.requestDraw(true);
    },
    probe() {
      const camera = viewer?.plugin.canvas3d?.camera.getSnapshot();
      return {
        camera:
          camera === undefined
            ? null
            : { position: Array.from(camera.position), target: Array.from(camera.target), up: Array.from(camera.up) },
        mode: viewer?.plugin.canvas3d?.props.camera.mode ?? null,
        linked: isPinned(context.id),
        empty: empty.hidden ? null : (empty.querySelector("p")?.textContent ?? ""),
        drop: !empty.hidden && Boolean(scene?.drop),
        drops,
        builds,
        busy: pending > 0,
        canvases: host.querySelectorAll("canvas").length,
        canvasCreated,
        contextLost,
        draws,
        loads,
        // The representations Mol* draws, one a layer drawn for each frame.
        representations: (viewer?.plugin.managers.structure.hierarchy.current.structures ?? []).reduce(
          (sum, each) => sum + each.components.reduce((count, part) => count + part.representations.length, 0),
          0,
        ),
        picked: [...picked],
        background: shownBackground,
        switches: (scene?.switches ?? []).map((each) => ({ id: each.id, on: each.on })),
        keys: (scene?.keys ?? []).map((each) => each.text),
        cut: cutOf(drawnScene?.document ?? null) !== null,
        clicks,
        clicked,
      };
    },
    // A grid of picks, each reading the canvas's pixels back: found only when the measures ask for it.
    measures: { front, centroid },
    dispose() {
      disposed = true;
      unpin(context.id);
      stopTheme();
      source.dispose();
      viewer?.dispose();
      viewer = null;
      for (const old of files.values()) URL.revokeObjectURL(old);
      files = new Map();
    },
  };
}
