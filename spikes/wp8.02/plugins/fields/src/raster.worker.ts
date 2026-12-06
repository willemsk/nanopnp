// The canvas route's crisp bitmap (WP8.02's D2, D4): the corner triangles rastered by their bounding
// boxes, the value interpolated linearly inside each by its barycentric weights and then read through
// the scale's table, one triangle a cell; then the mesh's edges, the isolines and the outline stroked
// over it. It runs in a worker, or on the main thread where no worker starts (`Raster`). It computes
// geometry and colour alone; every value a reader is shown is the server's (D5).

/** The mesh and the lines, sent once. */
export interface RasterData {
  kind: "data";
  vertices: Float32Array;
  triangles: Uint32Array;
  values: Float32Array;
  min: number;
  max: number;
  edges: { x: Float32Array; y: Float32Array };
  isolines: { x: Float32Array; y: Float32Array };
  outline: { x: Float32Array; y: Float32Array };
}

/** One bitmap: the range it covers, its size in device pixels, the layers and their colours. */
export interface RasterRequest {
  kind: "draw";
  id: number;
  r: [number, number];
  z: [number, number];
  width: number;
  height: number;
  dpr: number;
  layers: string[];
  table: Uint8ClampedArray;
  colours: { mesh: string; contours: string; outline: string };
}

export interface RasterAnswer { id: number; bitmap: ImageBitmap; r: [number, number]; z: [number, number]; ms: number }

type Lines = { x: Float32Array; y: Float32Array };

export class Raster {
  private data: RasterData | null = null;

  take(data: RasterData): void {
    this.data = data;
  }

  draw(q: RasterRequest): RasterAnswer {
    const start = performance.now();
    const canvas = new OffscreenCanvas(Math.max(1, q.width), Math.max(1, q.height));
    const ctx = canvas.getContext("2d")!;
    const d = this.data;
    if (d && q.layers.includes("surface")) ctx.putImageData(this.surface(d, q), 0, 0);
    if (d) {
      const stroke = (lines: Lines, colour: string, width: number, alpha: number) => this.stroke(ctx, q, lines, colour, width * q.dpr, alpha);
      if (q.layers.includes("mesh")) stroke(d.edges, q.colours.mesh, 0.5, 0.35);
      if (q.layers.includes("contours")) stroke(d.isolines, q.colours.contours, 0.8, 1);
      if (q.layers.includes("outline")) stroke(d.outline, q.colours.outline, 2, 1);
    }
    return { id: q.id, bitmap: canvas.transferToImageBitmap(), r: q.r, z: q.z, ms: performance.now() - start };
  }

  /** Each triangle by its bounding box: at each pixel centre inside it, the value of its linear
   *  interpolant through the colour table. A triangle wholly outside the request is skipped. */
  private surface(d: RasterData, q: RasterRequest): ImageData {
    const W = Math.max(1, q.width), H = Math.max(1, q.height), image = new ImageData(W, H);
    const pixels = new Uint32Array(image.data.buffer), colours = new Uint32Array(q.table.buffer.slice(q.table.byteOffset, q.table.byteOffset + 1024));
    const { vertices: v, triangles: t, values: f, min, max } = d;
    const sx = W / (q.r[1] - q.r[0]), sz = H / (q.z[1] - q.z[0]), r0 = q.r[0], z1 = q.z[1];
    const k255 = max > min ? 255 / (max - min) : 0;
    for (let k = 0; k < t.length; k += 3) {
      const a = t[k], b = t[k + 1], c = t[k + 2];
      const ax = (v[2 * a] - r0) * sx, ay = (z1 - v[2 * a + 1]) * sz;
      const bx = (v[2 * b] - r0) * sx, by = (z1 - v[2 * b + 1]) * sz;
      const cx = (v[2 * c] - r0) * sx, cy = (z1 - v[2 * c + 1]) * sz;
      const x0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), x1 = Math.min(W - 1, Math.floor(Math.max(ax, bx, cx) - 0.5));
      const y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), y1 = Math.min(H - 1, Math.floor(Math.max(ay, by, cy) - 0.5));
      if (x0 > x1 || y0 > y1) continue;
      const area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
      if (area === 0) continue;
      const inv = 1 / area, eps = -1e-7;
      // The weights of a, b and c at the pixel centre (x0 + 0.5, y + 0.5), and their steps in x.
      const da = -(cy - by) * inv, db = -(ay - cy) * inv, dc = -(by - ay) * inv;
      const fa = (f[a] - min) * k255, fb = (f[b] - min) * k255, fc = (f[c] - min) * k255;
      for (let y = y0; y <= y1; y++) {
        const px = x0 + 0.5, py = y + 0.5;
        let wa = ((cx - bx) * (py - by) - (cy - by) * (px - bx)) * inv;
        let wb = ((ax - cx) * (py - cy) - (ay - cy) * (px - cx)) * inv;
        let wc = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) * inv;
        let row = y * W + x0;
        for (let x = x0; x <= x1; x++, row++, wa += da, wb += db, wc += dc) {
          if (wa < eps || wb < eps || wc < eps) continue;
          const i = Math.round(wa * fa + wb * fb + wc * fc);
          pixels[row] = colours[i < 0 ? 0 : i > 255 ? 255 : i];
        }
      }
    }
    return image;
  }

  private stroke(ctx: OffscreenCanvasRenderingContext2D, q: RasterRequest, lines: Lines, colour: string, width: number, alpha: number): void {
    const { x, y } = lines, [r0, r1] = q.r, [z0, z1] = q.z;
    const sx = q.width / (r1 - r0), sz = q.height / (z1 - z0);
    ctx.beginPath();
    for (let k = 0; k + 1 < x.length; k++) {
      const a = x[k], b = x[k + 1], c = y[k], d = y[k + 1];
      if (Number.isNaN(a) || Number.isNaN(b)) continue;
      if ((a < r0 && b < r0) || (a > r1 && b > r1) || (c < z0 && d < z0) || (c > z1 && d > z1)) continue;
      ctx.moveTo((a - r0) * sx, (z1 - c) * sz);
      ctx.lineTo((b - r0) * sx, (z1 - d) * sz);
    }
    Object.assign(ctx, { strokeStyle: colour, lineWidth: width, globalAlpha: alpha });
    ctx.stroke();
    ctx.globalAlpha = 1;
  }
}

// In a worker: take the data, answer each request with its bitmap, transferred.
declare const WorkerGlobalScope: { new (): unknown } | undefined;
if (typeof WorkerGlobalScope !== "undefined" && self instanceof WorkerGlobalScope) {
  const raster = new Raster();
  self.onmessage = (event: MessageEvent<RasterData | RasterRequest>) => {
    const message = event.data;
    if (message.kind === "data") raster.take(message);
    else {
      const answer = raster.draw(message);
      (self as unknown as { postMessage(m: unknown, t: Transferable[]): void }).postMessage(answer, [answer.bitmap]);
    }
  };
}
