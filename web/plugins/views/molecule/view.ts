// The molecule: the vendored Mol* draws the scene's MolViewSpec document (D8). Mol* is loaded by
// one script element at the first mount and the viewer is built once per view; each file the document
// names is read from the address the scene gives and handed to Mol* as a blob, only where the document
// or its files' names changed. Arrows turn the molecule 10°, Shift and the arrows pan, + and - zoom, 0
// fits; the strip's buttons do the same. The scene's residues `picked` are drawn selected, a residue
// clicked is written with its key, the scene's bar and its key stand under the canvas, and its switches
// are toggle buttons of a second strip, each press written and drawn as the scene read back says.

import type { MoleculeScene } from "../../../src/scenes";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { frame, readout, strip } from "../chrome";
import { sentence } from "../sentence";
import { Source } from "../source";
import { reasonOf } from "../words";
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
  identify(target: [number, number]): { id: unknown } | undefined;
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
        click: Stream<{ current: { loci: unknown } }>;
        hover: Stream<{ current: { loci: unknown } }>;
      };
    };
    managers: {
      structure: {
        selection: { fromLoci(mode: "set", loci: unknown): void; clear(): void };
        hierarchy: { current: { structures: { cell: { obj?: { data: unknown } } }[] } };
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
`;

/** The side of a plane an atom must stand on, beyond this, to count as in front of the cut, in Å. */
const FRONT_A = 1.0;
/** The grid of the canvas's points `front` picks at, a side: fine enough to find a cut molecule's sparse atoms. */
const FRONT_GRID = 17;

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
  body.append(holder);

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
  let contextLost = 0;
  let canvas: HTMLCanvasElement | null = null;
  let canvasCreated = 0;
  let viewer: Viewer | null = null;
  let shownKey: string | null = null;
  let blobs: string[] = [];
  let loading: Promise<void> = Promise.resolve();
  // The scenes read and not yet shown: the probe's `busy` while a file is read, parsed and drawn.
  let pending = 0;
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
    // The residue under the pointer is named in the readout, which says the picked residues again once it
    // leaves the molecule.
    made.plugin.behaviors.interaction.hover.subscribe(({ current }) => {
      const { loci } = current;
      if (!lib.StructureElement.Loci.is(loci) || lib.StructureElement.Loci.isEmpty(loci)) {
        line.set(picked.length > 0 ? saidPicked(picked) : "");
        return;
      }
      const location = lib.StructureElement.Loci.getFirstLocation(loci);
      const name = nameOf(location);
      names.set(keyOf(location), name);
      line.set(scene?.writes?.pick ? `${name}: a click picks it.` : name);
    });
    // A residue clicked is written with the scene's context and its key; the server's scene then picks it.
    made.plugin.behaviors.interaction.click.subscribe(({ current }) => {
      const pick = scene?.writes?.pick;
      const { loci } = current;
      if (!pick || !lib.StructureElement.Loci.is(loci) || lib.StructureElement.Loci.isEmpty(loci)) return;
      const location = lib.StructureElement.Loci.getFirstLocation(loci);
      const key = keyOf(location);
      names.set(key, nameOf(location));
      void workbench.server
        .write(pick, { ...(scene?.context ?? {}), key })
        .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`));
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
    const selection = made.plugin.managers.structure.selection;
    const structure = made.plugin.managers.structure.hierarchy.current.structures[0]?.cell.obj?.data;
    if (keys.length === 0 || !structure) {
      selection.clear();
      return;
    }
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
    selection.fromLoci("set", lib.StructureSelection.toLociWithSourceUnits(query(new lib.QueryContext(structure))));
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

  // The scene's switches: a strip of toggle buttons, built again where their ids or labels change.
  let switchStrip: ReturnType<typeof strip> | null = null;
  let switchesKey = "";
  const showSwitches = (given: MoleculeScene["switches"]): void => {
    const listed = given ?? [];
    const key = JSON.stringify(listed.map((each) => [each.id, each.label]));
    if (key !== switchesKey) {
      switchesKey = key;
      switchStrip?.element.remove();
      switchStrip = null;
      if (listed.length > 0) {
        switchStrip = strip(
          "Molecule switches",
          listed.map((each) => ({
            id: each.id,
            label: each.label,
            pressed: each.on,
            run: () => {
              const write = scene?.writes?.switch;
              const now = scene?.switches?.find((found) => found.id === each.id)?.on ?? false;
              if (!write) return;
              void workbench.server
                .write(write, { ...(scene?.context ?? {}), id: each.id, on: !now })
                .catch((error: unknown) => line.set(`Refused: ${reasonOf(error)}`));
            },
          })),
        );
        switchStrip.element.dataset.switches = "";
        top.append(switchStrip.element);
      }
    }
    for (const each of listed) switchStrip?.set(each.id, each.on);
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
  // atoms stand over 1 Å on the camera's side of the document's cut.
  const front = (): { picks: number; ahead: number; cut: boolean } => {
    const canvas3d = viewer?.plugin.canvas3d;
    const cut = cutOf(scene?.document ?? null);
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
        if (!lib.StructureElement.Loci.is(loci) || lib.StructureElement.Loci.isEmpty(loci)) continue;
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

  // The measures poll the probe: the grid is picked again only once the canvas has drawn since.
  let frontKept: { draws: number; found: ReturnType<typeof front> } | null = null;
  const frontNow = (): ReturnType<typeof front> => {
    if (frontKept === null || frontKept.draws !== draws) frontKept = { draws, found: front() };
    return frontKept.found;
  };

  const show = async (next: MoleculeScene): Promise<void> => {
    if (disposed) return;
    const made = await build();
    scene = next;
    await showBar(next.bar);
    showKeys(next.keys);
    showSwitches(next.switches);
    const key = JSON.stringify([next.document, Object.keys(next.files).sort()]);
    // The same document over the same files is drawn again with no file read.
    const first = shownKey === null;
    if (key !== shownKey) await load(made, next, key);
    const canvas3d = made.plugin.canvas3d;
    const before = picked;
    select(made, next.picked ?? []);
    // A pick, by a click, a typed residue or a row of the groups' table, is said once the scene draws it.
    if (!first && JSON.stringify(before) !== JSON.stringify(picked)) line.set(saidPicked(picked));
    if (canvas3d) {
      background(made, next.background);
      const drawn = once(canvas3d.didDraw, () => true);
      canvas3d.requestDraw(true);
      await drawn;
    }
    holder.setAttribute("aria-label", "Molecule");
    workbench.drawn(context.id);
  };

  const load = async (made: Viewer, scene: MoleculeScene, key: string): Promise<void> => {
    loads += 1;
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
      made.plugin.layout.events.updated.next();
      canvas3d.handleResize();
    }
  };

  const source = new Source<"read", MoleculeScene>(workbench, context, "read", (scene) => {
    pending += 1;
    loading = loading
      .then(() => show(scene))
      .catch((error: unknown) => {
        if (!disposed) workbench.views.refused(context.id, reasonOf(error));
      })
      .finally(() => {
        pending -= 1;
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

  const stopTheme = workbench.state.on("theme", () => {
    if (!viewer || scene?.background !== "theme") return;
    background(viewer, "theme");
    viewer.plugin.canvas3d?.requestDraw(true);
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
        busy: pending > 0,
        canvases: host.querySelectorAll("canvas").length,
        canvasCreated,
        contextLost,
        draws,
        loads,
        picked: [...picked],
        background: shownBackground,
        switches: (scene?.switches ?? []).map((each) => ({ id: each.id, on: each.on })),
        keys: (scene?.keys ?? []).map((each) => each.text),
        front: frontNow(),
      };
    },
    dispose() {
      disposed = true;
      stopTheme();
      source.dispose();
      viewer?.dispose();
      viewer = null;
      for (const old of blobs) URL.revokeObjectURL(old);
      blobs = [];
    },
  };
}
