// The pointer and the wheel on a new route's plot element, as a new range (WP8.02's D6): a drag pans
// from its first move, with no threshold; a wheel step zooms about the pointer by the keys' factor,
// 0.8 in or its inverse out, whatever the step's size. The keys and the commands stay MapView's.

import type { Box } from "./furniture";
import type { Range } from "./routes";

const ZOOM = 0.8;

export class Gestures {
  private dragging: { id: number; x: number; y: number } | null = null;
  private readonly listeners: [string, (event: any) => void][];

  /** `view` gives the range of the last frame and its box; `move` is handed each new range. */
  constructor(
    private readonly element: HTMLElement,
    private readonly view: () => { range: Range; box: Box },
    private readonly move: (range: Range) => void,
  ) {
    this.listeners = [
      ["pointerdown", (e: PointerEvent) => this.down(e)],
      ["pointermove", (e: PointerEvent) => this.drag(e)],
      ["pointerup", (e: PointerEvent) => this.up(e)],
      ["pointercancel", (e: PointerEvent) => this.up(e)],
      ["wheel", (e: WheelEvent) => this.wheel(e)],
    ];
    for (const [name, listener] of this.listeners) element.addEventListener(name, listener, { passive: false });
    element.style.touchAction = "none";
  }

  private down(event: PointerEvent): void {
    if (event.button !== 0) return;
    this.dragging = { id: event.pointerId, x: event.clientX, y: event.clientY };
    this.element.setPointerCapture?.(event.pointerId);
  }

  private drag(event: PointerEvent): void {
    const at = this.dragging;
    if (!at || event.pointerId !== at.id) return;
    const dx = event.clientX - at.x, dy = event.clientY - at.y;
    if (dx === 0 && dy === 0) return;
    this.dragging = { id: at.id, x: event.clientX, y: event.clientY };
    const { range, box } = this.view(), sr = dx / box.scale, sz = dy / box.scale;
    this.move({ r: [range.r[0] - sr, range.r[1] - sr], z: [range.z[0] + sz, range.z[1] + sz] });
    event.preventDefault();
  }

  private up(event: PointerEvent): void {
    if (this.dragging?.id !== event.pointerId) return;
    this.dragging = null;
    if (this.element.hasPointerCapture?.(event.pointerId)) this.element.releasePointerCapture(event.pointerId);
  }

  private wheel(event: WheelEvent): void {
    if (event.deltaY === 0) return;
    event.preventDefault();
    const { range, box } = this.view(), factor = event.deltaY < 0 ? ZOOM : 1 / ZOOM;
    const rect = this.element.getBoundingClientRect();
    const px = Math.min(Math.max(event.clientX - rect.left, box.left), box.left + box.width);
    const py = Math.min(Math.max(event.clientY - rect.top, box.top), box.top + box.height);
    const r = range.r[0] + (px - box.left) / box.scale, z = range.z[1] - (py - box.top) / box.scale;
    this.move({
      r: [r + (range.r[0] - r) * factor, r + (range.r[1] - r) * factor],
      z: [z + (range.z[0] - z) * factor, z + (range.z[1] - z) * factor],
    });
  }

  dispose(): void {
    for (const [name, listener] of this.listeners) this.element.removeEventListener(name, listener);
    this.element.style.touchAction = "";
  }
}
