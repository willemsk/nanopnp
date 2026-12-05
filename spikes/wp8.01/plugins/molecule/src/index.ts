// The molecule plugin: Mol* 5.13.1, the files the workbench ships today, loaded once as a script beside
// this module and started as the charge screen's bridge starts it (assets/bridge.js:init). It shows the
// prepared structure the run read. Its view is built once: a move between groups, a split or a hidden tab
// keeps the viewer, its canvas and its WebGL context (P1). Its camera turns, pans and zooms by a drag, by
// the keys of the focused view, or by the commands the properties pane offers (WCAG 2.1.1, 2.5.7).

import type { Tree } from "./shared/api";
import type { Plugin, ViewContext, WorkbenchApi } from "./shared/workbench-api";

let wb: WorkbenchApi;
let tree: Tree | null = null;
// A variable, not `new URL(..., import.meta.url)`, which vite would take for an asset of the build.
const here = import.meta.url;

const STYLE = `
.mol-view { display: flex; flex-direction: column; height: 100%; min-height: 0; }
.mol-head { display: flex; align-items: center; gap: 10px; padding: 4px 8px; min-height: 34px; border-bottom: 1px solid var(--line); font-size: var(--text-sm); }
.mol-title { font-weight: 600; }
.mol-muted { color: var(--muted); }
.mol-target { position: relative; flex: 1; min-height: 0; }
.mol-error { color: var(--err); margin: 8px; }
.mol-help { margin: 0; padding: 2px 8px; font-size: var(--text-sm); color: var(--muted); border-bottom: 1px solid var(--line); }
.mol-target:focus-visible { outline: var(--focus-width) solid var(--focus); outline-offset: calc(-1 * var(--focus-width)); }
/* Mol* 5.13.1's two gaps, closed by this sheet, no file of Mol* changed (RUL-P8.2-9). Its empty
   viewport shows a link to molstar.org with no name (axe link-name), and Viewer.create has no option
   for it: the view shows no logo. Its task bar's cancel button is told apart by a fill 1.05:1 on the
   bar, Mol*'s own light skin whatever the theme: an edge 3.3:1 on that skin marks it. */
.mol-target .msp-logo { display: none; }
.mol-target .msp-background-tasks .msp-btn-icon { border: 1px solid #7c8290; }
/* Mol*'s third gap: its sheet sets outline: none on its buttons, so a focused one looks as it did
   (WCAG 2.4.7). This sheet draws a ring on each, inside the button, over Mol*'s fill. Mol*'s skin is
   light in either theme, so the ring is the light theme's --focus, 6.0:1 on Mol*'s #f3f2ee. */
.mol-target .msp-btn:focus-visible, .mol-target button:focus-visible {
  outline: var(--focus-width) solid #5b3fd6; outline-offset: calc(-1 * var(--focus-width)); box-shadow: none;
}
`;

const TURN = 10, ZOOM = 1.25, PAN = 0.05;
const KEYS = "Arrows turn the molecule, Shift with an arrow pans, plus and minus zoom; a drag turns it too.";

type Vec = [number, number, number];
const sub = (a: Vec, b: Vec): Vec => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: Vec, b: Vec): Vec => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const scale = (a: Vec, k: number): Vec => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a: Vec, b: Vec) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: Vec, b: Vec): Vec => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a: Vec): Vec => scale(a, 1 / (Math.hypot(...a) || 1));
/** Rodrigues' rotation of `v` about the unit axis `k` by `deg` degrees. */
function rotate(v: Vec, k: Vec, deg: number): Vec {
  const t = (deg * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t);
  return add(add(scale(v, c), scale(cross(k, v), s)), scale(k, dot(k, v) * (1 - c)));
}

let script: Promise<any> | null = null;

/** Mol*'s global, from molstar.js beside this module: one script element, however many views open. */
function molstar(): Promise<any> {
  return (script ??= new Promise((resolve, reject) => {
    const global = (window as any).molstar;
    if (global) return resolve(global);
    const element = Object.assign(document.createElement("script"), { src: new URL("molstar.js", here).href });
    element.dataset.plugin = "molecule";
    element.onload = () => ((window as any).molstar ? resolve((window as any).molstar) : reject(new Error("molstar.js defined no molstar")));
    element.onerror = () => reject(new Error("molstar.js did not load"));
    document.head.append(element);
  }));
}

function once<T>(stream: { subscribe(f: (v: T) => void): { unsubscribe(): void } }, test: (v: T) => boolean): Promise<void> {
  return new Promise((done) => {
    let fired = false;
    const sub = stream.subscribe((v) => {
      if (fired || !test(v)) return;
      fired = true;
      done();
      setTimeout(() => sub.unsubscribe(), 0);
    });
  });
}

const views = new Map<string, MoleculeView>();
const activeView = (): MoleculeView | undefined => views.get(wb.views.active()?.id ?? "");

