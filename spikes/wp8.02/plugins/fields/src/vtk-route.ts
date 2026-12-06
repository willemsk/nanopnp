// The `vtk` route (WP8.02's D2, D5): vtk.js draws the corner triangles through WebGL, each step of a
// drag, a wheel or a key rendering the scene again, with no cached bitmap. The points are (r, z, 0),
// the polys the triangles, the point scalars the server's values, interpolated before the colour
// table. The mesh layer is each triangle edge once, an actor of lines at opacity 0.35 drawn in the
// opaque pass over the surface, as the other routes draw it: the surface's edge visibility has no
// opacity, the polys' wireframe draws an inner edge twice, and vtk.js's translucent pass lost the
// opacity here; either way the edges covered the pore. The isolines and the outline are two actors of
// lines above it, all unlit, seen in parallel projection down z. vtk.js's interactor takes no event:
// the gestures are the furniture's (D6), and every word and number is the page's text (D3).

import "@kitware/vtk.js/Rendering/Profiles/Geometry";
import vtkDataArray from "@kitware/vtk.js/Common/Core/DataArray";
import vtkLookupTable from "@kitware/vtk.js/Common/Core/LookupTable";
import vtkPolyData from "@kitware/vtk.js/Common/DataModel/PolyData";
import vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import vtkMapper from "@kitware/vtk.js/Rendering/Core/Mapper";
import vtkGenericRenderWindow from "@kitware/vtk.js/Rendering/Misc/GenericRenderWindow";
import { table } from "./colours";
import { Furniture, tokens } from "./furniture";
import { Gestures } from "./gestures";
import type { MapRenderer } from "./renderer";
import type { Lines, MapLook, Marks, Prepared, Range } from "./routes";

/** A CSS colour as vtk.js's RGB, read back from a canvas so that any colour syntax resolves. */
function rgb(css: string): [number, number, number] {
  const canvas = Object.assign(document.createElement("canvas"), { width: 1, height: 1 });
  const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
  ctx.fillStyle = css;
  ctx.fillRect(0, 0, 1, 1);
  const [r, g, b] = ctx.getImageData(0, 0, 1, 1).data;
  return [r / 255, g / 255, b / 255];
}

/** Each segment of NaN-separated polylines as a line cell of two points, at height z. */
function linesData(lines: Lines, z: number) {
  const { x, y } = lines, points: number[] = [], cells: number[] = [];
  for (let k = 0; k + 1 < x.length; k++) {
    if (Number.isNaN(x[k]) || Number.isNaN(x[k + 1])) continue;
    const i = points.length / 3;
    points.push(x[k], y[k], z, x[k + 1], y[k + 1], z);
    cells.push(2, i, i + 1);
  }
  const data = vtkPolyData.newInstance();
  data.getPoints().setData(Float32Array.from(points), 3);
  data.getLines().setData(Uint32Array.from(cells));
  return data;
}

type Actor = ReturnType<typeof vtkActor.newInstance>;

export class VtkRenderer implements MapRenderer {
  private readonly furniture: Furniture;
  private readonly gestures: Gestures;
  private readonly window = vtkGenericRenderWindow.newInstance({ listenWindowResize: false });
  private readonly lut = vtkLookupTable.newInstance();
  private surface: Actor | null = null;
  private mesh: Actor | null = null;
  private isolines: Actor | null = null;
  private outline: Actor | null = null;
  private sent: Prepared | null = null;
  private marks: Marks = { cutZ: NaN, probes: [], crosshair: null };
  private shown: Range = { r: [NaN, NaN], z: [NaN, NaN] };
  private size = "";

  constructor(element: HTMLElement) {
    this.furniture = new Furniture(element);
    const surface = this.furniture.surface;
    try {
      this.window.setContainer(surface);
      // vtk.js binds its interactor to the container and makes it a tab stop: it takes no event here (D5).
      this.window.getInteractor().unbindEvents();
      surface.removeAttribute("tabindex");
      surface.style.removeProperty("touch-action");
      surface.style.removeProperty("user-select");
      const canvas = (this.window.getApiSpecificRenderWindow() as unknown as { getCanvas(): HTMLCanvasElement }).getCanvas();
      canvas.setAttribute("aria-hidden", "true");
      this.window.setBackground([0, 0, 0, 0]);
    } catch (error) {
      // No WebGL: the next route draws on an element this route left as it found it.
      this.furniture.dispose();
      throw error;
    }
    this.gestures = new Gestures(element, () => ({ range: this.shown, box: this.furniture.box }), (range) => this.step(range));
  }

