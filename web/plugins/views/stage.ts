// The vtk.js canvas a map and a revolution draw on, and what a drawing gives back. An object of vtk.js holds no
// graphics memory itself: the OpenGL window's node for the actor that draws it does, until the next render finds the
// actor gone. A view that is hidden renders nothing, so what is dropped here gives its buffers and textures back at
// once, before its objects are deleted.
//
// A drawing rests while its view is hidden and others need the graphics memory (WB-146): its context, its canvas and
// its objects go, and it holds the newest of what it is given until it is woken, when it draws that on a new canvas.
// A drawing whose context the browser took does the same.

import type vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import vtkCamera from "@kitware/vtk.js/Rendering/Core/Camera";
import vtkRenderer from "@kitware/vtk.js/Rendering/Core/Renderer";
import vtkRenderWindow from "@kitware/vtk.js/Rendering/Core/RenderWindow";
import vtkOpenGLRenderWindow from "@kitware/vtk.js/Rendering/OpenGL/RenderWindow";

/** An object of vtk.js, as far as a drawing deletes it. */
export interface Deletable {
  delete(): void;
}

/** Whether two lists hold the same objects and values, in the same order. */
export function same(one: readonly unknown[], other: readonly unknown[]): boolean {
  return one.length === other.length && one.every((each, k) => Object.is(each, other[k]));
}

/** A canvas and the vtk.js window that draws on it. */
export class Stage {
  readonly renderer = vtkRenderer.newInstance();
  readonly canvas: HTMLCanvasElement;
  private readonly window = vtkRenderWindow.newInstance();
  private readonly gl = vtkOpenGLRenderWindow.newInstance();
  // vtk.js makes the context at the first render, or as it is first asked for.
  private opened = false;

  constructor(container: HTMLElement, camera: vtkCamera) {
    this.renderer.setActiveCamera(camera);
    this.window.addRenderer(this.renderer);
    this.window.addView(this.gl);
    this.gl.setContainer(container);
    const canvas = this.gl.getCanvas();
    if (canvas === null) throw new Error("vtk.js made no canvas to draw on.");
    this.canvas = canvas;
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.display = "block";
  }

  /** The canvas's size in its own pixels. */
  size(width: number, height: number): void {
    this.gl.setSize(Math.max(1, width), Math.max(1, height));
  }

  render(): void {
    this.opened = true;
    this.window.render();
  }

  /**
   * Draw and read the canvas as a PNG's data address, in one task: vtk.js's own capture answers after a later one, and
   * never where the window is deleted between them.
   */
  picture(): string {
    if (this.lost) throw new Error("The browser took this view's graphics memory. Save the picture again.");
    this.render();
    return this.canvas.toDataURL("image/png");
  }

  /** Whether the browser took the context, which it says in an event only after. */
  get lost(): boolean {
    return this.opened && this.canvas.getContext("webgl2")?.isContextLost() === true;
  }

  /** The canvas's context, made as it is first asked for; an error where the browser gives none. */
  context(): WebGL2RenderingContext {
    this.opened = true;
    try {
      return this.gl.get3DContext() as WebGL2RenderingContext;
    } catch {
      throw new Error("The browser gave this view no graphics memory. Close another view, then show this one again.");
    }
  }

  /** The cells a side of a texture holds on this card. */
  largest(): number {
    const gl = this.context();
    // A context the browser took says nothing; WebGL 2 promises this many.
    return (gl.getParameter(gl.MAX_TEXTURE_SIZE) as number | null) || 2048;
  }

  /** Take actors out of the drawing, give their graphics memory back, and delete every object they were made of. */
  drop(actors: Iterable<vtkActor>, made: Iterable<Deletable>): void {
    const nodes = this.gl.getViewNodeFor(this.renderer);
    for (const actor of actors) {
      this.renderer.removeActor(actor);
      const node = nodes?.getViewNodeFor(actor);
      if (node) nodes?.removeNode(node);
    }
    for (const each of made) each.delete();
  }

  /** Give the context back to the browser, and delete the canvas and the window. */
  release(): void {
    this.gl.setContainer(null);
    this.window.delete();
    this.renderer.delete();
    this.gl.delete();
    // A canvas let go keeps its context until it is collected, which counts among the few a page may hold.
    if (this.opened) this.canvas.getContext("webgl2")?.getExtension("WEBGL_lose_context")?.loseContext();
  }
}

/** The least time between two contexts made for one drawing as the browser takes them, in ms. */
const AGAIN_MS = 2000;

/** What a drawing asks of its view: a frame, once it is drawn anew, and to say why it could not be, or null once it is. */
export interface Asked {
  redraw(): void;
  failed(error: unknown): void;
}

