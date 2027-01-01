// The map's settings in the properties pane: each layer's toggle, each bar's colours and range, each cut's and handle's
// position, and what of them its source's read takes.

import type { Field, Form, Parameters } from "../../../src/workbench-api";
import type { MapScene } from "./scene";
import type { MapState } from "./state";
import {
  type BarKept,
  endShown,
  FINE_NM,
  hundredths,
  type MapSource,
  PALETTES,
  plainNumber,
  SCALES,
  scaleOf,
} from "./words";

// The properties: each layer's toggle, a field's colour map and range, and each cut's position.
const setShown = (on: MapState, id: string, value: boolean): void => {
  on.kept.layers = { ...(on.kept.layers ?? {}), [id]: value };
  on.keep();
  on.drawing.show(id, value && on.reshaping?.layer !== id);
  if (on.scene) {
    on.remeasure();
    on.place();
    on.schedule();
  }
  on.workbench.views.changed(on.context.id);
};

const reread = (on: MapState, source: MapSource): void => {
  on.keep();
  on.workbench.views.changed(on.context.id);
  void source.read();
};

export const properties = (on: MapState, source: MapSource): Form => {
  const sections: Form["sections"] = [];
  if (on.scene === null) return { sections };
  sections.push({
    title: "Layers",
    fields: on.scene.head.layers.map(
      (layer): Field => ({
        id: `layer:${layer.id}`,
        label: layer.title,
        kind: "toggle",
        value: on.shown(layer.id),
        default: layer.shown,
        changed: on.shown(layer.id) !== layer.shown ? "value" : undefined,
        set: (value) => setShown(on, layer.id, Boolean(value)),
        reset: () => setShown(on, layer.id, layer.shown),
      }),
    ),
  });
  // Each bar takes a colour map, a scale and a range, and a symmetric log a linear width: its read's
  // `<bar>.palette`, `.scale`, `.low` with `.high`, and `.width`.
  const named = new Set<string>();
  for (const layer of on.scene.head.layers) {
    if (!("bar" in layer) || !layer.bar || named.has(layer.bar)) continue;
    named.add(layer.bar);
    const name = layer.bar;
    const bar = on.scene.head.bars[name];
    if (bar === undefined) continue;
    const own = on.kept.bars?.[name] ?? {};
    const setBar = (next: BarKept): void => {
      on.kept.bars = { ...(on.kept.bars ?? {}), [name]: next };
      reread(on, source);
    };
    const typed = own.low !== undefined && own.high !== undefined;
    const scale = scaleOf(own, bar);
    const fields: Field[] = [
      {
        id: `bar:${name}:palette`,
        label: "Colour map",
        kind: "choice",
        value: own.palette ?? "",
        choices: PALETTES,
        default: "",
        changed: own.palette ? "value" : undefined,
        set: (value) => setBar({ ...own, palette: String(value) || undefined }),
        reset: () => setBar({ ...own, palette: undefined }),
      },
      {
        id: `bar:${name}:scale`,
        label: "Scale",
        kind: "choice",
        value: scale,
        choices: SCALES.filter((each) => bar.scales.includes(each.value)),
        changed: own.scale !== undefined ? "value" : undefined,
        help:
          scale === "log" ? "Values at or below the low end of a log scale have the colour of the low end." : undefined,
        set: (value) => setBar({ ...own, scale: SCALES.find((each) => each.value === value)?.value }),
        reset: () => setBar({ ...own, scale: undefined, width: undefined }),
      },
      ...(["low", "high"] as const).map(
        (end): Field => ({
          id: `bar:${name}:${end}`,
          label: end === "low" ? "Colours from" : "Colours to",
          kind: "number",
          unit: bar.unit || undefined,
          // A reversed bar's lesser end is its Colours to. A box shows the number its end on the bar shows.
          value: (end === "low") !== bar.reversed ? endShown(bar.low, bar.low_text) : endShown(bar.high, bar.high_text),
          changed: typed ? "value" : undefined,
          help:
            end === "high"
              ? "Values outside the range have the colour of the nearest end. Swap the two ends to reverse the colour map."
              : undefined,
          set: (value) =>
            setBar({
              ...own,
              low: own.low ?? bar.low,
              high: own.high ?? bar.high,
              [end]: plainNumber(value),
              unit: bar.unit,
            }),
          reset: () => setBar({ ...own, low: undefined, high: undefined }),
        }),
      ),
    ];
    if (scale === "symlog") {
      fields.push({
        id: `bar:${name}:width`,
        label: "Linear within ±",
        kind: "number",
        unit: bar.unit || undefined,
        value: own.width ?? null,
        changed: own.width !== undefined ? "value" : undefined,
        hint: "Blank: a thousandth of the largest |value| of the range.",
        set: (value) => {
          const width = plainNumber(value);
          if (!(width > 0)) throw new Error("The linear width must be above zero. Enter a larger number.");
          setBar({ ...own, width, unit: bar.unit });
        },
        reset: () => setBar({ ...own, width: undefined }),
      });
    }
    sections.push({ title: `Colours of ${bar.quantity}`, fields });
  }
  if (on.marks?.writes.cut && on.marks.cuts.length > 0) {
    sections.push({
      title: "Cuts",
      fields: on.marks.cuts.map(
        (cut): Field => ({
          id: `cut:${cut.id}`,
          label: `Cut ${cut.id} at ${cut.axis}`,
          kind: "number",
          unit: "nm",
          step: FINE_NM,
          digits: 2,
          value: cut.at_nm,
          set: (value) => void on.write("cut", { id: cut.id, axis: cut.axis, at_nm: hundredths(plainNumber(value)) }),
        }),
      ),
    });
  }
  if (on.marks?.writes.handle && (on.marks.handles ?? []).length > 0) {
    sections.push({
      title: "Handles",
      fields: (on.marks.handles ?? []).map(
        (handle): Field => ({
          id: `handle:${handle.id}`,
          label: `${handle.label} at ${handle.axis}`,
          kind: "number",
          unit: "nm",
          step: FINE_NM,
          digits: 2,
          value: handle.at_nm,
          set: (value) => void on.write("handle", { id: handle.id, at_nm: hundredths(plainNumber(value)) }),
        }),
      ),
    });
  }
  return { sections };
};

