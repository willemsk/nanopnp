// The plot: Plotly draws the scene's chart as it is, its toolbar and hover label off, with the scene's table of values
// beside it (D8). A plot that follows a cut reads its source again while the cut is dragged, at the pointer's place
// (D6).
//
// A drag draws a zoom box, *Pan* or Shift with a drag moves the plot, the wheel zooms about the pointer, and a
// double click or *Fit* gives back the scene's range. Each panel's range, and the series its key hides, are kept
// for the browser tab through every read until *Fit* (WB-85). The plot copies as CSV and LaTeX and saves as PNG
// and SVG, drawn on white at twice its size (WB-112).

import Plotly from "plotly.js-dist-min";
import type { PlotScene } from "../../../src/scenes";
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
import {
  type AxisKey,
  colours,
  entriesOf,
  leastHeight,
  positioned,
  type Ranges,
  SAVED_COLOURS,
  SAVED_SCALE,
  unplaced,
  ZOOM_STEP,
} from "./axes";
import {
  type AxisOf,
  axesOf,
  blobOf,
  figure,
  type Over,
  plainNumber,
  pngOf,
  samplesOf,
  shown,
  table,
  textsOf,
} from "./figure";

/** The chart's keys, said in its title. */
const CHART_KEYS =
  "A drag zooms to a box, Shift and a drag pans, a double click fits. Arrows choose a point: left and right along a curve, up and down between curves. + and − zoom about it, 0 fits";

/** The key that picks, said in the title and the description of a chart whose points pick. */
const PICK_KEYS = "Enter selects the chosen point, as a click does.";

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
    const width = chart.clientWidth || 640;
    chart.style.minHeight = `${leastHeight(scene, width)}px`;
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
        { format: "svg", width, height, scale: SAVED_SCALE },
      );
      const drawn = blobOf(address);
      saveFile(format === "png" ? await pngOf(drawn) : drawn, fileName(scene.label, format));
    } catch (error) {
      workbench.notify(`Could not save the plot. ${reasonOf(error)}`);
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
          hint: "the table's columns, with unrounded values",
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
      if (each.axis.scale === "log" && value <= 0)
        throw new Error("A log axis can only show values above zero. Enter a larger number.");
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
      help: "The range shown along this axis. Zooming and panning change it too.",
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
              help: "Shows the plotted values beside the plot.",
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
              help: "Shows the series in the plot. Clicking its entry in the key does the same.",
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
