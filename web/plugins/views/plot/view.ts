// The plot: Plotly draws the scene's chart as it is, one subplot per panel, its toolbar and hover label
// off, with the scene's table of values beside it (D8). A plot that follows a cut reads its source again
// while the cut is dragged, at the pointer's place (D6). Every number shown as text is the
// server's; the page computes the positions and the axis ticks alone (D3).
//
// A drag draws a zoom box, *Pan* or Shift with a drag moves the plot, the wheel zooms about the pointer, and a
// double click or *Fit* gives back the scene's range. Each panel's range, and the series its key hides, are kept
// for the browser tab through every read until *Fit* (WB-85). The plot copies as CSV and LaTeX and saves as PNG
// and SVG, drawn on white at twice its size (WB-112).

import type { Data, Layout } from "plotly.js-dist-min";
import Plotly from "plotly.js-dist-min";
import type { Cell, PlotAxis, PlotScene } from "../../../src/scenes";
import type { Field, Form, ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import {
  choosers,
  commandTools,
  copyText,
  csv,
  exportMenu,
  fileName,
  frame,
  nextButton,
  nextHeld,
  readout,
  saveFile,
  strip,
} from "../chrome";
import { tabular } from "../latex";
import { movingAt, onMoving } from "../marks";
import { Source } from "../source";
import { reasonOf } from "../words";

const MARGIN = { l: 72, r: 16, t: 16, b: 44 };
/** The room above a plot whose bands carry labels, which stand there, clear of the curves, in CSS pixels. */
const BANDED_TOP_PX = 26;
/** The gap between a label and the plot's edge, and between an axis's numbers and its name, in CSS pixels. */
const LABEL_LIFT_PX = 2;
const NAME_GAP_PX = 6;
/** The gap between two panels, as a fraction of a panel's height. */
const PANEL_GAP = 0.3;
const CURVE_WIDTH = 2;
const SQRT_TICKS = 5;
const BAND_ALPHA = 0.12;
const CHOSEN_PX = 10;
/** How far one press of *Zoom in* or *Zoom out* zooms, as the map's. */
const ZOOM_STEP = 1.25;
/** A saved picture's pixels per CSS pixel of the view. */
const SAVED_SCALE = 2;
/** The colours a saved picture is drawn in: ink on white, whatever the theme (WB-26). */
const SAVED_COLOURS = { background: "#ffffff", ink: "#16181d", grid: "#d9dce3" };

/** An axis's name in Plotly's layout, `xaxis`, `yaxis2`, …, for a panel's `x` or `y`. */
type AxisKey = string;
/** Each axis's kept range, in its own values, by its name in the layout. */
type Ranges = Record<AxisKey, [number, number]>;

/** Where an axis of `scale` places a value: its root on a square-root axis, the value itself otherwise. */
const placed = (value: number | null, scale: PlotAxis["scale"]): number | null => {
  if (value === null || !Number.isFinite(value)) return null;
  return scale === "sqrt" ? Math.sign(value) * Math.sqrt(Math.abs(value)) : value;
};

/** The value an axis of `scale` stands at a position of Plotly's: the inverse of `placed`, log10 on a log axis. */
const unplaced = (position: number, scale: PlotAxis["scale"]): number =>
  scale === "sqrt" ? Math.sign(position) * position * position : scale === "log" ? 10 ** position : position;

/** A position of Plotly's for a value of an axis of `scale`, a log axis's in log10. */
const positioned = (value: number, scale: PlotAxis["scale"]): number =>
  scale === "log" ? Math.log10(value) : (placed(value, scale) ?? 0);

/** A tick's text in two figures, with a true minus. */
const tickText = (value: number): string => String(value === 0 ? 0 : Number(value.toPrecision(2))).replace("-", "−");

/** Five ticks evenly apart in the root between `low` and `high`, each in two figures. */
function sqrtTicks(low: number, high: number): number[] {
  const a = placed(low, "sqrt") ?? 0;
  const b = placed(high, "sqrt") ?? 0;
  const ticks: number[] = [];
  for (let k = 0; k <= SQRT_TICKS; k += 1) {
    const root = a + ((b - a) * k) / SQRT_TICKS;
    const value = Math.sign(root) * root * root;
    const rounded = value === 0 ? 0 : Number(value.toPrecision(2));
    if (!ticks.includes(rounded)) ticks.push(rounded);
  }
  return ticks;
}

/** The low and high of the finite values, or null where there are none. */
function extent(values: (number | null)[]): [number, number] | null {
  let low = Number.POSITIVE_INFINITY;
  let high = Number.NEGATIVE_INFINITY;
  for (const value of values) {
    if (value === null || !Number.isFinite(value)) continue;
    low = Math.min(low, value);
    high = Math.max(high, value);
  }
  return low <= high ? [low, high] : null;
}

/** A band label's width per character and the room kept between two labels, in CSS pixels. */
const LABEL_CHAR_PX = 7;
const LABEL_GAP_PX = 6;
/** The length a character of an axis's title is given, in CSS pixels, under WCAG 2.2's text spacing (1.4.12) too. */
const TITLE_CHAR_PX = 9;
/** The least height a panel is given, in CSS pixels: a view lower than its panels and its notes scrolls. */
const PANEL_LEAST_PX = 180;
/** Narrower than this, in CSS pixels, a plot has a key of one entry a panel over the panels: beside them it halved them. */
const NARROW_PX = 360;
/** The width a key beside the plot takes, at most, in CSS pixels. */
const KEY_PX = 140;

/** The width a panel is drawn in, about, and the ends of each panel's x axis as placed, null for one with no value. */
function across(scene: PlotScene, width: number, keyed: boolean, ranges: Ranges) {
  const room = Math.max(1, width - MARGIN.l - MARGIN.r - (keyed ? KEY_PX : 0));
  const spans = scene.panels.map((panel, index) => {
    const range = ranges[`xaxis${suffix(index)}`] ?? panel.x.range;
    if (range) return extent([...range].map((value) => placed(value, panel.x.scale)));
    return extent(
      [
        ...scene.series.filter((each) => each.panel === index).flatMap((each) => each.x),
        ...scene.bands.filter((band) => band.panel === index).flatMap((band) => band.x),
      ].map((value) => placed(value, panel.x.scale)),
    );
  });
  return { room, spans };
}

/**
 * Where each band's label stands along its axis, over the middle of the part of the band in view; null where it would
 * touch the last one drawn in its panel, from the left, or its band is out of view. `ranges` are those zoomed or typed.
 */
function bandLabels(scene: PlotScene, width: number, keyed: boolean, ranges: Ranges): (number | null)[] {
  const { room, spans } = across(scene, width, keyed, ranges);
  const last = scene.panels.map(() => Number.NEGATIVE_INFINITY);
  const lastHalf = scene.panels.map(() => 0);
  return scene.bands.map((band) => {
    const span = spans[band.panel];
    const scale = scene.panels[band.panel].x.scale;
    const x0 = placed(band.x[0], scale);
    const x1 = placed(band.x[1], scale);
    if (span === null || x0 === null || x1 === null || x1 <= span[0] || x0 >= span[1]) return null;
    const middle = (Math.max(x0, span[0]) + Math.min(x1, span[1])) / 2;
    const perUnit = room / Math.max(span[1] - span[0], Number.MIN_VALUE);
    const centre = (middle - span[0]) * perUnit;
    const half = ((band.short || band.label || band.title).length * LABEL_CHAR_PX) / 2;
    if (centre - half < last[band.panel] + lastHalf[band.panel] + LABEL_GAP_PX) return null;
    last[band.panel] = centre;
    lastHalf[band.panel] = half;
    return middle;
  });
}

type Colours = { background: string; ink: string; grid: string; font: string };

/** The colours of the plot from the theme's tokens. */
function colours(): Colours {
  const style = getComputedStyle(document.documentElement);
  const token = (name: string, fallback: string) => style.getPropertyValue(name).trim() || fallback;
  return {
    background: token("--canvas-plot", "#ffffff"),
    ink: token("--canvas-plot-ink", "#16181d"),
    grid: token("--line", "#d9dce3"),
    font: token("--font-ui", "sans-serif"),
  };
}

/** An axis's title in lines that `room` CSS pixels hold: a long one on one line left a low panel's plot at both ends. */
function folded(title: string, room: number): string {
  const most = Math.max(1, Math.floor(room / TITLE_CHAR_PX));
  const lines: string[] = [];
  for (const word of title.split(" ")) {
    const last = lines[lines.length - 1];
    if (last !== undefined && last.length + 1 + word.length <= most) lines[lines.length - 1] = `${last} ${word}`;
    else lines.push(word);
  }
  return lines.join("<br>");
}

/**
 * One axis's layout: a square-root axis plots the root, ticked at the roots in the axis's own values. `kept` is the
 * range the user zoomed or typed, in the axis's own values, which stands over the scene's; `room` is the length that
 * the title has.
 */
function axisLayout(
  own: PlotAxis,
  values: (number | null)[],
  ink: string,
  grid: string,
  kept: [number, number] | undefined,
  room: number,
): Record<string, unknown> {
  const axis: PlotAxis = kept === undefined ? own : { ...own, range: kept };
  const base: Record<string, unknown> = {
    title: { text: folded(axis.label, room), standoff: NAME_GAP_PX },
    color: ink,
    gridcolor: grid,
    linecolor: ink,
    zeroline: false,
    fixedrange: false,
    automargin: true,
    // A power of ten for a very small or large number, and else every digit: Plotly's own way writes 10⁻¹⁵ as an f after
    // the number and a thousand as a k, which read as a unit's prefix.
    exponentformat: "power",
    minexponent: 5,
    ...(axis.range ? { autorange: false } : {}),
  };
  if (axis.scale === "log") {
    return {
      ...base,
      type: "log",
      ...(axis.range ? { range: axis.range.map((value) => Math.log10(value)) } : {}),
      ...(axis.ticks.length ? { tickvals: axis.ticks } : {}),
    };
  }
  if (axis.scale === "sqrt") {
    const span = own.range ?? extent(values) ?? [0, 1];
    const given = axis.ticks.length > 0;
    const ticks = given ? axis.ticks : sqrtTicks(span[0], span[1]);
    return {
      ...base,
      type: "linear",
      ...(axis.range ? { range: axis.range.map((value) => placed(value, "sqrt")) } : {}),
      tickmode: "array",
      tickvals: ticks.map((value) => placed(value, "sqrt")),
      // A tick the scene gives is written as it is, so its text names the value it stands at.
      ticktext: ticks.map((value) => (given ? String(value).replace("-", "−") : tickText(value))),
    };
  }
  return {
    ...base,
    type: "linear",
    ...(axis.range ? { range: axis.range } : {}),
    ...(axis.ticks.length ? { tickmode: "array", tickvals: axis.ticks } : {}),
  };
}

/** A colour of the form `#rrggbb` at `alpha`, or the colour as it is. */
function faded(colour: string, alpha: number): string {
  const found = /^#([0-9a-f]{6})$/i.exec(colour);
  if (!found) return colour;
  const value = Number.parseInt(found[1], 16);
  return `rgba(${(value >> 16) & 255}, ${(value >> 8) & 255}, ${value & 255}, ${alpha})`;
}

const suffix = (panel: number) => (panel === 0 ? "" : String(panel + 1));

type Drawn = PlotScene["series"][number];

/** The opacity of a muted series, a curve of what is not applied. */
const MUTED_OPACITY = 0.35;

/** A series' samples the table holds: a stepped one's last x only closes its last interval. */
const samplesOf = (each: Drawn): number => (each.steps ? each.x.length - 1 : each.x.length);

/** The texts of one sample, `[x, y]`, from the scene's table, the server's. */
function textsOf(scene: PlotScene, series: number, sample: number): [string, string] {
  const rows = scene.table.rows;
  const text = (cell: Cell | undefined) => cell?.text ?? "";
  const head = scene.series[0];
  const first = head?.x ?? [];
  const shared = scene.series.every(
    (each) =>
      each.x.length === first.length &&
      Boolean(each.steps) === Boolean(head?.steps) &&
      each.x.every((x, k) => x === first[k]),
  );
  if (shared) return [text(rows[sample]?.[0]), text(rows[sample]?.[series + 1])];
  let offset = 0;
  for (let s = 0; s < series; s += 1) offset += samplesOf(scene.series[s]);
  const row = rows[offset + sample];
  return [text(row?.[1]), text(row?.[2])];
}

/** What the user set over the scene: each axis's kept range and the title it was set under, the series hidden, and how a drag moves. */
interface Over {
  ranges: Ranges;
  titles: Record<string, string>;
  hidden: Set<string>;
  mode: "zoom" | "pan";
}

/**
 * The plot's Plotly figure: its traces and its layout, at the body's size, in the theme's colours or those
 * `painted` gives.
 */
function figure(
  scene: PlotScene,
  width: number,
  height: number,
  chosen: { series: number; sample: number } | null,
  over: Over,
  painted?: Colours,
): { data: Data[]; layout: Partial<Layout> } {
  const { background, ink, grid, font } = painted ?? colours();
  const panels = scene.panels;
  // Each panel has its own key beside it, and a series of one label, colour and dash is keyed once in it.
  const keyed = panels.map(() => new Set<string>());
  const data = scene.series.map((each) => {
    const panel = panels[each.panel];
    const key = `${each.label}\u0000${each.colour}\u0000${each.dash.join(",")}`;
    const first = !keyed[each.panel].has(key);
    keyed[each.panel].add(key);
    return {
      type: "scatter",
      mode: each.joined === false ? "markers" : each.marks ? "lines+markers" : "lines",
      // A joined name, as four curves in one, takes a line for each: on one line it left the plot 40 to 190 px.
      name: each.label.replaceAll("; ", ";<br>"),
      legend: `legend${suffix(each.panel)}`,
      legendgroup: `${each.panel}\u0000${key}`,
      showlegend: first,
      x: each.x.map((value) => placed(value, panel.x.scale)),
      // A stepped series is drawn flat from each x to the next: its last interval's value stands at its
      // closing x, which the scene leaves null.
      y: (each.steps ? [...each.y.slice(0, -1), each.y[each.y.length - 2] ?? null] : each.y).map((value) =>
        placed(value, panel.y.scale),
      ),
      xaxis: `x${suffix(each.panel)}`,
      yaxis: `y${suffix(each.panel)}`,
      line: {
        color: each.colour,
        width: CURVE_WIDTH,
        shape: each.steps ? "hv" : "linear",
        dash: each.dash.length ? each.dash.map((step) => `${step}px`).join(",") : "solid",
      },
      marker: { color: each.colour },
      // A measured point's error bar, above and below it, in the series' colour; a sample with none has none.
      ...(each.errors
        ? {
            error_y: {
              type: "data",
              array: each.errors.map((value) => value ?? Number.NaN),
              visible: true,
              color: each.colour,
              thickness: 1,
              width: 3,
            },
          }
        : {}),
      // A curve of what is not applied stands faded, its key's entry with it; its label says so.
      ...(each.muted ? { opacity: MUTED_OPACITY } : {}),
      connectgaps: false,
      hoverinfo: "none",
      // A series its key hid stays hidden, its entry still in the key.
      visible: over.hidden.has(each.id) ? "legendonly" : true,
    };
  });
  const shapes: Record<string, unknown>[] = [];
  const keys = keyed.reduce((count, each) => count + each.size, 0) > 1;
  // A key above its panel, in one row, leaves the curves the panel's whole width.
  const lifted = width < NARROW_PX && keyed.every((each) => each.size <= 1);
  const above = scene.key === "above" || lifted;
  const labelled = bandLabels(scene, width, keys && !above, over.ranges);
  const annotations: Record<string, unknown>[] = [];
  for (const [at, band] of scene.bands.entries()) {
    const scale = panels[band.panel].x.scale;
    shapes.push({
      type: "rect",
      layer: "below",
      xref: `x${suffix(band.panel)}`,
      yref: `y${suffix(band.panel)} domain`,
      x0: placed(band.x[0], scale),
      x1: placed(band.x[1], scale),
      y0: 0,
      y1: 1,
      fillcolor: band.shaded ? faded(ink, BAND_ALPHA) : "rgba(0, 0, 0, 0)",
      line: { width: band.shaded ? 0 : 1, color: ink, dash: "dot" },
    });
    const stands = labelled[at];
    const words = band.short || band.label || band.title;
    if (stands === null || words === "") continue;
    // Over the panel, in a row of their own: at the plot's top the first points of the curves covered them.
    annotations.push({
      text: words,
      showarrow: false,
      xref: `x${suffix(band.panel)}`,
      yref: `y${suffix(band.panel)} domain`,
      x: stands,
      y: 1,
      yanchor: "bottom",
      yshift: LABEL_LIFT_PX,
      borderpad: 0,
      font: { color: ink },
    });
  }
  if (scene.banded) {
    for (const panel of new Set(scene.bands.filter((_, at) => labelled[at] !== null).map((band) => band.panel))) {
      annotations.push({
        text: scene.banded,
        showarrow: false,
        xref: `x${suffix(panel)} domain`,
        yref: `y${suffix(panel)} domain`,
        x: 0,
        y: 1,
        xanchor: "right",
        xshift: -LABEL_CHAR_PX,
        yanchor: "bottom",
        yshift: LABEL_LIFT_PX,
        borderpad: 0,
        font: { color: ink },
      });
    }
  }
  const { room, spans } = across(scene, width, keys && !above, over.ranges);
  for (const rule of scene.rules) {
    const x = placed(rule.x, panels[rule.panel].x.scale);
    shapes.push({
      type: "line",
      xref: `x${suffix(rule.panel)}`,
      yref: `y${suffix(rule.panel)} domain`,
      x0: x,
      x1: x,
      y0: 0,
      y1: 1,
      line: { color: ink, width: 1, dash: "dash" },
    });
    // Level, beside the line's foot: along the line at its head the words ran past the plot's top. They stand left
    // of a line with too little room at its right, and a shape's own label would be cut at the plot's edge.
    const span = spans[rule.panel];
    const share = span === null || x === null ? 0 : (x - span[0]) / Math.max(span[1] - span[0], Number.MIN_VALUE);
    const left = share > 0.5 && (1 - share) * room < rule.title.length * LABEL_CHAR_PX;
    annotations.push({
      text: rule.title,
      showarrow: false,
      xref: `x${suffix(rule.panel)}`,
      yref: `y${suffix(rule.panel)} domain`,
      x,
      y: 0,
      xanchor: left ? "right" : "left",
      yanchor: "bottom",
      font: { color: ink },
    });
  }
  if (chosen) {
    const each = scene.series[chosen.series];
    const panel = panels[each.panel];
    const x = placed(each.x[chosen.sample], panel.x.scale);
    const y = placed(each.y[chosen.sample], panel.y.scale);
    if (x !== null && y !== null) {
      shapes.push({
        type: "circle",
        xref: `x${suffix(each.panel)}`,
        yref: `y${suffix(each.panel)}`,
        xsizemode: "pixel",
        ysizemode: "pixel",
        xanchor: x,
        yanchor: y,
        x0: -CHOSEN_PX / 2,
        x1: CHOSEN_PX / 2,
        y0: -CHOSEN_PX / 2,
        y1: CHOSEN_PX / 2,
        line: { color: ink, width: 2 },
      });
    }
  }
  const top = annotations.length > 0 || (lifted && keys) ? BANDED_TOP_PX : MARGIN.t;
  const layout: Record<string, unknown> = {
    width,
    height,
    margin: { ...MARGIN, t: top },
    annotations,
    paper_bgcolor: background,
    plot_bgcolor: background,
    font: { color: ink, family: font },
    // The decimal point alone: a thousand has no comma, as nowhere in the workbench.
    separators: ".",
    // A plot of two series or more keys them in each of its panels, a panel of one series too (WB-85).
    showlegend: keys,
    dragmode: over.mode,
    hovermode: "closest",
    shapes,
  };
  // The panels stand one above the other, a gap of 0.3 of a panel's height between them, or of twice that where a
  // narrow plot's keys stand in it. Each key stands at the top of its panel, on its right, or over its top in one row
  // where the scene puts it above or the plot is narrow.
  const gap = lifted && keys ? 2 * PANEL_GAP : PANEL_GAP;
  const tall = 1 / (panels.length + gap * (panels.length - 1));
  panels.forEach((panel, index) => {
    const mine = scene.series.filter((each) => each.panel === index);
    const head = 1 - index * tall * (1 + gap);
    const end = suffix(index);
    layout[`xaxis${end}`] = {
      ...axisLayout(
        panel.x,
        mine.flatMap((each) => each.x),
        ink,
        grid,
        over.ranges[`xaxis${end}`],
        Number.POSITIVE_INFINITY,
      ),
      anchor: `y${end}`,
    };
    layout[`yaxis${end}`] = {
      ...axisLayout(
        panel.y,
        mine.flatMap((each) => each.y),
        ink,
        grid,
        over.ranges[`yaxis${end}`],
        tall * (height - top - MARGIN.b),
      ),
      anchor: `x${end}`,
      domain: [Math.max(0, head - tall), head],
    };
    layout[`legend${end}`] = {
      // A click hides or shows the entry's series, a double click shows it alone (WB-85).
      itemclick: "toggle",
      itemdoubleclick: "toggleothers",
      ...(above
        ? { orientation: "h", x: 0, xanchor: "left", y: head, yanchor: "bottom" }
        : { x: 1.02, xanchor: "left", y: head, yanchor: "top" }),
    };
  });
  return { data: data as unknown as Data[], layout: layout as Partial<Layout> };
}

/** The scene's table: a header of its columns, a row per sample, each cell the server's text. */
function table(scene: PlotScene): HTMLTableElement {
  const element = document.createElement("table");
  element.className = "np-views-plot-table";
  const caption = document.createElement("caption");
  caption.textContent = scene.label;
  const head = document.createElement("thead");
  const titles = document.createElement("tr");
  for (const column of scene.table.columns) {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.textContent = column;
    titles.append(cell);
  }
  head.append(titles);
  const body = document.createElement("tbody");
  for (const row of scene.table.rows) {
    const line = document.createElement("tr");
    for (const cell of row) {
      const each = document.createElement("td");
      each.textContent = cell.text;
      if (cell.value !== null) each.dataset.value = String(cell.value);
      line.append(each);
    }
    body.append(line);
  }
  element.append(caption, head, body);
  return element;
}

/** One axis of the plot: its name in the layout, the scene's axis, its panel and its letter. */
interface AxisOf {
  key: AxisKey;
  axis: PlotAxis;
  panel: number;
  letter: "x" | "y";
}

/** The plot's axes, each panel's x then its y. */
function axesOf(scene: PlotScene): AxisOf[] {
  return scene.panels.flatMap((panel, index) =>
    (["x", "y"] as const).map((letter) => ({
      key: `${letter}axis${suffix(index)}`,
      axis: panel[letter],
      panel: index,
      letter,
    })),
  );
}

/** The key's entries: in each panel, the series of one label, colour and dash, which the key names once. */
function entriesOf(scene: PlotScene): { ids: string[]; label: string; panel: number }[] {
  const found = new Map<string, { ids: string[]; label: string; panel: number }>();
  for (const each of scene.series) {
    const key = `${each.panel}\u0000${each.label}\u0000${each.colour}\u0000${each.dash.join(",")}`;
    const entry = found.get(key) ?? { ids: [], label: each.label, panel: each.panel };
    entry.ids.push(each.id);
    found.set(key, entry);
  }
  return [...found.values()];
}

/** A data address's bytes as a blob: decoded from base64 where it says so, else from its escaped text. */
function blobOf(address: string): Blob {
  const comma = address.indexOf(",");
  const head = address.slice("data:".length, comma);
  const body = address.slice(comma + 1);
  const type = head.split(";")[0] || "application/octet-stream";
  if (!head.endsWith(";base64")) return new Blob([decodeURIComponent(body)], { type });
  const text = atob(body);
  const bytes = new Uint8Array(text.length);
  for (let k = 0; k < text.length; k += 1) bytes[k] = text.charCodeAt(k);
  return new Blob([bytes], { type });
}

/** A typed number: the text the user committed, refused in words where it is not a finite number. */
function plainNumber(value: unknown): number {
  if (typeof value === "number" && Number.isFinite(value)) return value;
  const number = typeof value === "string" && value.trim() !== "" ? Number(value) : Number.NaN;
  if (!Number.isFinite(number)) throw new Error("Write a number, as 2.5 or 1e-3.");
  return number;
}

/** A value in six figures, as a range's box shows it. */
const shown = (value: number): number => Number(value.toPrecision(6));

/** The chart's keys, said in its title. */
const CHART_KEYS =
  "A drag zooms to a box, Shift and a drag pans, a double click fits. Arrows choose a point: left and right along a curve, up and down between curves. + and − zoom about it, 0 fits";

/** The key that picks, said in the title and the description of a chart whose points pick. */
const PICK_KEYS = "Enter picks the point chosen, as a click does.";

let plots = 0;

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, top, bottom, stale } = frame(element, "plot");
  const line = readout();
  bottom.append(line.element);
  const chart = document.createElement("div");
  chart.className = "np-views-chart";
  chart.tabIndex = 0;
  chart.setAttribute("role", "application");
  chart.setAttribute("aria-roledescription", "plot");
  chart.title = CHART_KEYS;
  // Where the scene's points pick, the chart's description says Enter picks too.
  plots += 1;
  const picking = document.createElement("p");
  picking.id = `np-views-plot-picks-${plots}`;
  picking.hidden = true;
  picking.textContent = PICK_KEYS;
  element.append(picking);
  const notes = document.createElement("p");
  notes.className = "np-views-notes";
  const holder = document.createElement("div");
  holder.className = "np-views-tableholder";
  // The table scrolls: a named region the keys reach and scroll (WCAG 2.2 2.1.1).
  holder.tabIndex = 0;
  holder.setAttribute("role", "region");
  holder.setAttribute("aria-label", "Table of values");
  const saved = `table:${context.id}`;
  let tableShown = workbench.state.get(saved) === true;
  holder.hidden = !tableShown;
  // The button under the notes where the plot draws nothing, which leads to what is missing.
  const onward = document.createElement("div");
  onward.className = "np-views-onward";
  onward.hidden = true;
  body.append(chart, notes, onward, holder);

  // Each panel's range and the series hidden, kept for the browser tab through every read until *Fit* (WB-85).
  const keptKey = `plot:${context.id}`;
  const stored = workbench.state.get(keptKey) as
    | { ranges?: Ranges; titles?: Record<string, string>; hidden?: string[] }
    | undefined;
  const over: Over = {
    ranges: { ...(stored?.ranges ?? {}) },
    titles: { ...(stored?.titles ?? {}) },
    hidden: new Set(stored?.hidden ?? []),
    mode: "zoom",
  };
  const keep = (): void => {
    over.titles = Object.fromEntries(
      (scene ? axesOf(scene) : [])
        .filter((each) => over.ranges[each.key] !== undefined)
        .map((each) => [each.key, each.axis.label]),
    );
    workbench.state.set(keptKey, {
      ranges: { ...over.ranges },
      titles: { ...over.titles },
      hidden: [...over.hidden],
    });
    workbench.views.changed(context.id);
  };

  let scene: PlotScene | null = null;
  let chosen: { series: number; sample: number } | null = null;
  let size = { width: 0, height: 0 };
  let draws = 0;
  let plotted: Promise<unknown> = Promise.resolve();

  // The sentence a pick's write answered, said until a point is named again.
  let said = "";

  const name = (at: { series: number; sample: number } | null) => {
    said = "";
    if (!scene || !at) return;
    const each = scene.series[at.series];
    const panel = scene.panels[each.panel];
    // A stepped series' closing point, which Plotly hovers, names its last interval.
    const [x, y] = textsOf(scene, at.series, Math.min(at.sample, samplesOf(each) - 1));
    line.set(`${each.label}: ${panel.x.label} ${x}, ${panel.y.label} ${y || "no value"}`);
  };

  const showTable = () => {
    if (scene && tableShown) holder.replaceChildren(table(scene));
  };

  const draw = () => {
    if (!scene) return;
    const shownScene = scene;
    chart.style.minHeight = `${PANEL_LEAST_PX * Math.max(1, scene.panels.length)}px`;
    const width = chart.clientWidth || 640;
    const height = chart.clientHeight || 360;
    size = { width, height };
    const { data, layout } = figure(shownScene, width, height, chosen, over);
    plotted = plotted
      .then(() =>
        Plotly.react(chart, data, layout, {
          displayModeBar: false,
          displaylogo: false,
          // A double click gives back the scene's range, as *Fit* does: `plotly_doubleclick` fits every panel.
          doubleClick: "reset",
          scrollZoom: true,
          responsive: false,
        }),
      )
      .then(() => {
        hook();
        draws += 1;
        workbench.drawn(context.id);
      })
      .catch((error: unknown) => {
        // A drawing Plotly refused is said in the panel; the next draw starts afresh.
        workbench.views.refused(context.id, reasonOf(error));
      });
  };

  /** An axis's range as Plotly laid it out, in its positions, or null before a draw. */
  const laidOut = (key: AxisKey): [number, number] | null => {
    const full = (chart as unknown as { _fullLayout?: Record<string, { range?: unknown } | undefined> })._fullLayout;
    const range = full?.[key]?.range;
    if (!Array.isArray(range) || range.length !== 2) return null;
    const [a, b] = range.map(Number);
    return Number.isFinite(a) && Number.isFinite(b) ? [a, b] : null;
  };

  /** An axis's range in its own values: the one kept, else the one drawn. */
  const rangeOf = ({ key, axis }: AxisOf): [number, number] | null => {
    const kept = over.ranges[key];
    if (kept !== undefined) return kept;
    const range = laidOut(key);
    return range === null ? null : [unplaced(range[0], axis.scale), unplaced(range[1], axis.scale)];
  };

  const fit = (): void => {
    over.ranges = {};
    keep();
    draw();
  };

  // Zoom each panel about its middle, or the chosen point's panel about it, by `factor`.
  const zoomBy = (factor: number): void => {
    if (!scene) return;
    const at = chosen === null ? null : scene.series[chosen.series];
    for (const each of axesOf(scene)) {
      if (at !== null && each.panel !== at.panel) continue;
      const range = laidOut(each.key);
      if (range === null) continue;
      let centre = (range[0] + range[1]) / 2;
      if (at !== null && chosen !== null) {
        const value = each.letter === "x" ? at.x[chosen.sample] : at.y[chosen.sample];
        if (value !== null && Number.isFinite(value) && !(each.axis.scale === "log" && value <= 0)) {
          centre = positioned(value, each.axis.scale);
        }
      }
      const [low, high] = range.map((end) => centre + (end - centre) / factor);
      over.ranges[each.key] = [unplaced(low, each.axis.scale), unplaced(high, each.axis.scale)];
    }
    keep();
    draw();
  };

  const setMode = (mode: Over["mode"]): void => {
    over.mode = mode;
    tools.set("zoom-box", mode === "zoom");
    tools.set("pan", mode === "pan");
    draw();
  };

  // The table's columns and each value whole, else its text (RFC 4180).
  const asCsv = (): string =>
    scene === null
      ? ""
      : csv([scene.table.columns, ...scene.table.rows.map((row) => row.map((cell) => cell.value ?? cell.text))]);
  const asLatex = (): string =>
    scene === null
      ? ""
      : tabular(
          scene.table.columns,
          scene.table.rows.map((row) => row.map((cell) => cell.text)),
        );

  // A picture of the plot as shown, its ranges and hidden series kept, drawn on white at twice its size (WB-112).
  const save = async (format: "png" | "svg"): Promise<void> => {
    if (scene === null) return;
    const { width, height } = size;
    const painted = { ...SAVED_COLOURS, font: colours().font };
    const { data, layout } = figure(scene, width, height, null, over, painted);
    try {
      const address = await Plotly.toImage(
        { data, layout, config: { displayModeBar: false, displaylogo: false } },
        { format, width, height, scale: SAVED_SCALE },
      );
      saveFile(blobOf(address), fileName(scene.label, format));
    } catch (error) {
      workbench.notify(`The plot was not saved: ${reasonOf(error)}`);
    }
  };

  const tools = strip("Plot tools", [
    {
      id: "zoom-box",
      icon: "zoom-box",
      label: "Zoom box",
      hint: "a drag zooms to the box it draws, Shift and a drag pans",
      pressed: true,
      run: () => setMode("zoom"),
    },
    {
      id: "pan",
      icon: "pan",
      label: "Pan",
      hint: "a drag moves the plot, Shift and a drag zooms to a box",
      pressed: false,
      run: () => setMode("pan"),
    },
    { id: "zoom-in", icon: "zoom-in", label: "Zoom in", keys: "+", run: () => zoomBy(ZOOM_STEP) },
    { id: "zoom-out", icon: "zoom-out", label: "Zoom out", keys: "−", run: () => zoomBy(1 / ZOOM_STEP) },
    { id: "fit", icon: "fit", label: "Fit", keys: "0", hint: "a double click fits too", run: fit },
    {
      id: "table",
      icon: "table",
      label: "Table",
      pressed: tableShown,
      separator: true,
      run: () => toggleTable(!tableShown),
    },
    exportMenu(
      [
        {
          id: "copy-csv",
          icon: "copy-csv",
          label: "Copy CSV",
          hint: "the table's columns, each value whole",
          run: (button) => void copyText(asCsv(), button),
        },
        {
          id: "copy-latex",
          icon: "copy-latex",
          label: "Copy LaTeX",
          hint: "the table as LaTeX's tabular",
          run: (button) => void copyText(asLatex(), button),
        },
        {
          id: "save-png",
          icon: "save-png",
          label: "Save PNG",
          hint: "on white, at twice the size",
          run: () => void save("png"),
        },
        { id: "save-svg", icon: "save-svg", label: "Save SVG", hint: "on white", run: () => void save("svg") },
      ],
      true,
    ),
  ]);
  // The choices the scene gives, as the run a plot group draws, stand under the tools.
  const chooser = choosers((name, values) => workbench.server.write(name, values), line.set, reasonOf);
  top.append(tools.element, chooser.element);
  // The commands the scene gives, as a plot group's Python, drawn after the tools as icons alone (WB-122).
  let commanded = "";

  const toggleTable = (shownNow: boolean) => {
    tableShown = shownNow;
    workbench.state.set(saved, shownNow);
    tools.set("table", shownNow);
    holder.hidden = !shownNow;
    if (shownNow) showTable();
    else holder.replaceChildren();
    draw();
    workbench.views.changed(context.id);
  };

  const source = new Source<"read", PlotScene>(workbench, context, "read", (read) => {
    scene = read;
    // A range belongs to the title it was set under: under another, as with another unit, its numbers say nothing.
    const left = axesOf(read).filter(
      (each) => over.ranges[each.key] !== undefined && over.titles[each.key] !== each.axis.label,
    );
    for (const each of left) delete over.ranges[each.key];
    if (left.length > 0) keep();
    chooser.draw(read.choosers);
    stale(read.stale);
    if (JSON.stringify(read.commands ?? []) !== commanded) {
      commanded = JSON.stringify(read.commands ?? []);
      tools.tail(commandTools((id, args) => workbench.commands.execute(id, args), line.set, reasonOf, read.commands));
    }
    chart.setAttribute("aria-label", read.label);
    if (read.writes?.pick) {
      chart.title = `${CHART_KEYS}. ${PICK_KEYS}`;
      chart.setAttribute("aria-describedby", picking.id);
    } else {
      chart.title = CHART_KEYS;
      chart.removeAttribute("aria-describedby");
    }
    notes.textContent = read.notes.join(" ");
    notes.hidden = read.notes.length === 0;
    const next = nextButton((id, args) => workbench.commands.execute(id, args), line.set, read.next);
    const focus = nextHeld(onward);
    onward.replaceChildren(...(next === null ? [] : [next]));
    onward.hidden = next === null;
    focus();
    if (chosen && (chosen.series >= read.series.length || chosen.sample >= samplesOf(read.series[chosen.series]))) {
      chosen = null;
    }
    draw();
    showTable();
    const answered = said;
    name(chosen);
    if (answered) line.set(answered);
  });

  let hooked = false;
  const hook = () => {
    if (hooked) return;
    const graph = chart as unknown as {
      on?: (event: string, listener: (found: unknown) => void) => void;
      data?: { visible?: unknown }[];
    };
    if (typeof graph.on !== "function") return;
    hooked = true;
    graph.on("plotly_hover", (found) => {
      const point = (found as { points?: { curveNumber: number; pointNumber: number }[] }).points?.[0];
      if (point) name({ series: point.curveNumber, sample: point.pointNumber });
    });
    // A zoom box, a pan or the wheel: each axis it moved keeps its range, an axis given back to its whole range none.
    graph.on("plotly_relayout", (event) => {
      if (!scene || typeof event !== "object" || event === null) return;
      const changed = event as Record<string, unknown>;
      const touched = new Set<string>();
      for (const key of Object.keys(changed)) {
        const found = /^([xy]axis\d*)\.(range|autorange)/.exec(key);
        if (found) touched.add(found[1]);
      }
      if (touched.size === 0) return;
      for (const each of axesOf(scene)) {
        if (!touched.has(each.key)) continue;
        const range = laidOut(each.key);
        if (changed[`${each.key}.autorange`] === true || range === null) delete over.ranges[each.key];
        else over.ranges[each.key] = [unplaced(range[0], each.axis.scale), unplaced(range[1], each.axis.scale)];
      }
      keep();
    });
    // A key's entry clicked or double-clicked: the series it hid stay hidden through every read.
    graph.on("plotly_restyle", () => {
      if (!scene) return;
      const traces = graph.data ?? [];
      over.hidden = new Set(
        scene.series.filter((_each, index) => traces[index]?.visible === "legendonly").map((each) => each.id),
      );
      keep();
    });
    graph.on("plotly_doubleclick", () => fit());
    // A point clicked sends its key, where the scene names one, to the scene's write.
    graph.on("plotly_click", (found) => {
      const point = (found as { points?: { curveNumber: number; pointNumber: number }[] }).points?.[0];
      if (point) pickAt({ series: point.curveNumber, sample: point.pointNumber });
    });
  };

  // Send the key of a point to the scene's write: a click, or Enter on the point the keys chose.
  const pickAt = (at: { series: number; sample: number }): boolean => {
    const write = scene?.writes?.pick;
    const id = scene?.series[at.series]?.id;
    const key = id === undefined ? undefined : scene?.picks?.[id]?.[at.sample];
    if (!write || key === undefined || key === null) return false;
    workbench.server
      .write<unknown>(write, { ...(scene?.context ?? {}), key })
      .then((answer) => {
        // A write may answer a sentence the readout says, as the run a point showed.
        const text = typeof answer === "object" && answer !== null ? (answer as { said?: unknown }).said : undefined;
        if (typeof text === "string" && text !== "") {
          said = text;
          line.set(text);
        }
      })
      .catch((error: unknown) => workbench.views.refused(context.id, reasonOf(error)));
    return true;
  };

  chart.addEventListener("keydown", (event) => {
    if (!scene || scene.series.length === 0) return;
    if (event.key === "+" || event.key === "=" || event.key === "-" || event.key === "0") {
      event.preventDefault();
      if (event.key === "0") fit();
      else zoomBy(event.key === "-" ? 1 / ZOOM_STEP : ZOOM_STEP);
      return;
    }
    const at = chosen ?? { series: 0, sample: 0 };
    const count = samplesOf(scene.series[at.series]);
    const step = event.shiftKey ? 10 : 1;
    let next: { series: number; sample: number } | null = null;
    if (event.key === "ArrowRight") next = { ...at, sample: Math.min(count - 1, at.sample + (chosen ? step : 0)) };
    else if (event.key === "ArrowLeft") next = { ...at, sample: Math.max(0, at.sample - (chosen ? step : 0)) };
    else if (event.key === "Home") next = { ...at, sample: 0 };
    else if (event.key === "End") next = { ...at, sample: count - 1 };
    else if (event.key === "ArrowUp" || event.key === "ArrowDown") {
      const series = (at.series + (event.key === "ArrowDown" ? 1 : -1) + scene.series.length) % scene.series.length;
      next = { series, sample: Math.min(at.sample, samplesOf(scene.series[series]) - 1) };
    } else if (event.key === "Enter" && chosen) {
      if (pickAt(chosen)) event.preventDefault();
      return;
    } else if (event.key === "Escape") {
      chosen = null;
      line.set("");
      draw();
      return;
    }
    if (next === null) return;
    event.preventDefault();
    chosen = next;
    name(chosen);
    draw();
  });

  // While the cut this plot follows is dragged, read the plot again where it is (D6); once the drag
  // is over, written or not, read it where the cut stands.
  const stopMoving = onMoving((cut, at_nm) => {
    const follows = scene?.follows;
    if (!follows || cut !== follows.cut) return;
    void source.read(at_nm === null ? {} : { [follows.parameter]: at_nm });
  });
  const stopTheme = workbench.state.on("theme", () => draw());

  await source.read();
  await plotted;
  const follows = (scene as PlotScene | null)?.follows;
  const moving = follows ? movingAt(follows.cut) : undefined;
  if (follows && moving !== undefined) void source.read({ [follows.parameter]: moving });

  // An axis's two boxes: each end typed in the axis's own values, the other end kept as drawn, and the unit that ends
  // the axis's title in brackets beside the box.
  const axisFields = (each: AxisOf): Field[] => {
    const [, name, unit] = /^(.+) \(([^()]+)\)$/.exec(each.axis.label) ?? [undefined, each.axis.label, undefined];
    const range = rangeOf(each);
    const setEnd = (end: 0 | 1, value: number): void => {
      if (each.axis.scale === "log" && value <= 0) throw new Error("A log axis holds values above zero: value > 0.");
      const now = rangeOf(each);
      if (now === null) return;
      const next: [number, number] = end === 0 ? [value, now[1]] : [now[0], value];
      if (!(next[0] < next[1])) throw new Error("The axis runs from a lower value to a higher: from < to.");
      over.ranges[each.key] = next;
      keep();
      draw();
    };
    return ([0, 1] as const).map((end) => ({
      id: `axis:${each.key}:${end === 0 ? "low" : "high"}`,
      label: `${name}, ${end === 0 ? "from" : "to"}`,
      kind: "number",
      unit,
      value: range === null ? null : shown(range[end]),
      changed: over.ranges[each.key] === undefined ? undefined : "value",
      help: "The range the plot shows along this axis. A zoom, a pan and the wheel set it too.",
      set: (value) => setEnd(end, plainNumber(value)),
      reset: () => {
        delete over.ranges[each.key];
        keep();
        draw();
      },
    }));
  };

  return {
    resize() {
      const width = chart.clientWidth;
      const height = chart.clientHeight;
      if (width > 0 && height > 0 && (width !== size.width || height !== size.height)) draw();
    },
    probe() {
      return {
        draws,
        series: scene?.series.length ?? 0,
        points: scene?.series.reduce((total, each) => total + each.x.length, 0) ?? 0,
        follows: scene?.follows?.cut ?? null,
        table: tableShown,
        mode: over.mode,
        ranges: { ...over.ranges },
        hidden: [...over.hidden],
      };
    },
    properties(): Form {
      const sections: Form["sections"] = [
        {
          title: "Plot",
          fields: [
            {
              id: "table",
              label: "Table of values",
              kind: "toggle",
              value: tableShown,
              default: false,
              help: "Show the plotted values beside the plot, as the server writes them.",
              set: (value) => toggleTable(value === true),
            },
          ],
        },
      ];
      if (scene === null) return { sections };
      const many = scene.panels.length > 1;
      const entries = entriesOf(scene);
      if (entries.length > 0) {
        sections.push({
          title: "Series",
          fields: entries.map(
            (entry): Field => ({
              id: `series:${entry.ids[0]}`,
              label: many ? `${entry.label}, panel ${entry.panel + 1}` : entry.label,
              kind: "toggle",
              value: !entry.ids.every((id) => over.hidden.has(id)),
              default: true,
              help: "Show the series in the plot. A click on its entry in the key hides it too.",
              set: (value) => {
                for (const id of entry.ids) {
                  if (value === true) over.hidden.delete(id);
                  else over.hidden.add(id);
                }
                keep();
                draw();
              },
            }),
          ),
        });
      }
      for (const [index] of scene.panels.entries()) {
        sections.push({
          title: many ? `Axes, panel ${index + 1}` : "Axes",
          fields: axesOf(scene)
            .filter((each) => each.panel === index)
            .flatMap(axisFields),
        });
      }
      return { sections };
    },
    dispose() {
      stopMoving();
      stopTheme();
      source.dispose();
      Plotly.purge(chart);
    },
  };
}