export const over = (on: MapState): Parameters => {
  const found: Parameters = {};
  for (const [name, own] of Object.entries(on.kept.bars ?? {})) {
    if (own.palette) found[`${name}.palette`] = own.palette;
    if (own.scale) found[`${name}.scale`] = own.scale;
    // A typed range is sent with its unit: the server leaves out one the bar no longer has.
    if (own.unit === undefined) continue;
    const bar = on.scene?.head.bars[name];
    const scale = bar === undefined ? own.scale : scaleOf(own, bar);
    const typed = own.low !== undefined && own.high !== undefined;
    const wide = own.width !== undefined && scale === "symlog";
    if (typed) Object.assign(found, { [`${name}.low`]: own.low, [`${name}.high`]: own.high });
    if (wide) Object.assign(found, { [`${name}.width`]: own.width });
    if (typed || wide) found[`${name}.unit`] = own.unit;
  }
  return found;
};

// A read that lands with a bar in another unit drops the range typed in the one before; its colours stay.
export const dropRanges = (on: MapState, bars: MapScene["head"]["bars"]): void => {
  let dropped = false;
  for (const [name, own] of Object.entries(on.kept.bars ?? {})) {
    const { low, high, width, unit, ...colours } = own;
    const typed = low !== undefined || high !== undefined || width !== undefined;
    if (!typed || bars[name] === undefined || bars[name].unit === unit) continue;
    on.kept.bars = { ...on.kept.bars, [name]: colours };
    dropped = true;
  }
  if (dropped) on.keep();
};