const runOf = (id: string) => tree?.projects.flatMap((p) => p.runs).find((r) => r.id === id);

class MoleculeView {
  builds = 0;
  draws = 0;
  contextLost = false;
  canvasCreated = 0;
  viewer: any = null;
  private stops: (() => void)[] = [];

  constructor(readonly target: HTMLElement, readonly ctx: ViewContext) {}

  async build(): Promise<void> {
    const lib = await molstar();
    this.builds += 1;
    this.viewer = await lib.Viewer.create(this.target, {
      layoutIsExpanded: false, layoutShowControls: false, layoutShowRemoteState: false,
      layoutShowSequence: false, layoutShowLog: false, layoutShowLeftPanel: false,
      viewportShowExpand: false, viewportShowSelectionMode: false, viewportShowAnimation: false,
    });
    const plugin = this.viewer.plugin;
    const canvas = this.target.querySelector("canvas");
    if (canvas) {
      this.canvasCreated = Date.now();
      const lost = () => (this.contextLost = true), restored = () => (this.contextLost = false);
      canvas.addEventListener("webglcontextlost", lost);
      canvas.addEventListener("webglcontextrestored", restored);
    }
    const sub = plugin.canvas3d.didDraw.subscribe(() => (this.draws += 1));
    this.stops.push(() => sub.unsubscribe());
    await once(plugin.behaviors.state.isBusy, (busy: boolean) => !busy);
    const pdb = await wb.data.structure(this.ctx.run);
    await this.viewer.loadStructureFromData(pdb, "pdb", { dataLabel: `${runOf(this.ctx.run)?.label ?? this.ctx.run}, prepared` });
    await once(plugin.behaviors.state.isBusy, (busy: boolean) => !busy);
    this.tune();
    this.stops.push(wb.state.on("theme", () => this.tune()));
    await this.reveal();
    wb.drawn(this.ctx.id);
  }

