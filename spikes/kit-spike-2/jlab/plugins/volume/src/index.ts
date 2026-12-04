// A third party's renderer, with vtk.js and no framework: the field turned about the axis as image data, an
// isosurface at mid-range and the grid's outline, turned by mouse or arrow keys, and an eight-frame playback.
// Portable: it imports only vtk.js and, as types, the workbench interface.

import "@kitware/vtk.js/Rendering/Profiles/Geometry";
import vtkGenericRenderWindow from "@kitware/vtk.js/Rendering/Misc/GenericRenderWindow";
import vtkImageData from "@kitware/vtk.js/Common/DataModel/ImageData";
import vtkDataArray from "@kitware/vtk.js/Common/Core/DataArray";
import vtkImageMarchingCubes from "@kitware/vtk.js/Filters/General/ImageMarchingCubes";
import vtkImageDataOutlineFilter from "@kitware/vtk.js/Filters/General/ImageDataOutlineFilter";
import vtkMapper from "@kitware/vtk.js/Rendering/Core/Mapper";
import vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import type { Field3D } from "./shared/api";
import type { Plugin, ViewContext, ViewHandle, WorkbenchApi } from "./shared/workbench-api";

let wb: WorkbenchApi;
const players = new Map<string, { play(): void; stop(): void; playing(): boolean }>();

function mount(element: HTMLElement, context: ViewContext): ViewHandle {
  element.classList.add("volume-view");
  const head = document.createElement("div");
  head.className = "volume-head";
  const holder = document.createElement("div");
  holder.className = "volume-canvas";
  holder.tabIndex = 0;
  holder.setAttribute("role", "img");
  holder.setAttribute("aria-label", `${context.quantity} of run ${context.run} in 3D: an isosurface at mid-range and the grid's outline. Arrow keys turn it.`);
  element.append(head, holder);

  const view = vtkGenericRenderWindow.newInstance({ background: [0.051, 0.059, 0.075], listenWindowResize: false });
  view.setContainer(holder);
  const canvasCreated = Date.now();
  const gl = view.getApiSpecificRenderWindow() as any;
  const canvas: HTMLCanvasElement = gl.getCanvas();
  let contextLost = false, frames = 0, frame = 7, timer = 0, playing = false, disposed = false;
  canvas.addEventListener("webglcontextlost", () => (contextLost = true));
  canvas.setAttribute("aria-hidden", "true");

  const image = vtkImageData.newInstance();
  const scalars = vtkDataArray.newInstance({ name: context.quantity, numberOfComponents: 1, values: new Float32Array(8) });
  const surface = vtkImageMarchingCubes.newInstance({ contourValue: 0, computeNormals: true, mergePoints: true });
  const outline = vtkImageDataOutlineFilter.newInstance();
  outline.setGenerateFaces(false);
  outline.setGenerateLines(true);
  surface.setInputData(image);
  outline.setInputData(image);
  const actors = [surface, outline].map((filter, i) => {
    const mapper = vtkMapper.newInstance();
    mapper.setInputConnection(filter.getOutputPort());
    mapper.setScalarVisibility(false);
    const actor = vtkActor.newInstance();
    actor.setMapper(mapper);
    actor.getProperty().setColor(...((i === 0 ? [0.71, 0.64, 1.0] : [0.91, 0.92, 0.94]) as [number, number, number]));
    view.getRenderer().addActor(actor);
    return actor;
  });
  void actors;
  let label = context.quantity;
  void wb.data.tree().then((t) => (label = t.projects.flatMap((p) => p.runs).find((r) => r.id === context.run)?.quantities.find((q) => q.id === context.quantity)?.label ?? label));
  const cache = new Map<number, Promise<Field3D>>();
  const field = (f: number) => cache.get(f) ?? (cache.set(f, wb.data.field3d(context.run, context.quantity, f)), cache.get(f)!);

  function render(): void {
    if (disposed || holder.offsetWidth === 0) return;
    view.getRenderWindow().render();
    frames++;
    wb.drawn(context.id);
  }
  async function show(f: number, first = false): Promise<void> {
    const data = await field(f);
    if (disposed) return;
    const step = (2 * data.extentNm) / (data.n - 1);
    image.setDimensions([data.n, data.n, data.n]);
    image.setSpacing([step, step, step]);
    image.setOrigin([-data.extentNm, -data.extentNm, -data.extentNm]);
    scalars.setData(data.values, 1);
    image.getPointData().setScalars(scalars);
    image.modified();
    const middle = (data.min + data.max) / 2;
    surface.setContourValue(middle);
    head.textContent = `${label} · ${context.run} · isosurface at ${middle.toPrecision(3)} ${data.unit} · frame ${f + 1} of ${data.frames}`;
    if (first) {
      const camera = view.getRenderer().getActiveCamera();
      view.getRenderer().resetCamera();
      camera.elevation(25);
      camera.azimuth(35);
      camera.orthogonalizeViewUp();
      view.getRenderer().resetCamera();
      camera.zoom(1.1);
    }
    view.resize();
    render();
  }
  function tick(): void {
    if (!playing) return;
    frame = (frame + 1) % 8;
    void show(frame).then(() => { if (playing) timer = window.setTimeout(tick, 16); });
  }
  holder.addEventListener("keydown", (event) => {
    const camera = view.getRenderer().getActiveCamera();
    const turn = { ArrowLeft: [-10, 0], ArrowRight: [10, 0], ArrowUp: [0, 10], ArrowDown: [0, -10] }[event.key];
    if (!turn) return;
    event.preventDefault();
    camera.azimuth(turn[0]);
    camera.elevation(turn[1]);
    camera.orthogonalizeViewUp();
    render();
  });
  players.set(context.id, {
    play: () => { if (!playing) { playing = true; tick(); } },
    stop: () => { playing = false; clearTimeout(timer); },
    playing: () => playing,
  });
  void show(frame, true);

  return {
    resize: () => { if (holder.offsetWidth > 0) { view.resize(); render(); } },
    probe: () => {
      const context3d = gl.getContext?.() as WebGL2RenderingContext | null;
      const info = context3d?.getExtension("WEBGL_debug_renderer_info");
      return { frames, contextLost, canvasCreated, renderer: context3d ? context3d.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : context3d.RENDERER) : null };
    },
    dispose: () => { disposed = true; playing = false; clearTimeout(timer); players.delete(context.id); view.delete(); element.replaceChildren(); },
  };
}

