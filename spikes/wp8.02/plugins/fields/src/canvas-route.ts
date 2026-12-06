// The `canvas` route (WP8.02's D2, D4): a 2D context, no WebGL. A crisp bitmap of the layers over
// three times the range shown each way is drawn in a worker, or on the main thread where no worker
// starts; a step of a drag, a wheel or a key draws that bitmap moved and scaled, one drawImage, then
// the furniture, and the crisp bitmap is asked for again 120 ms after the steps rest. An answer older
// than the last request is dropped. `draw` resolves on its first bitmap, and fails where the raster does.

import { table } from "./colours";
import { Furniture, tokens } from "./furniture";
import { Gestures } from "./gestures";
import { Raster, type RasterAnswer, type RasterData, type RasterRequest } from "./raster.worker";
import RasterWorker from "./raster.worker?worker&inline";
import type { MapRenderer } from "./renderer";
import type { MapLook, Marks, Prepared, Range } from "./routes";

const REST_MS = 120;
/** A side of the crisp bitmap at most, in device px: past a browser's canvas limit it would fail to draw. */
const MAX_SIDE = 8192;

export class CanvasRenderer implements MapRenderer {
  private readonly furniture: Furniture;
  private readonly canvas = document.createElement("canvas");
  private readonly gestures: Gestures;
  private worker: Worker | null = null;
  private local: Raster | null = null;
  private data: RasterData | null = null;
  private sent: Prepared | null = null;
  private look: MapLook | null = null;
  private marks: Marks = { cutZ: NaN, probes: [], crosshair: null };
  private cache: { bitmap: ImageBitmap; r: [number, number]; z: [number, number] } | null = null;
  private shown: Range = { r: [NaN, NaN], z: [NaN, NaN] };
  private asked = 0;
  private last: RasterRequest | null = null;
  private waiting: { id: number; resolve: () => void; reject: (error: unknown) => void }[] = [];
  private timer = 0;
  private disposed = false;
  /** The last crisp bitmap's time to draw, in ms, for the report (D4). */
  crispMs = NaN;

  constructor(element: HTMLElement) {
    this.furniture = new Furniture(element);
    this.canvas.setAttribute("aria-hidden", "true");
    this.furniture.surface.append(this.canvas);
    this.gestures = new Gestures(element, () => ({ range: this.shown, box: this.furniture.box }), (range) => this.step(range));
    try {
      this.worker = new RasterWorker();
      this.worker.onmessage = (event: MessageEvent<RasterAnswer>) => this.answer(event.data);
      this.worker.onerror = (event) => {
        event.preventDefault();
        this.toMainThread();
      };
    } catch {
      this.toMainThread();
    }
  }

  /** Where no worker starts, or it fails: the same raster on the main thread, the last request again. */
  private toMainThread(): void {
    this.worker?.terminate();
    this.worker = null;
    this.local = new Raster();
    if (this.data) this.local.take(this.data);
    if (this.last) this.post(this.last);
  }

  private post(message: RasterData | RasterRequest): void {
    if (message.kind === "draw") this.last = message;
    else this.data = message;
    if (this.worker) this.worker.postMessage(message);
    else if (message.kind === "data") this.local!.take(message);
    else {
      const raster = this.local!;
      window.setTimeout(() => {
        if (this.last !== message) return;
        try {
          this.answer(raster.draw(message));
        } catch (error) {
          this.fail(message.id, error);
        }
      }, 0);
    }
  }

  async draw(p: Prepared, look: MapLook, range: Range, marks: Marks): Promise<void> {
    if (this.sent !== p) {
      this.sent = p;
      const { mesh } = p.data;
      this.post({ kind: "data", vertices: mesh.vertices, triangles: mesh.triangles, values: mesh.values, min: p.min, max: p.max, edges: p.edges, isolines: p.isolines, outline: p.outline });
    }
    this.look = look;
    this.marks = marks;
    this.furniture.look(look, p.min, p.max);
    this.furniture.mark(marks);
    this.paint(range);
    await this.request();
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
    if (!Number.isFinite(this.shown.r[0])) return;
    this.paint(this.shown);
    this.later();
  }

