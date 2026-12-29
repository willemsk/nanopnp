// What stands where on the map: the mark, the line or the edge near a pixel, the marks and lines that the keys choose
// among, and each in the readout's words.

import type { Marks } from "../../../src/scenes";
import type { Hit } from "./gestures";
import { type Chosen, cutPlaces, handleOf, toPixel, VERTEX_REACH_PX, vertexHalf } from "./layout";
import type { MapState } from "./state";
import { HIT_CUT_PX, HIT_LINE_PX, HIT_PROBE_PX, nm, toSegment } from "./words";

// Whether the scene draws the line or region `id` names as picked; the titles of those it draws so.
const isPicked = (on: MapState, id: string): boolean =>
  on.scene?.head.layers.some((layer) => "pick" in layer && layer.pick === id && layer.role === "picked") ?? false;

export const pickedTitles = (on: MapState): string[] => [
  ...new Set(
    (on.scene?.head.layers ?? [])
      .filter((layer) => "role" in layer && layer.role === "picked" && on.shown(layer.id))
      .map((layer) => layer.title),
  ),
];

// The lines a pick names, then the regions, each once, in the scene's order: what `[` and `]` choose among.
const pickable = (on: MapState): { id: string; title: string }[] => {
  const found = new Map<string, string>();
  for (const kind of ["lines", "regions"] as const) {
    for (const layer of on.scene?.head.layers ?? []) {
      if (layer.kind === kind && layer.pick && on.shown(layer.id) && !found.has(layer.pick))
        found.set(layer.pick, layer.title);
    }
  }
  return [...found].map(([id, title]) => ({ id, title }));
};

/** The pickable line within `HIT_LINE_PX` of a pixel, the nearest, or null. */
export const lineAt = (on: MapState, x: number, y: number): string | null => {
  if (on.camera === null || on.scene === null) return null;
  let best: string | null = null;
  let bestPx = HIT_LINE_PX;
  for (const layer of on.scene.head.layers) {
    if (layer.kind !== "lines" || !layer.pick || !on.shown(layer.id)) continue;
    const points = on.scene.points(layer.points);
    const step = layer.segments ? 4 : 2;
    for (let k = 0; k + 3 < points.length; k += step) {
      const [ax, ay] = toPixel(on.camera, on.at.plot, points[k], points[k + 1]);
      const [bx, by] = toPixel(on.camera, on.at.plot, points[k + 2], points[k + 3]);
      const distance = toSegment(x, y, ax, ay, bx, by);
      if (distance <= bestPx) [best, bestPx] = [layer.pick, distance];
    }
  }
  return best;
};

export const choices = (on: MapState): Chosen[] => [
  ...(on.marks?.writes.cut ? (on.marks?.cuts ?? []).map((cut): Chosen => ({ kind: "cut", id: cut.id })) : []),
  ...(on.marks?.writes.vertex
    ? (on.marks?.vertices?.points ?? []).map((_, index): Chosen => ({ kind: "vertex", index }))
    : []),
  ...(on.marks?.writes.handle
    ? (on.marks?.handles ?? []).map((each): Chosen => ({ kind: "handle", id: each.id }))
    : []),
  ...(on.marks?.writes.pick ? pickable(on).map(({ id }): Chosen => ({ kind: "pick", id })) : []),
];

export const same = (a: Chosen | null, b: Chosen | null): boolean =>
  a !== null &&
  b !== null &&
  ((a.kind === "cut" && b.kind === "cut" && a.id === b.id) ||
    (a.kind === "vertex" && b.kind === "vertex" && a.index === b.index) ||
    (a.kind === "handle" && b.kind === "handle" && a.id === b.id) ||
    (a.kind === "pick" && b.kind === "pick" && a.id === b.id));

export const handleNamed = (on: MapState, id: string) => on.marks?.handles?.find((each) => each.id === id);

export const positionOf = (on: MapState, mark: Chosen): [number, number] | null => {
  if (mark.kind === "pick") return null;
  if (mark.kind === "handle") {
    const handle = handleNamed(on, mark.id);
    return handle ? (handle.axis === "r" ? [handle.at_nm, 0] : [0, handle.at_nm]) : null;
  }
  if (mark.kind === "cut") {
    const cut = on.marks?.cuts.find((each) => each.id === mark.id);
    return cut ? (cut.axis === "r" ? [cut.at_nm, 0] : [0, cut.at_nm]) : null;
  }
  const point = on.marks?.vertices?.points[mark.index];
  return point ? [point[0], point[1]] : null;
};

export const describe = (on: MapState, mark: Chosen): string => {
  if (mark.kind === "pick") {
    const title = pickable(on).find((each) => each.id === mark.id)?.title ?? mark.id;
    return isPicked(on, mark.id)
      ? `${title}, picked: Enter unpicks it, Escape leaves.`
      : `${title}: Enter picks it, Escape leaves.`;
  }
  if (mark.kind === "cut") {
    const cut = on.marks?.cuts.find((each) => each.id === mark.id);
    return `Cut ${mark.id}${cut ? `, ${cut.text}` : ""}: arrows or a click move it, Escape leaves.`;
  }
  if (mark.kind === "handle") {
    const handle = handleNamed(on, mark.id);
    // A grip is named by its label, as the cis face from the trans, then by the value it sets.
    const said =
      handle === undefined
        ? mark.id
        : handle.text.startsWith(handle.label)
          ? handle.text
          : `${handle.label}, ${handle.text.charAt(0).toLowerCase()}${handle.text.slice(1)}`;
    return `${said}: arrows or a click move it along ${handle?.axis ?? "its axis"}, Escape leaves.`;
  }
  const point = on.marks?.vertices?.points[mark.index];
  return `Vertex ${mark.index + 1}${point ? ` at r = ${nm(point[0])}, z = ${nm(point[1])}` : ""}: arrows or a click move it, Escape leaves.`;
};