const activeVolume = () => { const a = wb.views.active(); return a?.kind === "volume" ? players.get(a.id) : undefined; };

const plugin: Plugin = {
  name: "volume",
  api: 1,
  activate(workbench) {
    wb = workbench;
    wb.views.register({ kind: "volume", title: (c) => `3D · ${c.run} · ${c.quantity}`, mount });
    wb.commands.register({
      id: "volume:open", label: "Open the field in 3D", keys: ["Alt Shift V"], group: "view",
      enabled: () => wb.views.active() !== null,
      run: (args) => {
        const a = wb.views.active();
        const run = String(args?.run ?? a?.run ?? ""), quantity = String(args?.quantity ?? a?.quantity ?? "");
        if (run && quantity) wb.views.open("volume", run, quantity);
      },
    });
    wb.commands.register({ id: "volume:play", label: "Play the 3D frames", keys: ["Alt Shift P"], group: "view", enabled: () => !!activeVolume() && !activeVolume()!.playing(), run: () => activeVolume()?.play() });
    wb.commands.register({ id: "volume:stop", label: "Stop the 3D frames", group: "view", enabled: () => !!activeVolume()?.playing(), run: () => { for (const p of players.values()) p.stop(); } });
    const style = document.createElement("style");
    style.textContent = `
.volume-view { display: flex; flex-direction: column; }
.volume-head { flex: none; padding: 6px 12px 4px; font-size: var(--text-sm); color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.volume-canvas { position: relative; flex: 1 1 0; min-height: 0; background: var(--canvas-3d); outline-offset: -3px; }`;
    document.head.appendChild(style);
  },
};
export default plugin;