  /** One step of a gesture or a key: the cached bitmap moved and scaled; the crisp one once they rest. */
  private step(range: Range): void {
    this.paint(range);
    this.later();
  }

  private later(): void {
    window.clearTimeout(this.timer);
    this.timer = window.setTimeout(() => this.request().catch((error) => console.error("canvas: the crisp bitmap failed", error)), REST_MS);
  }

  /** Ask for the crisp bitmap of the range shown; resolves once a bitmap at least this new is shown. */
  private request(): Promise<void> {
    window.clearTimeout(this.timer);
    const look = this.look, box = this.furniture.box, dpr = window.devicePixelRatio || 1;
    if (!look || !(box.width > 0 && box.height > 0)) return Promise.resolve();
    const { r, z } = this.shown, rs = r[1] - r[0], zs = z[1] - z[0], t = tokens();
    const px = dpr * Math.min(1, MAX_SIDE / (3 * box.width * dpr), MAX_SIDE / (3 * box.height * dpr));
    const id = ++this.asked;
    const done = new Promise<void>((resolve, reject) => this.waiting.push({ id, resolve, reject }));
    this.post({
      kind: "draw", id, r: [r[0] - rs, r[1] + rs], z: [z[0] - zs, z[1] + zs],
      width: Math.round(3 * box.width * px), height: Math.round(3 * box.height * px), dpr: px,
      layers: [...look.layers], table: table(look.scale), colours: { mesh: t.muted, contours: t.ink, outline: t.ink },
    });
    return done;
  }

  private answer(a: RasterAnswer): void {
    if (this.disposed || a.id < this.asked) {
      a.bitmap.close();
      return;
    }
    this.cache?.bitmap.close();
    this.cache = { bitmap: a.bitmap, r: a.r, z: a.z };
    this.crispMs = a.ms;
    this.paint(this.shown);
    const ready = this.waiting.filter((w) => w.id <= a.id);
    this.waiting = this.waiting.filter((w) => w.id > a.id);
    ready.forEach((w) => w.resolve());
  }

  /** A bitmap the raster could not draw: the draws waiting on it fail, so the map's queue goes on. */
  private fail(id: number, error: unknown): void {
    const failed = this.waiting.filter((w) => w.id <= id);
    this.waiting = this.waiting.filter((w) => w.id > id);
    failed.forEach((w) => w.reject(error));
  }

  /** Show the range: the box fitted to it, the cached bitmap drawn at it, the furniture over it. */
  private paint(range: Range): void {
    const box = this.furniture.fit(range), dpr = window.devicePixelRatio || 1;
    const w = Math.max(1, Math.round(box.width * dpr)), h = Math.max(1, Math.round(box.height * dpr));
    if (this.canvas.width !== w || this.canvas.height !== h) Object.assign(this.canvas, { width: w, height: h });
    const ctx = this.canvas.getContext("2d")!;
    ctx.clearRect(0, 0, w, h);
    if (this.cache) {
      const [r0, r1] = range.r, [, z1] = range.z, sx = w / (r1 - r0), sz = h / (range.z[1] - range.z[0]);
      const { bitmap, r, z } = this.cache;
      ctx.drawImage(bitmap, (r[0] - r0) * sx, (z1 - z[1]) * sz, (r[1] - r[0]) * sx, (z[1] - z[0]) * sz);
    }
    this.furniture.paint(range);
    this.shown = { r: [...range.r], z: [...range.z] };
  }

  dispose(): void {
    this.disposed = true;
    this.last = null;
    window.clearTimeout(this.timer);
    this.gestures.dispose();
    this.worker?.terminate();
    this.cache?.bitmap.close();
    this.cache = null;
    this.waiting.forEach((w) => w.resolve());
    this.waiting = [];
    this.furniture.dispose();
  }
}