// The readout says where a moved mark now stands, and the value at a placed probe, which the
// map's marks show only in its picture (WCAG 2.2 4.1.3).
const near = (a: number, b: number): boolean => Math.abs(a - b) < 1e-6;

export function announce(on: MapState, found: Marks): void {
  if (on.chosen !== null) {
    on.line.set(describe(on, on.chosen));
    return;
  }
  if (on.placed === null) return;
  const [r, z] = on.placed.at;
  // A map that keeps no probe or cut, as one whose probe picks a residue, still says it was placed.
  if (on.placed.mark === "probe") {
    const probe = found.probes.find((each) => near(each.r_nm, r) && near(each.z_nm, z));
    const where = `r = ${nm(r)}, z = ${nm(z)}`;
    on.line.set(probe ? `Probe placed at ${where}: ${probe.text}.` : `Probe placed at ${where}.`);
  } else {
    const cut = found.cuts.find((each) => each.axis === "r" && near(Math.abs(each.at_nm), Math.abs(r)));
    on.line.set(cut ? `Cut ${cut.id} placed, ${cut.text}.` : `Cut placed at r = ${nm(r)}.`);
  }
  on.placed = null;
}

export const nearestProbe = (on: MapState, x: number, y: number): Marks["probes"][number] | null => {
  if (on.camera === null) return null;
  let best: Marks["probes"][number] | null = null;
  let bestPx = HIT_PROBE_PX;
  for (const each of on.marks?.probes ?? []) {
    const [px, py] = toPixel(on.camera, on.at.plot, each.r_nm, each.z_nm);
    const distance = Math.hypot(px - x, py - y);
    if (distance <= bestPx) [best, bestPx] = [each, distance];
  }
  return best;
};

export const hitAt = (on: MapState, x: number, y: number, shift = false): Hit => {
  // In the pan's mode a drag moves the map wherever it starts; in the probe's and the cut's, a
  // click on a mark places one there.
  if (on.camera === null || on.tool !== "select") return { kind: "plane" };
  // With Shift, a press on a vertex selects the run to it, and one on the plane draws a box.
  const selects = shift && Boolean(on.marks?.writes.select);
  if (on.marks?.writes.vertex || selects) {
    const points = on.marks?.vertices?.points ?? [];
    // The nearest vertex within reach: on a long loop zoomed out, several squares are within reach of one pixel.
    let nearest: number | null = null;
    let nearestPx = vertexHalf(points, on.marks?.vertices?.closed !== false, on.camera) + VERTEX_REACH_PX;
    for (const [index, [r, z]] of points.entries()) {
      const [px, py] = toPixel(on.camera, on.at.plot, r, z);
      const distance = Math.hypot(px - x, py - y);
      if (distance <= nearestPx) [nearest, nearestPx] = [index, distance];
    }
    if (nearest !== null) return selects ? { kind: "span", index: nearest } : { kind: "vertex", index: nearest };
  }
  if (selects) return { kind: "box" };
  if (on.marks?.writes.handle) {
    for (const handle of on.marks.handles ?? []) {
      const { ends } = handleOf(handle, handle.at_nm, on.camera, on.at.plot);
      if (toSegment(x, y, ...ends) <= HIT_CUT_PX) return { kind: "handle", id: handle.id };
    }
  }
  if (on.marks?.writes.cut) {
    for (const cut of on.marks.cuts) {
      for (const where of cutPlaces(cut)) {
        const [px, py] = toPixel(on.camera, on.at.plot, where, where);
        if (Math.abs(cut.axis === "r" ? px - x : py - y) <= HIT_CUT_PX) return { kind: "cut", id: cut.id };
      }
    }
  }
  return { kind: "plane" };
};

// The outline's edge within reach of a point of the plot: the index of the vertex it starts at.
export function edgeAt(on: MapState, x: number, y: number): number | null {
  const points = on.marks?.vertices?.points ?? [];
  if (on.camera === null || points.length < 2) return null;
  const closed = on.marks?.vertices?.closed !== false;
  let best: number | null = null;
  let bestPx = HIT_CUT_PX;
  for (let index = 0; index < points.length - (closed ? 0 : 1); index += 1) {
    const [ax, ay] = toPixel(on.camera, on.at.plot, points[index][0], points[index][1]);
    const next = points[(index + 1) % points.length];
    const [bx, by] = toPixel(on.camera, on.at.plot, next[0], next[1]);
    const distance = toSegment(x, y, ax, ay, bx, by);
    if (distance <= bestPx) [best, bestPx] = [index, distance];
  }
  return best;
}

export const hasLayer = (on: MapState, id: string): boolean =>
  on.scene?.head.layers.some((each) => each.id === id) ?? false;