/** A drawing on a canvas of its own, which rests and wakes. */
export abstract class Staged {
  frames = 0;
  /** How often the browser took the context: a drawing that rests gives its own. */
  contextLost = 0;
  /** How many canvases were made: one, and one more each time the drawing woke. */
  canvases = 0;
  /** The camera, which holds no graphics memory and stays while the drawing rests. */
  protected readonly camera = vtkCamera.newInstance();
  /** The canvas's size in CSS pixels. */
  protected size: [number, number] = [0, 0];
  /** Null while the drawing rests. */
  protected stage: Stage | null;
  private disposed = false;
  /** Whether the last wake failed. */
  private failing = false;
  /** When the last context was made in place of one the browser took. */
  private againAt = Number.NEGATIVE_INFINITY;
  private waking: ReturnType<typeof setTimeout> | undefined;

  constructor(
    private readonly container: HTMLElement,
    private readonly asked: Asked,
  ) {
    this.stage = this.open();
    // Heard before vtk.js, which would ask the browser for the context back: a new canvas is drawn on instead.
    container.addEventListener("webglcontextlost", this.lost, true);
  }

  /** Draw what is held on a new stage. */
  protected abstract build(): void;
  /** Delete every object drawn. */
  protected abstract clear(): void;

  /** The canvas; null while the drawing rests. */
  get canvas(): HTMLCanvasElement | null {
    return this.stage?.canvas ?? null;
  }

  /** The canvas's size in its own pixels; none while the drawing rests. */
  get pixels(): [number, number] {
    return [this.canvas?.width ?? 0, this.canvas?.height ?? 0];
  }

  /** Give up the context, the canvas and every object drawn; what the drawing is given is held until it wakes. */
  rest(): void {
    clearTimeout(this.waking);
    if (this.stage === null) return;
    this.clear();
    this.stage.release();
    this.stage = null;
  }

  /** Draw what is held on a new canvas; nothing where the drawing is awake. One that fails rests, to be woken again. */
  wake(): void {
    clearTimeout(this.waking);
    if (this.stage !== null || this.disposed) return;
    try {
      this.stage = this.open();
      // Asked for now, so that a browser that gives none is heard here and not at the next frame.
      this.stage.context();
      this.resize(...this.size);
      this.build();
    } catch (error) {
      this.rest();
      this.failing = true;
      this.asked.failed(error);
      return;
    }
    if (this.failing) this.asked.failed(null);
    this.failing = false;
    this.asked.redraw();
  }

  /** Wake a shown drawing whose last wake failed: it is given a new scene, and nothing else would show it. */
  protected retry(): void {
    if (this.failing && this.shown()) this.wake();
  }

  private shown(): boolean {
    return this.container.clientWidth > 0 && this.container.clientHeight > 0;
  }

  /** The canvas's size in CSS pixels. */
  resize(width: number, height: number): void {
    this.size = [width, height];
    this.stage?.size(Math.floor(width * devicePixelRatio), Math.floor(height * devicePixelRatio));
  }

  /** Draw; nothing where the canvas has no area, the drawing rests or its context is gone, on which vtk.js fails. */
  render(): boolean {
    if (this.stage === null || this.size[0] <= 0 || this.size[1] <= 0 || this.stage.lost) return false;
    this.stage.render();
    this.frames += 1;
    return true;
  }

  /** Draw now and read the canvas in the same task, before the browser clears it; none where it has no area. */
  read(): { canvas: HTMLCanvasElement; image: string }[] {
    const { canvas } = this;
    return canvas !== null && this.render() ? [{ canvas, image: canvas.toDataURL("image/png") }] : [];
  }

  /**
   * Draw once at `scale` times the canvas's CSS size and return the picture as a PNG's data address, the canvas
   * given back its size after.
   */
  capture(scale: number): string {
    if (this.stage === null) throw new Error("This view is hidden. Show it, then save the picture again.");
    const [width, height] = this.size;
    this.stage.size(Math.round(width * scale), Math.round(height * scale));
    try {
      return this.stage.picture();
    } finally {
      this.resize(width, height);
    }
  }

  dispose(): void {
    this.disposed = true;
    this.container.removeEventListener("webglcontextlost", this.lost, true);
    this.rest();
    this.camera.delete();
  }

  private open(): Stage {
    this.canvases += 1;
    return new Stage(this.container, this.camera);
  }

  // The browser took the context: a shown drawing is drawn again, at once but where its last one was made just now, as a
  // page that shows more views than the browser allows would take each context from the next for ever; a hidden one waits
  // to be shown.
  private readonly lost = (event: Event): void => {
    if (event.target !== this.stage?.canvas) return;
    event.stopImmediatePropagation();
    this.contextLost += 1;
    this.rest();
    if (!this.shown()) return;
    const wait = Math.max(0, this.againAt + AGAIN_MS - performance.now());
    this.waking = setTimeout(() => {
      if (!this.shown()) return;
      this.wake();
      this.againAt = performance.now();
    }, wait);
  };
}