  private build(p: Prepared): void {
    const renderer = this.window.getRenderer();
    [this.surface, this.mesh, this.isolines, this.outline].forEach((actor) => actor && renderer.removeActor(actor));
    const { mesh } = p.data, n = mesh.vertices.length / 2, points = new Float32Array(3 * n);
    for (let i = 0; i < n; i++) {
      points[3 * i] = mesh.vertices[2 * i];
      points[3 * i + 1] = mesh.vertices[2 * i + 1];
    }
    const nt = mesh.triangles.length / 3, polys = new Uint32Array(4 * nt);
    for (let k = 0; k < nt; k++) polys.set([3, mesh.triangles[3 * k], mesh.triangles[3 * k + 1], mesh.triangles[3 * k + 2]], 4 * k);
    const data = vtkPolyData.newInstance();
    data.getPoints().setData(points, 3);
    data.getPolys().setData(polys);
    data.getPointData().setScalars(vtkDataArray.newInstance({ name: "values", numberOfComponents: 1, values: mesh.values }));
    const mapper = vtkMapper.newInstance({ interpolateScalarsBeforeMapping: true, useLookupTableScalarRange: false });
    mapper.setInputData(data);
    mapper.setLookupTable(this.lut);
    mapper.setScalarRange(p.min, p.max);
    mapper.setInterpolateScalarsBeforeMapping(true);
    this.surface = vtkActor.newInstance();
    this.surface.setMapper(mapper);
    const lineActor = (lines: Lines, z: number, width: number) => {
      const m = vtkMapper.newInstance({ scalarVisibility: false });
      m.setInputData(linesData(lines, z));
      const actor = vtkActor.newInstance();
      actor.setMapper(m);
      actor.getProperty().setLineWidth(width);
      return actor;
    };
    this.mesh = lineActor(p.edges, 0.005, 0.5);
    this.mesh.getProperty().setOpacity(0.35);
    this.mesh.setForceOpaque(true);
    this.isolines = lineActor(p.isolines, 0.01, 0.8);
    this.outline = lineActor(p.outline, 0.02, 2);
    for (const actor of [this.surface, this.mesh, this.isolines, this.outline]) {
      actor.getProperty().setLighting(false);
      renderer.addActor(actor);
    }
    this.sent = p;
  }

  async draw(p: Prepared, look: MapLook, range: Range, marks: Marks): Promise<void> {
    if (this.sent !== p) this.build(p);
    const t = tokens(), on = (layer: string) => look.layers.includes(layer as never);
    const colours = table(look.scale), lutTable = vtkDataArray.newInstance({ numberOfComponents: 4, values: new Uint8Array(colours) });
    this.lut.setTable(lutTable);
    this.surface!.setVisibility(on("surface"));
    this.mesh!.setVisibility(on("mesh"));
    this.mesh!.getProperty().setColor(...rgb(t.muted));
    this.isolines!.setVisibility(on("contours"));
    this.isolines!.getProperty().setColor(...rgb(t.ink));
    this.outline!.setVisibility(on("outline"));
    this.outline!.getProperty().setColor(...rgb(t.ink));
    this.marks = marks;
    this.furniture.look(look, p.min, p.max);
    this.furniture.mark(marks);
    this.paint(range);
  }

  async move(range: Range): Promise<void> {
    this.step(range);
  }

  async mark(marks: Marks): Promise<void> {
    this.marks = marks;
    this.furniture.mark(marks);
  }

  async cut(z: number): Promise<void> {
    await this.mark({ ...this.marks, cutZ: z });
  }

  range(): Range {
    return { r: [...this.shown.r], z: [...this.shown.z] };
  }

  resize(): void {
    if (Number.isFinite(this.shown.r[0])) this.paint(this.shown);
  }

  private step(range: Range): void {
    if (this.sent) this.paint(range);
  }

  /** Render the range: the box fitted to it, the camera on its centre, the furniture over it. */
  private paint(range: Range): void {
    const box = this.furniture.fit(range), dpr = window.devicePixelRatio || 1;
    const size = `${Math.floor(box.width * dpr)}x${Math.floor(box.height * dpr)}`;
    if (size !== this.size) {
      this.size = size;
      this.window.resize();
    }
    const renderer = this.window.getRenderer(), camera = renderer.getActiveCamera();
    const cr = (range.r[0] + range.r[1]) / 2, cz = (range.z[0] + range.z[1]) / 2;
    camera.setParallelProjection(true);
    camera.setFocalPoint(cr, cz, 0);
    camera.setPosition(cr, cz, 10);
    camera.setViewUp(0, 1, 0);
    camera.setParallelScale((range.z[1] - range.z[0]) / 2);
    camera.setClippingRange(5, 15);
    this.window.getRenderWindow().render();
    this.furniture.paint(range);
    this.shown = { r: [...range.r], z: [...range.z] };
  }

  dispose(): void {
    this.gestures.dispose();
    this.window.delete();
    this.furniture.dispose();
  }
}
