// The plot's figure for Plotly, one subplot per panel, and the scene's table of values beside it (D8). Every number shown
// as text is the server's (D3).

import type { Data, Layout } from "plotly.js-dist-min";
import type { Cell, PlotAxis, PlotScene } from "../../../src/scenes";
import {
  type AxisKey,
  across,
  axisLayout,
  BAND_ALPHA,
  BAND_NAME_PX,
  BANDED_TOP_PX,
  bandLabels,
  CHOSEN_PX,
  type Colours,
  CURVE_WIDTH,
  colours,
  faded,
  LABEL_CHAR_PX,
  LABEL_LIFT_PX,
  MARGIN,
  NARROW_PX,
  PANEL_GAP,
  placed,
  type Ranges,
  suffix,
  underKeys,
} from "./axes";

type Drawn = PlotScene["series"][number];

/** The opacity of a muted series, a curve of what is not applied. */
const MUTED_OPACITY = 0.35;

/** A series' samples the table holds: a stepped one's last x only closes its last interval. */
export const samplesOf = (each: Drawn): number => (each.steps ? each.x.length - 1 : each.x.length);

/** The texts of one sample, `[x, y]`, from the scene's table, the server's. */
export function textsOf(scene: PlotScene, series: number, sample: number): [string, string] {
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
export interface Over {
  ranges: Ranges;
  titles: Record<string, string>;
  hidden: Set<string>;
  mode: "zoom" | "pan";
}

/**
 * The plot's Plotly figure: its traces and its layout, at the body's size, in the theme's colours or those
 * `painted` gives.
 */
export function figure(
  scene: PlotScene,
  width: number,
  height: number,
  chosen: { series: number; sample: number } | null,
  over: Over,
  painted?: Colours,
): { data: Data[]; layout: Partial<Layout> } {
  const { background, ink, grid, font } = painted ?? colours();
  const panels = scene.panels;
  // Each panel has its own key under it, or over it, and a series of one label, colour and dash is keyed once in it.
  const under = underKeys(scene, width);
  const keyed = panels.map(() => new Set<string>());
  const data = scene.series.map((each) => {
    const panel = panels[each.panel];
    const key = `${each.label}\u0000${each.colour}\u0000${each.dash.join(",")}`;
    const first = !keyed[each.panel].has(key);
    keyed[each.panel].add(key);
    return {
      type: "scatter",
      mode: each.joined === false ? "markers" : each.marks ? "lines+markers" : "lines",
      // A joined name, as four curves in one, takes a line for each.
      name: under?.[each.panel].names.get(each.label) ?? each.label.replaceAll("; ", ";<br>"),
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
  const lifted = width < NARROW_PX && under === null;
  const labelled = bandLabels(scene, width, over.ranges);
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
  const named = scene.banded ? new Set(scene.bands.filter((_, at) => labelled[at] !== null).map((b) => b.panel)) : null;
  if (named) {
    // On a line of its own over the bands' labels, from the panel's left edge: its words do not fit left of the panel.
    for (const panel of named) {
      annotations.push({
        text: scene.banded,
        showarrow: false,
        xref: `x${suffix(panel)} domain`,
        yref: `y${suffix(panel)} domain`,
        x: 0,
        y: 1,
        xanchor: "left",
        yanchor: "bottom",
        yshift: LABEL_LIFT_PX + BAND_NAME_PX,
        borderpad: 0,
        font: { color: ink },
      });
    }
  }
  const { room, spans } = across(scene, width, over.ranges);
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
  const top = named?.size
    ? BANDED_TOP_PX + BAND_NAME_PX
    : annotations.length > 0 || (lifted && keys)
      ? BANDED_TOP_PX
      : MARGIN.t;
  // The key of the last panel stands in the plot's foot, under the axis's numbers and its name.
  const foot = MARGIN.b + (under?.at(-1)?.height ?? 0);
  const layout: Record<string, unknown> = {
    width,
    height,
    margin: { ...MARGIN, t: top, b: foot },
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
  // narrow plot's keys stand in it. Each key stands under its panel, or over its top in one row where the scene puts it
  // above or a narrow plot keys one a panel.
  const gap = lifted && keys ? 2 * PANEL_GAP : PANEL_GAP;
  const inner = Math.max(1, height - top - foot);
  // What stands between a panel over its key and the next one: its axis's words, its key and the next one's labels.
  const between = (under ?? []).slice(0, -1).map((key) => (MARGIN.b + key.height + top) / inner);
  const taken = between.reduce((sum, each) => sum + each, 0);
  const tall =
    under === null
      ? 1 / (panels.length + gap * (panels.length - 1))
      : Math.max(1 / inner, (1 - taken) / Math.max(1, panels.length));
  panels.forEach((panel, index) => {
    const mine = scene.series.filter((each) => each.panel === index);
    const head =
      under === null
        ? 1 - index * tall * (1 + gap)
        : 1 - index * tall - between.slice(0, index).reduce((sum, each) => sum + each, 0);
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
        tall * inner,
      ),
      anchor: `x${end}`,
      domain: [Math.max(0, head - tall), head],
    };
    layout[`legend${end}`] = {
      // A click hides or shows the entry's series, a double click shows it alone (WB-85).
      itemclick: "toggle",
      itemdoubleclick: "toggleothers",
      ...(under !== null
        ? {
            // In rows from the panel's left edge, or in a narrow plot from the plot's own, over its whole width and each
            // entry on a line of its own. Placed by the plot's container, a key would take a margin beside the panels.
            ...(under[index].rows
              ? { orientation: "h", traceorder: "normal", x: 0 }
              : { x: -MARGIN.l / Math.max(1, width - MARGIN.l - MARGIN.r), tracegroupgap: 0 }),
            xanchor: "left",
            y: Math.max(-2, head - tall - MARGIN.b / inner),
            yanchor: "top",
          }
        : { orientation: "h", x: 0, xanchor: "left", y: head, yanchor: "bottom" }),
    };
  });
  return { data: data as unknown as Data[], layout: layout as Partial<Layout> };
}

/** The scene's table: a header of its columns, a row per sample, each cell the server's text. */
export function table(scene: PlotScene): HTMLTableElement {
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
export interface AxisOf {
  key: AxisKey;
  axis: PlotAxis;
  panel: number;
  letter: "x" | "y";
}

/** The plot's axes, each panel's x then its y. */
export function axesOf(scene: PlotScene): AxisOf[] {
  return scene.panels.flatMap((panel, index) =>
    (["x", "y"] as const).map((letter) => ({
      key: `${letter}axis${suffix(index)}`,
      axis: panel[letter],
      panel: index,
      letter,
    })),
  );
}

/** A data address's bytes as a blob: decoded from base64 where it says so, else from its escaped text. */
export function blobOf(address: string): Blob {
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

// The page's text font as a rule that an SVG carries: a picture drawn from an SVG reaches no font of the page. Where
// the font cannot be read, the picture takes the next face of its text's list.
async function fontRule(): Promise<string> {
  try {
    const answer = await fetch(new URL("fonts/InterVariable.woff2", document.baseURI), { credentials: "same-origin" });
    if (!answer.ok) return "";
    const bytes = await answer.blob();
    const address = await new Promise<string>((done, failed) => {
      const reader = new FileReader();
      reader.onload = () => done(String(reader.result));
      reader.onerror = () => failed(reader.error);
      reader.readAsDataURL(bytes);
    });
    return `<style>@font-face{font-family:"Inter";font-weight:100 900;src:url("${address}") format("woff2");}</style>`;
  } catch {
    return "";
  }
}

/** An SVG picture drawn as a PNG of its own size, its text in the page's font. */
export async function pngOf(svg: Blob): Promise<Blob> {
  const text = await svg.text();
  const inside = text.indexOf(">", text.indexOf("<svg")) + 1;
  const own = new Blob([text.slice(0, inside), await fontRule(), text.slice(inside)], { type: "image/svg+xml" });
  const address = URL.createObjectURL(own);
  try {
    const image = new Image();
    image.src = address;
    await image.decode();
    const canvas = new OffscreenCanvas(image.naturalWidth, image.naturalHeight);
    const painter = canvas.getContext("2d");
    if (painter === null) throw new Error("The browser could not draw the picture.");
    painter.drawImage(image, 0, 0);
    return await canvas.convertToBlob({ type: "image/png" });
  } finally {
    URL.revokeObjectURL(address);
  }
}

/** A typed number: the text the user committed, refused in words where it is not a finite number. */
export function plainNumber(value: unknown): number {
  if (typeof value === "number" && Number.isFinite(value)) return value;
  const number = typeof value === "string" && value.trim() !== "" ? Number(value) : Number.NaN;
  if (!Number.isFinite(number)) throw new Error("Write a number, as 2.5 or 1e-3.");
  return number;
}

/** A value in six figures, as a range's box shows it. */
export const shown = (value: number): number => Number(value.toPrecision(6));
