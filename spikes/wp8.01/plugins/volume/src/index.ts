// The volume plugin: a third party's renderer, vtk.js without a framework. The field turned about the
// axis as image data, an isosurface at mid-range and the grid's outline, turned, panned, rolled and zoomed
// by vtk.js's drags, by the keys of the focused view or by the commands the properties pane offers (WCAG
// 2.1.1, 2.5.7); play steps the eight frames in a loop. A hidden view stops its loop but keeps its canvas
// and context.

import "@kitware/vtk.js/Rendering/Profiles/Geometry";
import vtkDataArray from "@kitware/vtk.js/Common/Core/DataArray";
import vtkImageData from "@kitware/vtk.js/Common/DataModel/ImageData";
import vtkImageMarchingCubes from "@kitware/vtk.js/Filters/General/ImageMarchingCubes";
import vtkOutlineFilter from "@kitware/vtk.js/Filters/General/OutlineFilter";
import vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import vtkMapper from "@kitware/vtk.js/Rendering/Core/Mapper";
import vtkGenericRenderWindow from "@kitware/vtk.js/Rendering/Misc/GenericRenderWindow";
import type { Field3D } from "./shared/api";
import type { Plugin, ViewContext, ViewHandle, WorkbenchApi } from "./shared/workbench-api";

let wb: WorkbenchApi;
let labels = new Map<string, string>();
let fields = new Map<string, Set<string>>();
const views = new Map<string, Volume>();

const STYLE = `
.vol-view { display: flex; flex-direction: column; height: 100%; }
.vol-head { display: flex; flex-wrap: wrap; gap: 2px 10px; align-items: center; padding: 4px 8px; min-height: 34px; border-bottom: 1px solid var(--line); font-size: var(--text-sm); }
.vol-head b { font-weight: 600; }
.vol-head span { color: var(--muted); }
.vol-head .vol-error { color: var(--err); }
.vol-help { margin: 0; padding: 2px 8px; font-size: var(--text-sm); color: var(--muted); border-bottom: 1px solid var(--line); }
/* Two bands, white outside and the canvas's #0d0f13 inside, 19:1 apart (WCAG technique C40, 1.4.11),
   drawn above vtk.js's canvas. */
.vol-canvas:focus-visible { outline: none; }
.vol-canvas:focus-visible::after {
  content: ""; position: absolute; inset: 0; z-index: 1; pointer-events: none;
  border: var(--focus-width) solid #ffffff; box-shadow: inset 0 0 0 var(--focus-width) #0d0f13;
}
.vol-canvas { flex: 1; min-height: 0; position: relative; background: var(--canvas-3d); }
`;

const TURN = 10, ZOOM = 1.25, PAN = 0.05, ROLL = 10;
// Each of vtk.js's drags has a key: a drag turns, Shift-drag pans, Ctrl- or Alt-drag rolls, the wheel zooms.
const KEYS = "Arrows turn the view, Shift with an arrow pans it, Q and E roll it, plus and minus zoom; a drag turns it too.";

const rgb = (name: string, fallback: [number, number, number]): [number, number, number] => {
  const hex = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const m = /^#([0-9a-f]{6})$/i.exec(hex);
  return m ? ([0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16) / 255) as [number, number, number]) : fallback;
};

class Volume {
  frames = 0;
  turns = 0;
  contextLost = false;
  canvasCreated = 0;
  playing = false;
  private visible = false;
  private frame = 7;
  private readonly cache = new Map<number, Promise<Field3D>>();
  private readonly window = vtkGenericRenderWindow.newInstance({ listenWindowResize: false });
  private readonly image = vtkImageData.newInstance();
  private readonly surface = vtkImageMarchingCubes.newInstance({ contourValue: 0, computeNormals: true, mergePoints: true });
  private readonly head = document.createElement("div");
  private readonly box = document.createElement("div");
  private readonly observer: ResizeObserver;
  private drawnOnce = false;
  private actors: ReturnType<typeof vtkActor.newInstance>[] = [];

