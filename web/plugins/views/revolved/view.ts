// The revolution (WB-56, WB-118): a field on two cut faces about the pore's axis, parted by material, and the
// fluid's boundary swept between, so that a quarter is cut away. vtk.js draws each part on one WebGL canvas, made
// once and kept while the view is moved, hidden and shown again: lit and smoothly shaded, each part at its own
// opacity, a part with values through its bar's table and one without in its colour, or the theme's grey. The
// camera looks into the cut-away quarter; a drag or the arrows turn it 10°, + and − zoom, 0 fits. The bar stands
// under the canvas, as the map's ends and title say.

import "@kitware/vtk.js/Rendering/Profiles/Geometry";
import vtkCellArray from "@kitware/vtk.js/Common/Core/CellArray";
import vtkDataArray from "@kitware/vtk.js/Common/Core/DataArray";
import vtkLookupTable from "@kitware/vtk.js/Common/Core/LookupTable";
import vtkPolyData from "@kitware/vtk.js/Common/DataModel/PolyData";
import vtkPolyDataNormals from "@kitware/vtk.js/Filters/Core/PolyDataNormals";
import vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import vtkMapper from "@kitware/vtk.js/Rendering/Core/Mapper";
import vtkRenderer from "@kitware/vtk.js/Rendering/Core/Renderer";
import vtkRenderWindow from "@kitware/vtk.js/Rendering/Core/RenderWindow";
import vtkOpenGLRenderWindow from "@kitware/vtk.js/Rendering/OpenGL/RenderWindow";
import type { Bar, RevolvedHead, RevolvedPart } from "../../../src/scenes";
import type { Arrays, NamedArray, ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { fileName, frame, readout, rules, type StripTool, saveFile, strip } from "../chrome";
import { type Deletable, drop, same } from "../objects";
import { Source } from "../source";
import { reasonOf } from "../words";

type Colour = [number, number, number];

/** How far an arrow key or a strip's turn turns the revolution, in degrees, and a drag's degrees per CSS pixel. */
const TURN_DEG = 10;
const DRAG_DEG_PER_PX = 0.4;
const ZOOM = 1.25;
/** The camera's view angle as the view opens and as 0 fits it, in degrees: vtk's own. */
const VIEW_ANGLE = 30;
/** The direction the camera looks from as the view opens: into the quarter cut away, from a little above. */
const LOOK_FROM: [number, number, number] = [Math.SQRT1_2, -Math.SQRT1_2, 0.5];
/** A part with no values and no colour is drawn in its theme's grey, which reads on either canvas once lit. */
const GREY: Record<"light" | "dark", string> = { light: "#b4b4b4", dark: "#6e727b" };
/** The bar's ramp is drawn through this many of its table's colours. */
const RAMP_STOPS = 16;

const RULES = `
.np-revolved { position: absolute; inset: 0; outline: none; touch-action: none; cursor: grab; }
.np-revolved:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px)); }
.np-revolved[data-dragging] { cursor: grabbing; }
.np-revolved-bar { display: flex; align-items: center; gap: var(--gap); padding: 2px var(--pad); }
.np-revolved-bar[hidden] { display: none; }
.np-revolved-bar-title { font-weight: 600; }
.np-revolved-bar-ramp { flex: 0 1 12em; min-width: 4em; height: 10px; border: 1px solid var(--canvas-plot-ink); border-radius: 2px; }
.np-revolved-empty { position: absolute; inset: 0; display: grid; place-items: center; margin: 0; padding: var(--pad); color: var(--muted); text-align: center; }
.np-revolved-empty[hidden] { display: none; }
`;

function colourOf(text: string): Colour {
  const found = /^#([0-9a-f]{6})$/i.exec(text.trim());
  if (!found) return [0, 0, 0];
  return [0, 2, 4].map((k) => Number.parseInt(found[1].slice(k, k + 2), 16) / 255) as Colour;
}

function named(
  arrays: Record<string, NamedArray>,
  name: string,
  dtype: NamedArray["dtype"],
  width: number,
): NamedArray {
  const found = arrays[name];
  if (found === undefined) throw new Error(`The revolution's scene names an array it does not hold: ${name}.`);
  if (found.dtype !== dtype) throw new Error(`The revolution's array ${name} is ${found.dtype}, not ${dtype}.`);
  if (width > 1 && found.values.length % width !== 0) {
    throw new Error(`The revolution's array ${name} is not of ${width} columns.`);
  }
  return found;
}

/** Triangles as vtk's cell array: each cell's size, then its point indices. */
function cellArray(indices: Uint32Array): vtkCellArray {
  const m = indices.length / 3;
  const out = new Uint32Array(m * 4);
  for (let k = 0; k < m; k += 1) {
    out[4 * k] = 3;
    for (let j = 0; j < 3; j += 1) out[4 * k + 1 + j] = indices[3 * k + j];
  }
  return vtkCellArray.newInstance({ values: out });
}

interface Drawn {
  part: RevolvedPart;
  actor: vtkActor;
  mapper: vtkMapper;
  table: vtkLookupTable | null;
  triangles: number;
  /** What it was built from, its id, its arrays and whether the bar colours it: the same again keeps its objects. */
  built: unknown[];
  /** Every object of vtk.js it is drawn by. */
  made: Deletable[];
  /** What its table was filled from last: the same again fills nothing. */
  painted?: unknown[];
}

/** The revolution's drawing: its canvas, held for the view's life, and an actor per part of its scene. */
class Drawing {
  readonly window = vtkRenderWindow.newInstance();
  readonly renderer = vtkRenderer.newInstance();
  readonly gl = vtkOpenGLRenderWindow.newInstance();
  readonly canvas: HTMLCanvasElement;
  frames = 0;
  contextLost = 0;
  drawn: Drawn[] = [];
  /** The parts whose objects the last scene kept, by id. */
  kept: string[] = [];
  private size: [number, number] = [0, 0];

  constructor(container: HTMLElement) {
    this.window.addRenderer(this.renderer);
    this.window.addView(this.gl);
    this.gl.setContainer(container);
    const canvas = this.gl.getCanvas();
    if (canvas === null) throw new Error("vtk.js made no canvas for the revolution.");
    this.canvas = canvas;
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.display = "block";
    canvas.addEventListener("webglcontextlost", () => {
      this.contextLost += 1;
    });
  }

  /**
   * Draw a scene's parts, each shown as `shown` says. A part of the arrays drawn already keeps its objects and takes
   * its opacity, its colour and the bar's range anew; the objects of every other are deleted.
   */
  setScene(head: RevolvedHead, arrays: Record<string, NamedArray>, shown: (id: string) => boolean): void {
    const before = this.drawn;
    this.drawn = [];
    this.kept = [];
    const bar = head.bars.field;
    for (const each of before) this.renderer.removeActor(each.actor);
    try {
      for (const part of head.parts) {
        const points = named(arrays, part.points, "float32", 3).values as Float32Array;
        const triangles = named(arrays, part.triangles, "uint32", 3).values as Uint32Array;
        const values = part.values === null ? null : (named(arrays, part.values, "float32", 1).values as Float32Array);
        const built = [part.id, points, triangles, values, bar !== undefined];
        const held = before.findIndex((each) => same(each.built, built));
        const each = held >= 0 ? before.splice(held, 1)[0] : this.part(part, points, triangles, values, bar, built);
        if (held >= 0) this.kept.push(part.id);
        each.part = part;
        if (each.table !== null && bar !== undefined) each.mapper.setScalarRange(...spanOf(bar));
        each.actor.getProperty().setOpacity(part.opacity);
        each.actor.setVisibility(shown(part.id) && part.opacity > 0);
        this.renderer.addActor(each.actor);
        this.drawn.push(each);
      }
    } finally {
      for (const each of before) drop(this.gl, this.renderer, [each.actor], each.made);
    }
  }

  private part(
    part: RevolvedPart,
    points: Float32Array,
    triangles: Uint32Array,
    values: Float32Array | null,
    bar: Bar | undefined,
    built: unknown[],
  ): Drawn {
    const data = vtkPolyData.newInstance();
    data.getPoints().setData(points, 3);
    data.setPolys(cellArray(triangles));
    if (values !== null) {
      data.getPointData().setScalars(vtkDataArray.newInstance({ name: "values", values, numberOfComponents: 1 }));
    }
    // Each point's normal, the mean of its triangles', shades the swept boundary smoothly about the axis.
    const normals = vtkPolyDataNormals.newInstance({ computePointNormals: true, computeCellNormals: false });
    normals.setInputData(data);
    const mapper = vtkMapper.newInstance();
    mapper.setInputConnection(normals.getOutputPort());
    let table: vtkLookupTable | null = null;
    if (values !== null && bar !== undefined) {
      table = vtkLookupTable.newInstance();
      mapper.setLookupTable(table);
      mapper.setUseLookupTableScalarRange(false);
      mapper.setColorModeToMapScalars();
      mapper.setInterpolateScalarsBeforeMapping(true);
    } else {
      mapper.setScalarVisibility(false);
    }
    const actor = vtkActor.newInstance();
    actor.setMapper(mapper);
    const property = actor.getProperty();
    property.setInterpolationToPhong();
    property.setAmbient(0.35);
    property.setDiffuse(0.7);
    property.setSpecular(0.1);
    const made: Deletable[] = [actor, mapper, normals, data];
    if (table !== null) made.push(table);
    return { part, actor, mapper, table, triangles: triangles.length / 3, built, made };
  }

  /** How many objects of vtk.js the parts are drawn by. */
  objects(): number {
    return this.drawn.reduce((total, each) => total + each.made.length, 0);
  }

  /** Colour the drawing by the theme: its background, the bar's table and each plain part's colour. */
  restyle(
    head: RevolvedHead | null,
    arrays: Record<string, NamedArray>,
    theme: "light" | "dark",
    background: Colour,
  ): void {
    this.renderer.setBackground(...background, 1);
    if (head === null) return;
    const bar = head.bars.field;
    for (const each of this.drawn) {
      if (each.table !== null && bar !== undefined) {
        const rows = named(arrays, theme === "dark" ? bar.dark : bar.light, "uint8", 4).values as Uint8Array;
        const painted = [rows, ...background];
        if (each.painted !== undefined && same(each.painted, painted)) continue;
        each.painted = painted;
        each.table.setNanColor([...background, 1]);
        each.table.setTable(vtkDataArray.newInstance({ values: Uint8Array.from(rows), numberOfComponents: 4 }));
        each.table.modified();
      } else {
        each.actor.getProperty().setColor(...colourOf(each.part.colour ?? GREY[theme]));
      }
    }
  }

  show(id: string, shown: boolean): void {
    for (const each of this.drawn) {
      if (each.part.id === id) each.actor.setVisibility(shown && each.part.opacity > 0);
    }
  }

  /** The canvas's size in CSS pixels. */
  resize(width: number, height: number): void {
    this.size = [width, height];
    this.gl.setSize(
      Math.max(1, Math.floor(width * devicePixelRatio)),
      Math.max(1, Math.floor(height * devicePixelRatio)),
    );
  }

  /** Look into the cut-away quarter from a little above, the whole revolution in view. */
  fit(): void {
    const camera = this.renderer.getActiveCamera();
    const bounds = this.renderer.computeVisiblePropBounds();
    const centre = [(bounds[0] + bounds[1]) / 2, (bounds[2] + bounds[3]) / 2, (bounds[4] + bounds[5]) / 2];
    camera.setFocalPoint(centre[0], centre[1], centre[2]);
    camera.setPosition(centre[0] + LOOK_FROM[0], centre[1] + LOOK_FROM[1], centre[2] + LOOK_FROM[2]);
    camera.setViewUp(0, 0, 1);
    camera.setViewAngle(VIEW_ANGLE);
    this.renderer.resetCamera();
  }

  /** Turn the camera about the focal point: `right` degrees about the view's up, `up` degrees over it. */
  turn(right: number, up: number): void {
    const camera = this.renderer.getActiveCamera();
    camera.azimuth(-right);
    camera.elevation(up);
    camera.orthogonalizeViewUp();
    this.renderer.resetCameraClippingRange();
  }

  zoom(factor: number): void {
    this.renderer.getActiveCamera().zoom(factor);
    this.renderer.resetCameraClippingRange();
  }

  camera(): { position: number[]; focal: number[]; up: number[]; angle: number } {
    const camera = this.renderer.getActiveCamera();
    return {
      position: [...camera.getPosition()],
      focal: [...camera.getFocalPoint()],
      up: [...camera.getViewUp()],
      angle: camera.getViewAngle(),
    };
  }

  /** Draw; nothing where the canvas has no area. */
  render(): boolean {
    if (this.size[0] <= 0 || this.size[1] <= 0) return false;
    this.window.render();
    this.frames += 1;
    return true;
  }

  /** Draw now and read the canvas in the same task, before the browser clears it; null where it has no area. */
  read(): string | null {
    return this.render() ? this.canvas.toDataURL("image/png") : null;
  }

  /** Draw once at `scale` times the canvas's CSS size and return the picture as a PNG's data address. */
  async capture(scale: number): Promise<string> {
    const [width, height] = this.size;
    this.gl.setSize(Math.max(1, Math.round(width * scale)), Math.max(1, Math.round(height * scale)));
    try {
      const [image] = this.window.captureImages("image/png");
      if (image === undefined) throw new Error("The revolution's canvas gave no picture.");
      return await image;
    } finally {
      this.resize(width, height);
    }
  }

  dispose(): void {
    for (const each of this.drawn) drop(this.gl, this.renderer, [each.actor], each.made);
    this.drawn = [];
    this.gl.setContainer(null);
    this.window.delete();
    this.renderer.delete();
    this.gl.delete();
  }
}

/** The range a bar's table spans, in its coordinate: its span, one wide where its ends meet. */
function spanOf(bar: Bar): [number, number] {
  const [low, high] = bar.span;
  return [low, high === low ? low + 1 : high];
}

/** A data address's bytes as a blob. */
async function blobOf(address: string): Promise<Blob> {
  return (await fetch(address)).blob();
}

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  rules("revolved", RULES);
  const { body, top, bottom, stale } = frame(element, "revolved");
  const line = readout();
  const bar = document.createElement("div");
  bar.className = "np-revolved-bar";
  bar.dataset.bar = "";
  bar.hidden = true;
  bottom.append(bar, line.element);
  const root = document.createElement("div");
  root.className = "np-revolved";
  root.tabIndex = 0;
  root.setAttribute("role", "application");
  root.setAttribute("aria-roledescription", "revolution");
  root.setAttribute("aria-label", "The field turned about the pore's axis");
  root.setAttribute("aria-keyshortcuts", "ArrowLeft ArrowRight ArrowUp ArrowDown + - 0");
  root.title = "Drag or the arrows turn it, + and − zoom, 0 fits";
  body.style.position = "relative";
  body.append(root);
  const empty = document.createElement("p");
  empty.className = "np-revolved-empty";
  empty.hidden = true;
  body.append(empty);
  const drawing = new Drawing(root);

  let head: RevolvedHead | null = null;
  let arrays: Record<string, NamedArray> = {};
  let frameAsked = 0;
  let fitted = false;
  let disposed = false;
  const theme = (): "light" | "dark" => workbench.state.theme();
  const background = (): Colour =>
    colourOf(getComputedStyle(root).getPropertyValue("--canvas-plot").trim() || "#ffffff");

  const schedule = (): void => {
    if (frameAsked || disposed) return;
    frameAsked = requestAnimationFrame(() => {
      frameAsked = 0;
      if (drawing.render()) workbench.drawn(context.id);
    });
  };

  const place = (): void => {
    const box = root.getBoundingClientRect();
    drawing.resize(box.width, box.height);
  };

  const showBar = (shownHead: RevolvedHead): void => {
    const given = shownHead.bars.field;
    if (given === undefined) {
      bar.hidden = true;
      return;
    }
    const rows = named(arrays, theme() === "dark" ? given.dark : given.light, "uint8", 4).values as Uint8Array;
    const count = rows.length / 4;
    const stops = Array.from({ length: RAMP_STOPS }, (_, k) => {
      const row = Math.min(count - 1, Math.round((k / (RAMP_STOPS - 1)) * (count - 1)));
      return `rgb(${rows[4 * row]}, ${rows[4 * row + 1]}, ${rows[4 * row + 2]})`;
    });
    const title = document.createElement("span");
    title.className = "np-revolved-bar-title";
    // The ends' texts carry the unit.
    title.textContent = shownHead.title;
    const low = document.createElement("span");
    low.dataset.end = "low";
    low.textContent = given.low_text;
    const ramp = document.createElement("span");
    ramp.className = "np-revolved-bar-ramp";
    ramp.setAttribute("aria-hidden", "true");
    ramp.style.background = `linear-gradient(to right, ${stops.join(", ")})`;
    const high = document.createElement("span");
    high.dataset.end = "high";
    high.textContent = given.high_text;
    bar.replaceChildren(title, low, ramp, high);
    bar.hidden = false;
  };

  const draw = (read: Arrays): void => {
    const given = read.head as unknown as RevolvedHead;
    if (!Array.isArray(given.parts))
      throw new Error("The read did not return a revolution's scene: its head has no parts.");
    head = given;
    stale(given.stale);
    arrays = read.arrays;
    drawing.setScene(given, arrays, (id) => given.parts.find((part) => part.id === id)?.shown ?? true);
    drawing.restyle(given, arrays, theme(), background());
    showBar(given);
    const nothing = given.parts.every((part) => !part.shown || part.opacity <= 0);
    empty.textContent = nothing ? "Every part is hidden or clear. Show one in the group's settings." : "";
    empty.hidden = !nothing;
    tools.enable(!nothing);
    line.set(given.notes.join(" "));
    place();
    // The camera stays where the user turned it as the scene is read again; the first scene is fitted.
    if (!fitted && !nothing) {
      drawing.fit();
      fitted = true;
    } else {
      drawing.renderer.resetCameraClippingRange();
    }
    schedule();
  };

  const source = new Source<"arrays">(workbench, context, "arrays", draw);

  const act = (key: string): boolean => {
    switch (key) {
      case "ArrowLeft":
        drawing.turn(-TURN_DEG, 0);
        break;
      case "ArrowRight":
        drawing.turn(TURN_DEG, 0);
        break;
      case "ArrowUp":
        drawing.turn(0, TURN_DEG);
        break;
      case "ArrowDown":
        drawing.turn(0, -TURN_DEG);
        break;
      case "+":
      case "=":
        drawing.zoom(ZOOM);
        break;
      case "-":
      case "−":
        drawing.zoom(1 / ZOOM);
        break;
      case "0":
        drawing.fit();
        break;
      default:
        return false;
    }
    schedule();
    return true;
  };

  let saving = false;
  const savePicture = async (): Promise<void> => {
    if (saving || head === null) return;
    saving = true;
    try {
      const address = await drawing.capture(2);
      saveFile(await blobOf(address), fileName(head.title || "revolution", "png"));
      line.set("The picture is saved.");
    } catch (error) {
      line.set(`The picture was not saved: ${reasonOf(error)}`);
    } finally {
      saving = false;
      schedule();
    }
  };

  const listed: StripTool[] = [
    { id: "turn-left", icon: "turn-left", label: "Turn left", keys: "←", run: () => act("ArrowLeft") },
    { id: "turn-right", icon: "turn-right", label: "Turn right", keys: "→", run: () => act("ArrowRight") },
    { id: "turn-up", icon: "turn-up", label: "Turn up", keys: "↑", run: () => act("ArrowUp") },
    { id: "turn-down", icon: "turn-down", label: "Turn down", keys: "↓", run: () => act("ArrowDown") },
    { id: "zoom-in", icon: "zoom-in", label: "Zoom in", keys: "+", run: () => act("+") },
    { id: "zoom-out", icon: "zoom-out", label: "Zoom out", keys: "−", run: () => act("-") },
    { id: "fit", icon: "fit", label: "Fit", keys: "0", run: () => act("0") },
    {
      id: "save-png",
      icon: "save-png",
      label: "Save PNG",
      hint: "a picture of the revolution at twice its size",
      separator: true,
      run: () => void savePicture(),
    },
  ];
  const tools = strip("Revolution tools", listed);
  top.append(tools.element);

  const onKey = (event: KeyboardEvent): void => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (act(event.key)) event.preventDefault();
  };
  root.addEventListener("keydown", onKey);

  // A drag turns it: across about the view's up, along over it.
  let dragFrom: [number, number] | null = null;
  const onDown = (event: PointerEvent): void => {
    if (event.button !== 0) return;
    dragFrom = [event.clientX, event.clientY];
    root.dataset.dragging = "";
    root.setPointerCapture(event.pointerId);
    root.focus({ preventScroll: true });
  };
  const onMove = (event: PointerEvent): void => {
    if (dragFrom === null) return;
    const [x, y] = dragFrom;
    dragFrom = [event.clientX, event.clientY];
    drawing.turn((event.clientX - x) * DRAG_DEG_PER_PX, (event.clientY - y) * DRAG_DEG_PER_PX);
    schedule();
  };
  const onUp = (event: PointerEvent): void => {
    if (dragFrom === null) return;
    dragFrom = null;
    delete root.dataset.dragging;
    if (root.hasPointerCapture(event.pointerId)) root.releasePointerCapture(event.pointerId);
  };
  root.addEventListener("pointerdown", onDown);
  root.addEventListener("pointermove", onMove);
  root.addEventListener("pointerup", onUp);
  root.addEventListener("pointercancel", onUp);

  const stopTheme = workbench.state.on("theme", () => {
    drawing.restyle(head, arrays, theme(), background());
    if (head !== null) showBar(head);
    schedule();
  });
  const observer = new ResizeObserver(() => {
    place();
    schedule();
  });
  observer.observe(root);

  await source.read();

  return {
    resize() {
      place();
      schedule();
    },
    drawings() {
      const image = drawing.read();
      return image === null ? [] : [{ canvas: drawing.canvas, image }];
    },
    measures: { objects: () => drawing.objects(), kept: () => drawing.kept },
    probe() {
      return {
        parts: drawing.drawn.map((each) => ({
          id: each.part.id,
          title: each.part.title,
          mapped: each.part.values !== null,
          colour: each.part.colour,
          opacity: each.actor.getProperty().getOpacity(),
          shown: each.actor.getVisibility(),
          triangles: each.triangles,
          colours: each.table === null ? [...each.actor.getProperty().getColor()] : null,
        })),
        range: head?.bars.field ? [head.bars.field.low, head.bars.field.high] : null,
        camera: drawing.camera(),
        theme: theme(),
        readout: line.element.textContent,
        pixels: [drawing.canvas.width, drawing.canvas.height],
        frames: drawing.frames,
        contextLost: drawing.contextLost,
      };
    },
    dispose() {
      disposed = true;
      if (frameAsked) cancelAnimationFrame(frameAsked);
      observer.disconnect();
      stopTheme();
      root.removeEventListener("keydown", onKey);
      root.removeEventListener("pointerdown", onDown);
      root.removeEventListener("pointermove", onMove);
      root.removeEventListener("pointerup", onUp);
      root.removeEventListener("pointercancel", onUp);
      source.dispose();
      drawing.dispose();
    },
  };
}
