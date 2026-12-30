// The molecule's camera: how far a press moves it, the vectors a move is computed with, and a document's
// own camera, with the document's file names swapped for its blobs' addresses. Arrows turn the molecule 10°, Shift and the arrows pan, + and - zoom.

import type { CameraSnapshot, Vec3 } from "./molstar";

export const TURN_RAD = (10 * Math.PI) / 180;
export const PAN = 0.1;
export const ZOOM = 0.8;
export const MOVE_MS = 0;

/** The side of a plane an atom must stand on, beyond this, to count as in front of the cut, in Å. */
export const FRONT_A = 1.0;
/** The grid of the canvas's points `front` picks at, a side: fine enough to find a cut molecule's sparse atoms. */
export const FRONT_GRID = 33;

/** A camera in figures to a millionth of an ångström: two views whose cameras say the same stand alike. */
export const cameraKey = (camera: CameraSnapshot): string =>
  [...Array.from(camera.position), ...Array.from(camera.target), ...Array.from(camera.up)]
    .map((value) => value.toFixed(6))
    .join(",");

export const vec = (value: ArrayLike<number>): Vec3 => [value[0], value[1], value[2]];
export const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const add = (a: Vec3, b: Vec3): Vec3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const scale = (a: Vec3, s: number): Vec3 => [a[0] * s, a[1] * s, a[2] * s];
export const dot = (a: Vec3, b: Vec3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: Vec3, b: Vec3): Vec3 => [
  a[1] * b[2] - a[2] * b[1],
  a[2] * b[0] - a[0] * b[2],
  a[0] * b[1] - a[1] * b[0],
];
export const unit = (a: Vec3): Vec3 => scale(a, 1 / (Math.hypot(...a) || 1));

/** `a` turned by `angle` about the unit axis `axis` (Rodrigues). */
export function turned(a: Vec3, axis: Vec3, angle: number): Vec3 {
  const cos = Math.cos(angle);
  const sin = Math.sin(angle);
  return add(add(scale(a, cos), scale(cross(axis, a), sin)), scale(axis, dot(axis, a) * (1 - cos)));
}

/** The document with each string the scene's `files` names swapped for its blob's address. */
export function swapped(document: unknown, addresses: Map<string, string>): unknown {
  if (typeof document === "string") return addresses.get(document) ?? document;
  if (Array.isArray(document)) return document.map((each) => swapped(each, addresses));
  if (document && typeof document === "object") {
    return Object.fromEntries(Object.entries(document).map(([key, value]) => [key, swapped(value, addresses)]));
  }
  return document;
}

/** The document's own camera, its first `camera` node's parameters, or null where it names none. */
export function cameraOf(document: unknown): unknown {
  if (Array.isArray(document)) {
    for (const each of document) {
      const found = cameraOf(each);
      if (found !== null) return found;
    }
    return null;
  }
  if (!document || typeof document !== "object") return null;
  const node = document as { kind?: unknown; params?: unknown; children?: unknown; root?: unknown };
  if (node.kind === "camera") return node.params ?? null;
  return cameraOf(node.children ?? node.root ?? null);
}