  constructor(element: HTMLElement, readonly ctx: ViewContext) {
    const view = Object.assign(document.createElement("div"), { className: "vol-view" });
    this.head.className = "vol-head";
    this.box.className = "vol-canvas";
    // vtk.js makes the box focusable and takes keys and drags on it: an application, not an image (4.1.2).
    this.box.setAttribute("role", "application");
    this.box.setAttribute("aria-roledescription", "3D view");
    const help = Object.assign(document.createElement("p"), { className: "vol-help", id: `vol-help-${ctx.id.replace(/\W/g, "_")}`, textContent: KEYS });
    this.box.setAttribute("aria-describedby", help.id);
    // Named before its first frame, so that a focus before the field arrives finds a name (4.1.2).
    this.box.setAttribute("aria-label", `${labels.get(ctx.quantity) ?? ctx.quantity} of run ${ctx.run} in 3D, loading`);
    this.box.addEventListener("keydown", (event) => this.onKey(event));
    view.append(this.head, help, this.box);
    element.append(view);

    this.window.setContainer(this.box);
    const canvas = (this.window.getApiSpecificRenderWindow() as any).getCanvas() as HTMLCanvasElement;
    this.canvasCreated = Date.now();
    canvas.addEventListener("webglcontextlost", () => (this.contextLost = true));
    canvas.addEventListener("webglcontextrestored", () => (this.contextLost = false));
    this.window.setBackground(rgb("--canvas-3d", [0.05, 0.06, 0.07]));

    this.surface.setInputData(this.image);
    const surfaceMapper = vtkMapper.newInstance({ scalarVisibility: false });
    surfaceMapper.setInputConnection(this.surface.getOutputPort());
    const surfaceActor = vtkActor.newInstance();
    surfaceActor.setMapper(surfaceMapper);
    surfaceActor.getProperty().setColor(0.62, 0.55, 1.0);
    const outline = vtkOutlineFilter.newInstance();
    outline.setInputData(this.image);
    const outlineMapper = vtkMapper.newInstance();
    outlineMapper.setInputConnection(outline.getOutputPort());
    const outlineActor = vtkActor.newInstance();
    outlineActor.setMapper(outlineMapper);
    outlineActor.getProperty().setColor(...rgb("--canvas-3d-ink", [0.9, 0.9, 0.93]));
    // The actors join once the image has data: a render before that fails inside the contour filter.
    this.actors = [surfaceActor, outlineActor];

    // display: none gives a zero box: the loop pauses there and resumes when the host shows the view.
    this.observer = new ResizeObserver(([entry]) => {
      const was = this.visible;
      this.visible = entry.contentRect.width > 0 && entry.contentRect.height > 0;
      if (this.visible && !was) this.resize();
    });
    this.observer.observe(this.box);
  }

  private field(frame: number): Promise<Field3D> {
    if (!this.cache.has(frame)) this.cache.set(frame, wb.data.field3d(this.ctx.run, this.ctx.quantity, frame));
    return this.cache.get(frame)!;
  }

  failed = false;

  /** A field the server does not give: the head says so, and the box, with nothing to show, leaves the focus order. */
  private fail(error: unknown): void {
    if (this.failed) return;
    this.failed = true;
    this.playing = false;
    const message = `No 3D field for ${labels.get(this.ctx.quantity) ?? this.ctx.quantity} of ${labels.get(this.ctx.run) ?? this.ctx.run}: ${(error as Error)?.message ?? error}`;
    this.head.replaceChildren(Object.assign(document.createElement("span"), { className: "vol-error", textContent: message }));
    this.head.setAttribute("role", "alert");
    this.box.hidden = true;
    (this.box.previousElementSibling as HTMLElement).hidden = true; // the keys' help, for a box no longer shown
    this.box.removeAttribute("role");
    this.box.tabIndex = -1;
  }

  /** Put one frame's field in, contour it at the server's mid-range level and render. */
  async show(frame: number): Promise<void> {
    if (this.failed) return;
    let field: Field3D;
    try {
      field = await this.field(frame);
    } catch (error) {
      return this.fail(error);
    }
    if (!this.visible) return;
    const spacing = (2 * field.extentNm) / (field.n - 1);
    this.image.setDimensions(field.n, field.n, field.n);
    this.image.setSpacing([spacing, spacing, spacing]);
    this.image.setOrigin([-field.extentNm, -field.extentNm, -field.extentNm]);
    this.image.getPointData().setScalars(vtkDataArray.newInstance({ name: "field", numberOfComponents: 1, values: field.values }));
    this.image.modified();
    const iso = field.iso; // the server's level (D5)
    this.surface.setContourValue(iso);
    if (!this.drawnOnce) {
      this.actors.forEach((actor) => this.window.getRenderer().addActor(actor));
      // The pore's axis, z, upright; the view from slightly above.
      const camera = this.window.getRenderer().getActiveCamera();
      camera.setFocalPoint(0, 0, 0);
      camera.setPosition(0, -1, 0.45);
      camera.setViewUp(0, 0, 1);
      camera.azimuth(35);
      this.window.getRenderer().resetCamera();
      camera.zoom(1.35);
    }
    this.window.getRenderWindow().render();
    this.drawnOnce = true;
    this.frame = frame;
    this.frames++;
    this.head.innerHTML = "";
    const label = Object.assign(document.createElement("b"), { textContent: `${labels.get(this.ctx.quantity) ?? this.ctx.quantity}, ${labels.get(this.ctx.run) ?? this.ctx.run}` });
    const detail = Object.assign(document.createElement("span"), { textContent: `isosurface at ${iso.toPrecision(3)} ${field.unit}, frame ${frame + 1} of ${field.frames}` });
    this.head.append(label, detail);
    this.box.setAttribute("aria-label", `${labels.get(this.ctx.quantity) ?? this.ctx.quantity} of run ${this.ctx.run} in 3D: ${detail.textContent}`);
    wb.drawn(this.ctx.id);
  }

