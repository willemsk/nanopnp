// A map's scene as the page holds it: the head the server sent and its arrays by name, each checked
// for the dtype and shape `scenes.d.ts` declares, so that a drawing never reads a wrong array.

import type { Bar, Layer, MapHead } from "../../../src/scenes";
import type { Arrays, NamedArray } from "../../../src/workbench-api";

export type { Bar, Layer, MapHead };

/** A map's scene: its head, and its arrays as the drawing reads them. */
export interface MapScene {
  head: MapHead;
  /** Points `[n, 2]`, float32 (r, z) in nm. */
  points(name: string): Float32Array;
  /** Triangles `[m, 3]`, uint32 point indices. */
  triangles(name: string): Uint32Array;
  /** Values, float32 in the display unit, NaN drawn clear. */
  values(name: string): Float32Array;
  /** Indices of triangles, uint32. */
  indices(name: string): Uint32Array;
  /** A colour table `[n, 4]`, uint8 RGBA. */
  table(name: string): Uint8Array;
}

function named(arrays: Record<string, NamedArray>, name: string, dtype: NamedArray["dtype"]): NamedArray {
  const found = arrays[name];
  if (found === undefined) throw new Error(`The map's scene names an array it does not hold: ${name}.`);
  if (found.dtype !== dtype) throw new Error(`The map's array ${name} is ${found.dtype}, not ${dtype}.`);
  return found;
}

function columns(found: NamedArray, name: string, width: number): void {
  const last = found.shape[found.shape.length - 1];
  if (found.values.length % width !== 0 || (found.shape.length > 1 && last !== width)) {
    throw new Error(`The map's array ${name} is not of ${width} columns: its shape is [${found.shape.join(", ")}].`);
  }
}

/** Read a map's scene from a binary read, refusing one whose head names arrays it lacks. */
export function sceneOf(read: Arrays): MapScene {
  const head = read.head as unknown as MapHead;
  if (!Array.isArray(head.layers) || !Array.isArray(head.window_nm)) {
    throw new Error("The read did not return a map's scene: its head has no layers or window.");
  }
  const { arrays } = read;
  return {
    head,
    points(name) {
      const found = named(arrays, name, "float32");
      columns(found, name, 2);
      return found.values as Float32Array;
    },
    triangles(name) {
      const found = named(arrays, name, "uint32");
      columns(found, name, 3);
      return found.values as Uint32Array;
    },
    values(name) {
      return named(arrays, name, "float32").values as Float32Array;
    },
    indices(name) {
      return named(arrays, name, "uint32").values as Uint32Array;
    },
    table(name) {
      const found = named(arrays, name, "uint8");
      columns(found, name, 4);
      return found.values as Uint8Array;
    },
  };
}

/** A layer's colour bar, where it has one. */
export function barOf(scene: MapScene, layer: Layer): Bar | null {
  if (layer.kind !== "surface" && layer.kind !== "cells" && layer.kind !== "grid") return null;
  if (!layer.bar) return null;
  return scene.head.bars[layer.bar] ?? null;
}
