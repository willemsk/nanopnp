// The plot: Plotly draws the scene's chart as it is, one subplot per panel, its toolbar and hover label
// off, with the scene's table of values beside it (D8). A plot that follows a cut reads its source again
// while the cut is dragged, at the pointer's place (D6). Every number shown as text is the
// server's; the page computes the positions and the axis ticks alone (D3).

import type { Data, Layout } from "plotly.js-dist-min";
import Plotly from "plotly.js-dist-min";
import type { Cell, PlotAxis, PlotScene } from "../../../src/scenes";
import type { Form, ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { frame, readout, strip } from "../chrome";
import { movingAt, onMoving } from "../marks";
import { Source } from "../source";
import { reasonOf } from "../words";

const MARGIN = { l: 72, r: 16, t: 16, b: 52 };
/** The gap between two panels, as a fraction of a panel's height. */
const PANEL_GAP = 0.3;
const CURVE_WIDTH = 2;
const SQRT_TICKS = 5;
const BAND_ALPHA = 0.12;
const CHOSEN_PX = 10;

/** Where an axis of `scale` places a value: its root on a square-root axis, the value itself otherwise. */
const placed = (value: number | null, scale: PlotAxis["scale"]): number | null => {
  if (value === null || !Number.isFinite(value)) return null;
  return scale === "sqrt" ? Math.sign(value) * Math.sqrt(Math.abs(value)) : value;
};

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
/** The width a key beside the plot takes, at most, in CSS pixels. */
const KEY_PX = 140;

/**
 * Which bands' labels are drawn: from the left, each that stands clear of the last one drawn in its panel. Narrow
 * bands side by side would print their labels over one another.
 */
function bandLabels(scene: PlotScene, width: number, keyed: boolean): boolean[] {
  const room = Math.max(1, width - MARGIN.l - MARGIN.r - (keyed ? KEY_PX : 0));
  const spans = scene.panels.map((panel, index) =>
    extent(
      [
        ...scene.series.filter((each) => each.panel === index).flatMap((each) => each.x),
        ...scene.bands.filter((band) => band.panel === index).flatMap((band) => band.x),
      ].map((value) => placed(value, panel.x.scale)),
    ),
  );
  const last = scene.panels.map(() => Number.NEGATIVE_INFINITY);
  const lastHalf = scene.panels.map(() => 0);
  return scene.bands.map((band) => {
    const span = spans[band.panel];
    const scale = scene.panels[band.panel].x.scale;
    const x0 = placed(band.x[0], scale);
    const x1 = placed(band.x[1], scale);
    if (span === null || x0 === null || x1 === null) return false;
    const perUnit = room / Math.max(span[1] - span[0], Number.MIN_VALUE);
    const centre = ((x0 + x1) / 2 - span[0]) * perUnit;
    const half = ((band.short || band.label || band.title).length * LABEL_CHAR_PX) / 2;
    if (centre - half < last[band.panel] + lastHalf[band.panel] + LABEL_GAP_PX) return false;
    last[band.panel] = centre;
    lastHalf[band.panel] = half;
    return true;
  });
}

/** The colours of the plot from the theme's tokens. */
function colours(): { background: string; ink: string; grid: string; font: string } {
  const style = getComputedStyle(document.documentElement);
  const token = (name: string, fallback: string) => style.getPropertyValue(name).trim() || fallback;
  return {
    background: token("--canvas-plot", "#ffffff"),
    ink: token("--canvas-plot-ink", "#16181d"),
    grid: token("--line", "#d9dce3"),
    font: token("--font-ui", "sans-serif"),
  };
}

/** One axis's layout: a square-root axis plots the root, ticked at the roots in the axis's own values. */
function axisLayout(axis: PlotAxis, values: (number | null)[], ink: string, grid: string): Record<string, unknown> {
  const base: Record<string, unknown> = {
    title: { text: axis.label },
    color: ink,
    gridcolor: grid,
    linecolor: ink,
    zeroline: false,
    fixedrange: true,
    automargin: true,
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
    const span = axis.range ?? extent(values) ?? [0, 1];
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

/** The plot's Plotly figure: its traces and its layout, at the body's size. */
function figure(
  scene: PlotScene,
  width: number,
  height: number,
  chosen: { series: number; sample: number } | null,
): { data: Data[]; layout: Partial<Layout> } {
  const { background, ink, grid, font } = colours();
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
      mode: each.marks ? "lines+markers" : "lines",
      name: each.label,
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
      connectgaps: false,
      hoverinfo: "none",
    };
  });
  const shapes: Record<string, unknown>[] = [];
  const keys = keyed.reduce((count, each) => count + each.size, 0) > 1;
  const labelled = bandLabels(scene, width, keys);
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
      label: {
        text: labelled[at] ? band.short || band.label || band.title : "",
        textposition: "top center",
        font: { color: ink },
      },
    });
  }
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
      // Level, beside the line's foot, inside the plot: along the line at its head the words ran past the
      // plot's top.
      label: {
        text: rule.title,
        textposition: "start",
        textangle: 0,
        xanchor: "left",
        yanchor: "bottom",
        font: { color: ink },
      },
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
  const layout: Record<string, unknown> = {
    width,
    height,
    margin: MARGIN,
    paper_bgcolor: background,
    plot_bgcolor: background,
    font: { color: ink, family: font },
    // A plot of two series or more keys them in each of its panels, a panel of one series too (WB-85).
    showlegend: keys,
    dragmode: false,
    hovermode: "closest",
    shapes,
  };
  // The panels stand one above the other, a gap of 0.3 of a panel's height between them; each key stands at
  // the top of its panel, on its right.
  const tall = 1 / (panels.length + PANEL_GAP * (panels.length - 1));
  panels.forEach((panel, index) => {
    const mine = scene.series.filter((each) => each.panel === index);
    const top = 1 - index * tall * (1 + PANEL_GAP);
    const end = suffix(index);
    layout[`xaxis${end}`] = {
      ...axisLayout(
        panel.x,
        mine.flatMap((each) => each.x),
        ink,
        grid,
      ),
      anchor: `y${end}`,
    };
    layout[`yaxis${end}`] = {
      ...axisLayout(
        panel.y,
        mine.flatMap((each) => each.y),
        ink,
        grid,
      ),
      anchor: `x${end}`,
      domain: [Math.max(0, top - tall), top],
    };
    layout[`legend${end}`] = {
      itemclick: false,
      itemdoubleclick: false,
      x: 1.02,
      xanchor: "left",
      y: top,
      yanchor: "top",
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

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, top, bottom } = frame(element, "plot");
  const line = readout();
  bottom.append(line.element);
  const chart = document.createElement("div");
  chart.className = "np-views-chart";
  chart.tabIndex = 0;
  chart.setAttribute("role", "application");
  chart.setAttribute("aria-roledescription", "plot");
  chart.title = "Arrows choose a point: left and right along a curve, up and down between curves";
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
  body.append(chart, notes, holder);

  let scene: PlotScene | null = null;
  let chosen: { series: number; sample: number } | null = null;
  let size = { width: 0, height: 0 };
  let draws = 0;
  let plotted: Promise<unknown> = Promise.resolve();

  const name = (at: { series: number; sample: number } | null) => {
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
    const shown = scene;
    const width = chart.clientWidth || 640;
    const height = chart.clientHeight || 360;
    size = { width, height };
    const { data, layout } = figure(shown, width, height, chosen);
    plotted = plotted
      .then(() =>
        Plotly.react(chart, data, layout, {
          displayModeBar: false,
          displaylogo: false,
          doubleClick: false,
          scrollZoom: false,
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

  const tools = strip("Plot tools", [
    {
      id: "table",
      icon: "table",
      label: "Table",
      pressed: tableShown,
      run: () => toggleTable(!tableShown),
    },
  ]);
  top.append(tools.element);

  const toggleTable = (shown: boolean) => {
    tableShown = shown;
    workbench.state.set(saved, shown);
    tools.set("table", shown);
    holder.hidden = !shown;
    if (shown) showTable();
    else holder.replaceChildren();
    draw();
    workbench.views.changed(context.id);
  };

  const source = new Source<"read", PlotScene>(workbench, context, "read", (read) => {
    scene = read;
    chart.setAttribute("aria-label", read.label);
    notes.textContent = read.notes.join(" ");
    notes.hidden = read.notes.length === 0;
    if (chosen && (chosen.series >= read.series.length || chosen.sample >= samplesOf(read.series[chosen.series]))) {
      chosen = null;
    }
    draw();
    showTable();
    name(chosen);
  });

  let hooked = false;
  const hook = () => {
    if (hooked) return;
    const graph = chart as unknown as { on?: (event: string, listener: (found: unknown) => void) => void };
    if (typeof graph.on !== "function") return;
    hooked = true;
    graph.on("plotly_hover", (found) => {
      const point = (found as { points?: { curveNumber: number; pointNumber: number }[] }).points?.[0];
      if (point) name({ series: point.curveNumber, sample: point.pointNumber });
    });
  };

  chart.addEventListener("keydown", (event) => {
    if (!scene || scene.series.length === 0) return;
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
      };
    },
    properties(): Form {
      return {
        sections: [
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
        ],
      };
    },
    dispose() {
      stopMoving();
      stopTheme();
      source.dispose();
      Plotly.purge(chart);
    },
  };
}