  /** Turn the camera about the focal point, in degrees: right and up are positive. */
  turn(right: number, up: number): void {
    if (!this.drawnOnce) return;
    const camera = this.window.getRenderer().getActiveCamera();
    // The camera orbits against the turn, so the surface's front moves the way named.
    camera.azimuth(-right);
    camera.elevation(-up);
    camera.orthogonalizeViewUp();
    this.window.getRenderer().resetCameraClippingRange();
    this.window.getRenderWindow().render();
    this.turns++;
  }

  zoom(factor: number): void {
    if (!this.drawnOnce) return;
    this.window.getRenderer().getActiveCamera().zoom(factor);
    this.window.getRenderWindow().render();
    this.turns++;
  }

  /** Move the field across the view, right and up positive, by fractions of the camera's distance: Shift-drag's pan. */
  pan(right: number, up: number): void {
    if (!this.drawnOnce) return;
    const camera = this.window.getRenderer().getActiveCamera();
    const ahead = camera.getDirectionOfProjection(), upward = camera.getViewUp();
    const across = [ahead[1] * upward[2] - ahead[2] * upward[1], ahead[2] * upward[0] - ahead[0] * upward[2], ahead[0] * upward[1] - ahead[1] * upward[0]];
    const norm = Math.hypot(...across) || 1, distance = camera.getDistance();
    // The camera moves against the field.
    const shift = [0, 1, 2].map((i) => -distance * ((right * across[i]) / norm + up * upward[i]));
    const [f, p] = [camera.getFocalPoint(), camera.getPosition()];
    camera.setFocalPoint(f[0] + shift[0], f[1] + shift[1], f[2] + shift[2]);
    camera.setPosition(p[0] + shift[0], p[1] + shift[1], p[2] + shift[2]);
    this.window.getRenderer().resetCameraClippingRange();
    this.window.getRenderWindow().render();
    this.turns++;
  }

  /** Turn the view about the line of sight, in degrees, anticlockwise positive: Ctrl-drag's roll. */
  roll(degrees: number): void {
    if (!this.drawnOnce) return;
    // vtk.js turns the view-up clockwise about the line of sight, so the field turns anticlockwise.
    this.window.getRenderer().getActiveCamera().roll(degrees);
    this.window.getRenderWindow().render();
    this.turns++;
  }

  private onKey(event: KeyboardEvent): void {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const arrows: Record<string, [number, number]> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    if (event.key in arrows) {
      const [x, y] = arrows[event.key];
      if (event.shiftKey) this.pan(x * PAN, y * PAN);
      else this.turn(x * TURN, y * TURN);
    } else if (event.key === "q" || event.key === "Q") this.roll(ROLL);
    else if (event.key === "e" || event.key === "E") this.roll(-ROLL);
    else if (event.key === "+" || event.key === "=") this.zoom(ZOOM);
    else if (event.key === "-") this.zoom(1 / ZOOM);
    else return;
    event.preventDefault();
    event.stopPropagation();
  }

  resize(): void {
    if (!this.visible) return;
    this.window.resize();
    if (!this.drawnOnce) void this.show(this.frame);
    else this.window.getRenderWindow().render();
    if (this.playing) this.loop();
  }