  /** Software GL fills a cartoon slowly: the bridge's settings, and the --canvas-3d token's background. */
  tune(): void {
    const canvas = this.viewer?.plugin.canvas3d;
    if (!canvas) return;
    const off = { name: "off", params: {} };
    canvas.setProps({ postprocessing: { occlusion: off, outline: off, shadow: off } });
    const token = getComputedStyle(document.documentElement).getPropertyValue("--canvas-3d").trim();
    if (/^#[0-9a-f]{6}$/i.test(token)) canvas.setProps({ renderer: { backgroundColor: parseInt(token.slice(1), 16) } });
    canvas.requestDraw(true);
  }

  /** Fit the canvas to its box and wait for one draw. */
  async reveal(): Promise<void> {
    const canvas = this.viewer?.plugin.canvas3d;
    if (!canvas || this.target.offsetWidth === 0) return;
    this.viewer.handleResize();
    canvas.handleResize();
    const drawn = once(canvas.didDraw, () => true);
    canvas.requestDraw(true);
    await drawn;
  }

  turns = 0;

  /**
   * Move Mol*'s camera by its snapshot, at once: `right` and `up` turn it about the target in degrees,
   * `pan` shifts target and eye across the view by a fraction of their distance, `zoom` divides it.
   */
  move({ right = 0, up = 0, pan = [0, 0] as [number, number], zoom = 1 }): void {
    const camera = this.viewer?.plugin.canvas3d?.camera;
    if (!camera) return;
    const snap = camera.getSnapshot();
    const target = [...snap.target] as Vec;
    let eye = sub([...snap.position] as Vec, target);
    let upward = unit([...snap.up] as Vec);
    // The screen's right; the eye orbits against the turn, so the molecule's front moves the way named.
    const rightward = unit(cross(scale(eye, -1), upward));
    if (right) eye = rotate(eye, upward, -right);
    if (up) {
      eye = rotate(eye, rightward, up);
      upward = rotate(upward, rightward, up);
    }
    const shift = add(scale(rightward, pan[0] * Math.hypot(...eye)), scale(upward, pan[1] * Math.hypot(...eye)));
    eye = scale(eye, 1 / zoom);
    const centre = add(target, shift);
    camera.setState({ ...snap, target: centre, position: add(centre, eye), up: upward }, 0);
    this.viewer.plugin.canvas3d.requestDraw(true);
    this.turns++;
  }

  onKey(event: KeyboardEvent): void {
    if (event.altKey || event.ctrlKey || event.metaKey || (event.target as HTMLElement).matches?.("input, select, textarea")) return;
    const arrows: Record<string, [number, number]> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    if (event.key in arrows) {
      const [x, y] = arrows[event.key];
      if (event.shiftKey) this.move({ pan: [-x * PAN, -y * PAN] });
      else this.move({ right: x * TURN, up: y * TURN });
    } else if (event.key === "+" || event.key === "=") this.move({ zoom: ZOOM });
    else if (event.key === "-") this.move({ zoom: 1 / ZOOM });
    else return;
    event.preventDefault();
    event.stopPropagation();
  }

  probe(): Record<string, unknown> {
    const canvas = this.target.querySelector("canvas");
    const gl = canvas?.getContext("webgl2") ?? canvas?.getContext("webgl");
    return {
      builds: this.builds,
      canvasCreated: this.canvasCreated,
      canvases: this.target.querySelectorAll("canvas").length,
      contextLost: this.contextLost || Boolean(gl?.isContextLost()),
      draws: this.draws,
      turns: this.turns,
    };
  }

  dispose(): void {
    this.stops.forEach((stop) => stop());
    this.viewer?.dispose();
    this.viewer = null;
  }
}

function mount(element: HTMLElement, ctx: ViewContext) {
  const run = runOf(ctx.run);
  const box = Object.assign(document.createElement("div"), { className: "mol-view" });
  box.setAttribute("role", "region");
  box.setAttribute("aria-label", `Molecule viewer, ${run?.label ?? ctx.run}`);
  const head = Object.assign(document.createElement("div"), { className: "mol-head" });
  head.append(
    Object.assign(document.createElement("span"), { className: "mol-title", textContent: "Prepared structure" }),
    Object.assign(document.createElement("span"), { className: "mol-muted", textContent: run?.label ?? ctx.run }),
  );
  const target = Object.assign(document.createElement("div"), { className: "mol-target" });
  const help = Object.assign(document.createElement("p"), { className: "mol-help", id: `mol-help-${ctx.id.replace(/\W/g, "_")}`, textContent: KEYS });
  // The viewport takes focus and keys: an application, named, its keys described.
  Object.entries({ tabindex: "0", role: "application", "aria-roledescription": "3D view", "aria-label": `Prepared structure of ${run?.label ?? ctx.run}`, "aria-describedby": help.id })
    .forEach(([name, value]) => target.setAttribute(name, value));
  box.append(head, help, target);
  element.append(box);
  const view = new MoleculeView(target, ctx);
  views.set(ctx.id, view);
  // Captured on the viewport, before Mol*'s own key bindings below it see the arrows.
  target.addEventListener("keydown", (event) => view.onKey(event), true);
  view.build().catch((error) => {
    console.error(`${ctx.id}: the viewer failed`, error);
    box.append(Object.assign(document.createElement("p"), { className: "mol-error", textContent: `The viewer failed: ${error?.message ?? error}` }));
  });
  return {
    resize: () => void view.reveal(),
    probe: () => view.probe(),
    dispose: () => (view.dispose(), views.delete(ctx.id), element.replaceChildren()),
  };
}

/** The run to show: the command's argument, the active view's or the tree's selected one. */
function targetRun(args?: Record<string, unknown>): string {
  if (typeof args?.run === "string") return args.run;
  const active = wb.views.active();
  if (active) return active.run;
  const run = (wb.state.selection() ?? "").split(":")[0];
  if (run) return run;
  throw new Error("choose a run in the results tree first");
}

const plugin: Plugin = {
  name: "molecule",
  api: 1,
  async activate(workbench) {
    wb = workbench;
    tree = await wb.data.tree();
    document.head.append(Object.assign(document.createElement("style"), { textContent: STYLE }));
    wb.views.register({ kind: "molecule", title: (ctx) => `Molecule · ${runOf(ctx.run)?.label ?? ctx.run}`, mount });
    wb.commands.register({
      id: "molecule:open",
      label: "Open the molecule",
      group: "view",
      run: (args) => wb.views.open("molecule", targetRun(args), "structure"),
    });
    const onMolecule = () => Boolean(activeView());
    const ways: [string, string, number, number][] = [["left", "←", -1, 0], ["right", "→", 1, 0], ["up", "↑", 0, 1], ["down", "↓", 0, -1]];
    for (const [way, key, x, y] of ways) {
      wb.commands.register({ id: `molecule:turn-${way}`, label: `Turn the molecule ${way} (${key} in the view)`, group: "view", enabled: onMolecule, run: () => activeView()?.move({ right: x * TURN, up: y * TURN }) });
    }
    for (const [way, key, x, y] of ways) {
      wb.commands.register({ id: `molecule:pan-${way}`, label: `Pan the molecule ${way} (Shift+${key} in the view)`, group: "view", enabled: onMolecule, run: () => activeView()?.move({ pan: [-x * PAN, -y * PAN] }) });
    }
    wb.commands.register({ id: "molecule:zoom-in", label: "Zoom the molecule in (+ in the view)", group: "view", enabled: onMolecule, run: () => activeView()?.move({ zoom: ZOOM }) });
    wb.commands.register({ id: "molecule:zoom-out", label: "Zoom the molecule out (− in the view)", group: "view", enabled: onMolecule, run: () => activeView()?.move({ zoom: 1 / ZOOM }) });
  },
};

export default plugin;