  play(): void {
    this.playing = true;
    this.loop();
  }
  stop(): void {
    this.playing = false;
  }
  private looping = false;
  private loop(): void {
    if (this.looping) return;
    this.looping = true;
    const step = async () => {
      if (!this.playing || !this.visible) return void (this.looping = false);
      try {
        await this.show((this.frame + 1) % 8);
      } catch (error) {
        // A frame that fails stops the play; Play starts it again.
        console.error("volume: a frame failed", error);
        this.playing = false;
        this.looping = false;
        return;
      }
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  probe(): Record<string, unknown> {
    const gl = (this.window.getApiSpecificRenderWindow() as any).get3DContext?.() as WebGL2RenderingContext | null;
    const info = gl?.getExtension("WEBGL_debug_renderer_info");
    return { frames: this.frames, turns: this.turns, contextLost: this.contextLost || Boolean(gl?.isContextLost()), canvasCreated: this.canvasCreated, renderer: info && gl ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : null };
  }

  dispose(): void {
    this.playing = false;
    this.observer.disconnect();
    this.window.delete();
  }
}

const activeVolume = (): Volume | undefined => views.get(wb.views.active()?.id ?? "");

const plugin: Plugin = {
  name: "volume",
  api: 1,
  async activate(workbench) {
    wb = workbench;
    const runs = (await wb.data.tree()).projects.flatMap((p) => p.runs);
    labels = new Map([...runs.map((r) => [r.id, r.label] as const), ...runs.flatMap((r) => r.quantities.map((q) => [q.id, q.label] as const))]);
    fields = new Map(runs.map((r) => [r.id, new Set(r.quantities.map((q) => q.id))]));
    document.head.append(Object.assign(document.createElement("style"), { textContent: STYLE }));
    wb.views.register({
      kind: "volume",
      title: (ctx) => `${labels.get(ctx.quantity) ?? ctx.quantity} 3D · ${ctx.run}`,
      mount(element, ctx): ViewHandle {
        const volume = new Volume(element, ctx);
        views.set(ctx.id, volume);
        return {
          resize: () => volume.resize(),
          probe: () => volume.probe(),
          dispose: () => (volume.dispose(), views.delete(ctx.id)),
        };
      },
    });
    wb.commands.register({
      id: "volume:open",
      label: "Open 3D volume",
      group: "view",
      // Only a quantity the tree lists for the run has a field to turn: the molecule's "structure" has none.
      enabled: () => {
        const view = wb.views.active();
        return view !== null && view.kind !== "volume" && Boolean(fields.get(view.run)?.has(view.quantity));
      },
      run: () => {
        const view = wb.views.active();
        if (view) wb.views.open("volume", view.run, view.quantity);
      },
    });
    const onVolume = () => Boolean(activeVolume());
    const turns: [string, string, number, number][] = [["left", "←", -TURN, 0], ["right", "→", TURN, 0], ["up", "↑", 0, TURN], ["down", "↓", 0, -TURN]];
    for (const [way, key, right, up] of turns) {
      wb.commands.register({ id: `volume:turn-${way}`, label: `Turn the 3D view ${way} (${key} in the view)`, group: "view", enabled: onVolume, run: () => activeVolume()?.turn(right, up) });
    }
    for (const [way, key, right, up] of turns) {
      wb.commands.register({ id: `volume:pan-${way}`, label: `Pan the 3D view ${way} (Shift+${key} in the view)`, group: "view", enabled: onVolume, run: () => activeVolume()?.pan(Math.sign(right) * PAN, Math.sign(up) * PAN) });
    }
    wb.commands.register({ id: "volume:roll-left", label: "Roll the 3D view anticlockwise (Q in the view)", group: "view", enabled: onVolume, run: () => activeVolume()?.roll(ROLL) });
    wb.commands.register({ id: "volume:roll-right", label: "Roll the 3D view clockwise (E in the view)", group: "view", enabled: onVolume, run: () => activeVolume()?.roll(-ROLL) });
    wb.commands.register({ id: "volume:zoom-in", label: "Zoom the 3D view in (+ in the view)", group: "view", enabled: onVolume, run: () => activeVolume()?.zoom(ZOOM) });
    wb.commands.register({ id: "volume:zoom-out", label: "Zoom the 3D view out (− in the view)", group: "view", enabled: onVolume, run: () => activeVolume()?.zoom(1 / ZOOM) });
    wb.commands.register({ id: "volume:play", label: "Play the frames", group: "view", enabled: () => Boolean(activeVolume() && !activeVolume()!.playing), run: () => activeVolume()?.play() });
    wb.commands.register({ id: "volume:stop", label: "Stop playing", group: "view", enabled: () => Boolean(activeVolume()?.playing), run: () => activeVolume()?.stop() });
  },
};

export default plugin;
