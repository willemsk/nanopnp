// VER-103 (f), (k), (u) and (x), VER-118 (p) and VER-125 (i), on the page's side: the shared plot over the gallery's recorded
// scenes.

import { beforeEach, expect, onTestFinished, test } from "vitest";
import { commands, userEvent } from "vitest/browser";
import type { PlotScene } from "../../src/scenes";
import { type Answers, answersOf } from "../answers";
import { drag, press, saved, scheme } from "../browser";
import { type Mounted, mountView } from "../mount";
import {
  all,
  copied,
  csvRows,
  eventually,
  latex,
  leadsOn,
  NEXT,
  one,
  pixels,
  pointerAway,
  pressTool,
  probeOf,
  TOPIC,
  tool,
  walkExports,
} from "./helpers";

const CUT = "gallery/cut?cut=c1&quantity=potential";
const IV = "gallery/chart?which=iv";
const WHEEL_DELTA_PX = -240;

type Range = [number, number];
type AxisName = "xaxis" | "yaxis";

interface Trace {
  name: string;
  x: ArrayLike<number>;
  y: ArrayLike<number | null>;
  opacity?: number;
  visible?: boolean | "legendonly";
  line?: { shape?: string };
}

interface AxisLayout {
  range: Range;
  _offset: number;
  _length: number;
}

/** Plotly's own element, what it was given and what it laid out. */
interface Graph extends HTMLElement {
  data: Trace[];
  layout: Record<string, unknown> & { paper_bgcolor: string };
  _fullLayout: { width: number; height: number; xaxis: AxisLayout; yaxis: AxisLayout };
}

interface Probe {
  draws: number;
  ranges: Partial<Record<AxisName, Range>>;
  hidden: string[];
}

let answers: Answers;
beforeEach(async () => {
  await pointerAway();
  answers = await answersOf("gallery/solved");
});

const sceneOf = (read: string): PlotScene => answers[read] as PlotScene;
const plot = (source: string, subject: Record<string, string> = {}): Promise<Mounted> =>
  mountView("views:plot", { source: `gallery/${source}`, ...subject }, answers);
const cut = (): Promise<Mounted> => plot("cut", { quantity: "potential", cut: "c1" });
const probe = (view: Mounted): Probe => probeOf<Probe>(view);
const graph = (view: Mounted): Graph => one<Graph>(view, ".js-plotly-plot");
const laidOut = (view: Mounted, axis: AxisName = "xaxis"): Range => [...graph(view)._fullLayout[axis].range];
/** A trace's values, null where it has none, as the scene writes them. */
const values = (trace: Trace): (number | null)[] =>
  Array.from(trace.y, (y) => (y === null || Number.isNaN(y) ? null : y));

/** Do `act`, and wait for the draw that follows. */
async function drew(view: Mounted, act: () => unknown): Promise<void> {
  const { draws } = probe(view);
  await act();
  await eventually(() => probe(view).draws).toBeGreaterThan(draws);
}
const pressed = (view: Mounted, id: string): Promise<void> => drew(view, () => press(() => tool(view, id)));

const near = (found: number, expected: number, within: number): void => {
  expect(Math.abs(found - expected), `${found} is not ${expected}`).toBeLessThanOrEqual(within);
};

// -- (f), (k): what is drawn ----------------------------------------------------------------------------------------

test("test_ver103_f_the_plot_along_the_cut_holds_the_librarys_cutline", async () => {
  const view = await cut();
  const [series] = sceneOf(CUT).series;
  const [trace] = graph(view).data;
  expect(Array.from(trace.x)).toEqual(series.x);
  expect(values(trace)).toEqual(series.y);
});

/** Show the plot's table of values; return its rows' cells, each its value whole and its text. */
async function tabled(view: Mounted): Promise<{ value: number | null; text: string | null }[][]> {
  await press(() => tool(view, "table"));
  await eventually(() => all(view, ".np-views-plot-table tbody tr").length).toBeGreaterThan(0);
  return all(view, ".np-views-plot-table tbody tr").map((row) =>
    [...row.querySelectorAll("td")].map((cell) => ({
      value: cell.dataset.value === undefined ? null : Number(cell.dataset.value),
      text: cell.textContent,
    })),
  );
}

test("test_ver103_f_the_cuts_table_holds_the_same_values_in_the_servers_text", async () => {
  const view = await cut();
  const cells = await tabled(view);
  expect(cells).toEqual(sceneOf(CUT).table.rows);
  const [trace] = graph(view).data;
  expect(cells.map((row) => row[0].value)).toEqual(Array.from(trace.x));
  expect(cells.map((row) => row[1].value)).toEqual(values(trace));
});

/** The texts of the ticks drawn along each axis of each panel, by the axis's name in the layout. */
function ticks(view: Mounted): Record<string, (string | null)[]> {
  const found: Record<string, (string | null)[]> = {};
  for (const panel of graph(view).querySelectorAll(".cartesianlayer .subplot")) {
    const [x, y] = ([...panel.classList].find((name) => name !== "subplot") ?? "").split("y");
    const texts = (axis: string): (string | null)[] =>
      [...panel.querySelectorAll(`.${axis}axislayer-above .${axis}tick text`)].map((each) => each.textContent);
    found[x.replace("x", "xaxis")] = texts("x");
    found[`yaxis${y}`] = texts("y");
  }
  return found;
}

test("test_ver103_f_a_square_root_axis_is_ticked_in_its_own_units", async () => {
  const view = await plot("chart", { which: "electrolyte" });
  const { panels } = sceneOf("gallery/chart?which=electrolyte");
  const found = panels.flatMap((panel, index) =>
    (["x", "y"] as const)
      .filter((axis) => panel[axis].scale === "sqrt")
      .map((axis) => `${axis}axis${index === 0 ? "" : index + 1}`),
  );
  expect(found.length).toBeGreaterThan(0);
  const drawn = ticks(view);
  for (const name of found) {
    const { tickvals, ticktext } = graph(view).layout[name] as { tickvals: number[]; ticktext: string[] };
    const own = ticktext.map((text) => Number(text.replace("−", "-")));
    expect(own.length).toBeGreaterThanOrEqual(2);
    expect(tickvals).toHaveLength(own.length);
    for (const [at, value] of own.entries()) {
      const root = Math.sign(value) * Math.sqrt(Math.abs(value));
      near(tickvals[at], root, Math.max(1e-12 * Math.abs(root), 1e-12));
    }
    expect(drawn[name].length).toBeGreaterThan(0);
    expect(ticktext).toEqual(expect.arrayContaining(drawn[name]));
  }
});

test("test_ver103_k_a_stepped_series_is_drawn_flat_over_each_interval", async () => {
  const view = await plot("steps");
  const [series] = sceneOf("gallery/steps").series;
  expect(series.steps).toBe(true);
  expect(series.y.at(-1)).toBeNull();
  const [trace] = graph(view).data;
  expect(trace.line?.shape).toBe("hv");
  expect(Array.from(trace.x)).toEqual(series.x);
  // Each value holds from its x to the next; the last interval's value stands at its closing x.
  expect(values(trace)).toEqual([...series.y.slice(0, -1), series.y.at(-2)]);
});

test("test_ver103_k_a_stepped_series_table_has_a_row_per_interval", async () => {
  const view = await plot("steps");
  const [series] = sceneOf("gallery/steps").series;
  const cells = await tabled(view);
  expect(cells.map((row) => row[0].value)).toEqual(series.x.slice(0, -1));
  expect(cells.map((row) => row[1].value)).toEqual(series.y.slice(0, -1));
});

test("test_ver118_p_a_muted_series_is_drawn_faded_and_its_key_says_not_applied", async () => {
  const view = await plot("chart", { which: "muted" });
  const { series } = sceneOf("gallery/chart?which=muted");
  const labels = (muted: boolean): string[] =>
    series.filter((each) => Boolean(each.muted) === muted).map((each) => each.label);
  // A joined name takes a line for each curve.
  const inOne = (name: string | null | undefined): string => (name ?? "").replace(/<br>|\s/g, "");
  const faded = new Map(graph(view).data.map((trace) => [inOne(trace.name), trace.opacity ?? 1]));
  const keyed = new Map(
    [...graph(view).querySelectorAll(".legend .traces")].map((entry) => [
      inOne(entry.querySelector(".legendtext")?.textContent),
      Number(getComputedStyle(entry.querySelector(".layers") ?? entry).opacity),
    ]),
  );
  expect(labels(true).length).toBeGreaterThan(0);
  for (const label of labels(true)) {
    expect(label).toMatch(/not applied$/);
    expect(faded.get(inOne(label))).toBeCloseTo(0.35, 9);
    expect(keyed.get(inOne(label))).toBeLessThan(1);
  }
  for (const label of labels(false)) expect(faded.get(inOne(label))).toBe(1);
});

test("test_ver125_o_a_rules_words_are_whole_beside_its_line_and_left_of_one_near_the_edge", async () => {
  // A shape's own label is cut at the plot's edge: *Operating c, 1000 mol m⁻³* lost its unit.
  const [rule] = sceneOf("gallery/chart?which=electrolyte").rules;
  const words = `${rule.title}, and as many words again as a long unit takes`;
  rule.title = words;
  const standing = async (x: number): Promise<{ text: DOMRect; line: DOMRect; whole: boolean }> => {
    rule.x = x;
    const view = await plot("chart", { which: "electrolyte" });
    const text = [...graph(view).querySelectorAll<SVGElement>(".annotation-text")].find(
      (each) => each.textContent === words,
    );
    if (text === undefined) throw new Error("the plot holds no words of the rule");
    const line = one<SVGElement>(view, ".shapelayer path[style*='dasharray']");
    return {
      text: text.getBoundingClientRect(),
      line: line.getBoundingClientRect(),
      whole: text.closest("[clip-path]") === null,
    };
  };
  const [low, high] = sceneOf("gallery/chart?which=electrolyte").panels[0].x.range as Range;
  const near = await standing(low + 0.01 * (high - low));
  expect(near.whole).toBe(true);
  expect(near.text.left).toBeGreaterThanOrEqual(near.line.left - 1);
  const far = await standing(low + 0.98 * (high - low));
  expect(far.whole).toBe(true);
  expect(far.text.right).toBeLessThanOrEqual(far.line.right + 1);
});

test("test_ver125_o_a_low_panels_long_title_folds_and_stays_on_the_plot_under_the_text_spacing", async () => {
  // *potential φ, section average (mV)* over a panel 170 px high lost its unit at 1440 px, and more at 200 %.
  const title = "potential φ, section average (mV)";
  sceneOf(CUT).panels[0].y.label = title;
  const style = document.createElement("style");
  style.textContent = "* { letter-spacing: 0.12em !important; word-spacing: 0.16em !important; }";
  document.head.append(style);
  onTestFinished(() => style.remove());
  const view = await mountView(
    "views:plot",
    { source: "gallery/cut", quantity: "potential", cut: "c1" },
    answers,
    [640, 300],
  );
  const drawn = one<SVGElement>(view, ".g-ytitle text");
  expect([...drawn.querySelectorAll("tspan.line")].map((each) => each.textContent).join(" ")).toBe(title);
  const [words, sheet] = [drawn, one<SVGElement>(view, ".main-svg")].map((each) => each.getBoundingClientRect());
  for (const side of ["top", "left"] as const) expect(words[side]).toBeGreaterThanOrEqual(sheet[side]);
  expect(words.bottom).toBeLessThanOrEqual(sheet.bottom);
});

test("test_ver125_o_a_view_lower_than_its_panels_scrolls_to_them_and_to_the_notes", async () => {
  // At 320 px the notes left a section plot's two panels some 40 px each, one's title over the other's.
  const scene = sceneOf(CUT);
  scene.panels.push(structuredClone(scene.panels[0]));
  scene.series.push({ ...structuredClone(scene.series[0]), panel: 1 });
  scene.notes = ["The current is read through sections between the membrane's faces. ".repeat(4)];
  const view = await mountView(
    "views:plot",
    { source: "gallery/cut", quantity: "potential", cut: "c1" },
    answers,
    [300, 380],
  );
  expect(one(view, ".np-views-chart").clientHeight).toBeGreaterThanOrEqual(2 * 180);
  const body = one(view, ".np-views-body");
  body.scrollTop = body.scrollHeight;
  const [notes, edge] = [one(view, ".np-views-notes"), body].map((each) => each.getBoundingClientRect());
  expect(notes.bottom).toBeLessThanOrEqual(edge.bottom + 1);
  expect(body.scrollWidth).toBeLessThanOrEqual(body.clientWidth);
  // The key of one entry stands over its panel, which keeps the width; no axis's title lies on its numbers.
  for (const [n, axis] of ["y", "y2"].entries()) {
    const title = one<SVGElement>(view, `.g-${axis}title text`).getBoundingClientRect();
    const numbers = all<SVGElement>(view, `.${axis}tick text`);
    expect(numbers.length).toBeGreaterThan(0);
    for (const each of numbers) expect(each.getBoundingClientRect().left).toBeGreaterThanOrEqual(title.right - 1);
    const key = one<SVGElement>(view, `.legend${n === 0 ? "" : n + 1}`).getBoundingClientRect();
    const panel = all<SVGElement>(view, ".draglayer .nsewdrag")[n].getBoundingClientRect();
    expect(key.bottom).toBeLessThanOrEqual(panel.top + 6);
    expect(panel.width).toBeGreaterThan(120);
  }
});

test("test_ver125_o_a_wide_plots_key_stands_in_a_row_under_its_axis_and_takes_no_width", async () => {
  const scene = sceneOf(IV);
  scene.series = [0, 1].map((at) => ({
    ...structuredClone(scene.series[0]),
    id: `own-${at}`,
    label: ["Residual", "Relative update"][at],
    colour: ["#1f77b4", "#d62728"][at],
  }));
  const view = await mountView("views:plot", { source: "gallery/chart", which: "iv" }, answers, [800, 400]);
  await eventually(() => all(view, ".legend .traces").length).toBe(2);
  const panel = one<SVGElement>(view, ".draglayer .nsewdrag").getBoundingClientRect();
  const sheet = one(view, ".np-views-chart").getBoundingClientRect();
  const key = one<SVGElement>(view, ".legend").getBoundingClientRect();
  expect(panel.width).toBeGreaterThan(600);
  for (const word of [".xtick text", ".g-xtitle text"].flatMap((each) => all<SVGElement>(view, each)))
    expect(word.getBoundingClientRect().bottom).toBeLessThanOrEqual(key.top + 2);
  expect(key.bottom).toBeLessThanOrEqual(sheet.bottom + 1);
  const [first, second] = all<SVGElement>(view, ".legend .traces").map((each) => each.getBoundingClientRect());
  expect(Math.abs(first.top - second.top)).toBeLessThanOrEqual(1);
  expect(second.left).toBeGreaterThanOrEqual(first.right - 1);
});

test.each([1, 2])(
  "test_ver125_o_a_narrow_plot_of_several_curves_has_its_key_under_each_of_%i_panels",
  async (count) => {
    // Beside the panel, a key of two joined names left the curves of a plot 300 px wide next to no width.
    const scene = sceneOf(IV);
    scene.panels = Array.from({ length: count }, () => structuredClone(scene.panels[0]));
    scene.series = (count === 1 ? [0, 0] : [0, 0, 1, 1]).map((panel, at) => ({
      ...structuredClone(scene.series[0]),
      id: `own-${at}`,
      label: ["one", "a name of a curve that is longer than one line of the key", "two; three", "four"][at],
      colour: ["#1f77b4", "#d62728", "#2ca02c", "#9467bd"][at],
      panel,
    }));
    const view = await mountView("views:plot", { source: "gallery/chart", which: "iv" }, answers, [300, 200]);
    const chart = one(view, ".np-views-chart");
    await eventually(() => all(view, ".legend .traces, .legend2 .traces").length).toBe(2 * count);
    const [body, sheet] = [one(view, ".np-views-body"), chart.getBoundingClientRect()];
    expect(body.scrollHeight).toBeGreaterThan(body.clientHeight);
    expect(body.scrollWidth).toBeLessThanOrEqual(body.clientWidth);
    const panels = all<SVGElement>(view, ".draglayer .nsewdrag").map((each) => each.getBoundingClientRect());
    const keys = [".legend", ".legend2"]
      .slice(0, count)
      .map((each) => one<SVGElement>(view, each).getBoundingClientRect());
    for (const [at, panel] of panels.entries()) {
      expect(panel.height).toBeGreaterThanOrEqual(160);
      // The plot's whole width less its axis's numbers and name.
      expect(panel.width).toBeGreaterThan(180);
      const words = [`.x${at === 0 ? "" : 2}tick text`, `.g-x${at === 0 ? "" : 2}title text`];
      for (const word of words.flatMap((each) => all<SVGElement>(view, each)))
        expect(word.getBoundingClientRect().bottom).toBeLessThanOrEqual(keys[at].top + 2);
      expect(keys[at].bottom).toBeLessThanOrEqual((panels[at + 1]?.top ?? sheet.bottom) + 1);
    }
    for (const text of all<SVGElement>(view, ".legendtext")) {
      expect(text.getBoundingClientRect().right).toBeLessThanOrEqual(sheet.right);
    }
  },
);

test("test_ver125_o_an_axis_writes_a_power_of_ten_and_its_boxes_hold_their_unit_beside_them", async () => {
  // Plotly's own way writes 1.5 × 10⁻¹⁵ as *1.5f* and 20 000 as *20k*, which beside a unit read as its prefix.
  const chart = sceneOf("gallery/chart?which=iv");
  const own = chart.series.map((each) => [...each.y]);
  chart.panels[0].y.range = null;
  const ticksAt = async (factor: number): Promise<string[]> => {
    for (const [at, each] of chart.series.entries())
      each.y = own[at].map((value) => (value === null ? null : value * factor));
    const view = await plot("chart", { which: "iv" });
    const texts = graph(view).querySelectorAll(".yaxislayer-above .ytick text");
    return [...texts].map((each) => (each.textContent ?? "").replaceAll("\u200b", ""));
  };
  expect(await ticksAt(1e-15)).toContain("1.5×10−15");
  expect(await ticksAt(1e4)).toContain("15000");
  const view = await plot("chart", { which: "iv" });
  const axes = view.handle.properties?.()?.sections.find((each) => each.title === "Axes")?.fields ?? [];
  expect(axes.map((each) => [each.label, each.unit])).toEqual([
    ["bias, from", "mV"],
    ["bias, to", "mV"],
    ["current, from", "nA"],
    ["current, to", "nA"],
  ]);
});

test("test_ver125_o_a_joined_name_of_a_plots_key_takes_a_line_for_each_curve", async () => {
  const chart = sceneOf("gallery/chart?which=iv");
  chart.series = [0, 1].map((at) => ({ ...chart.series[0], id: `own-${at}`, label: ["one", "two; three; four"][at] }));
  const view = await plot("chart", { which: "iv" });
  const lines = (entry: Element): (string | null)[] =>
    [...entry.querySelectorAll("tspan.line")].map((each) => each.textContent);
  await eventually(() => all<Element>(view, ".legend .legendtext").map(lines)).toEqual([
    [],
    ["two;", "three;", "four"],
  ]);
});

// -- (u): the zoom, the pan and the key -----------------------------------------------------------------------------

/** The box of the plot's panel, in the window's pixels. */
function area(view: Mounted): { left: number; top: number; width: number; height: number } {
  const { left, top } = graph(view).getBoundingClientRect();
  const { xaxis, yaxis } = graph(view)._fullLayout;
  return { left: left + xaxis._offset, top: top + yaxis._offset, width: xaxis._length, height: yaxis._length };
}
/** The point of the panel at these shares of its width and its height. */
function at(view: Mounted, across: number, down: number): { x: number; y: number } {
  const { left, top, width, height } = area(view);
  return { x: left + across * width, y: top + down * height };
}

/** Open the plot along the cut, fitted and with its drag drawing a box. */
async function fitted(): Promise<{ view: Mounted; x0: Range; y0: Range }> {
  const view = await cut();
  await pressed(view, "fit");
  await pressed(view, "zoom-box");
  return { view, x0: laidOut(view), y0: laidOut(view, "yaxis") };
}
const kept = (view: Mounted, axis: AxisName = "xaxis"): Promise<void> =>
  eventually(() => probe(view).ranges[axis]).toBeDefined();

test("test_ver103_u_a_drag_across_a_plot_zooms_its_panel_to_the_box_drawn", async () => {
  const { view, x0, y0 } = await fitted();
  const { width, height } = area(view);
  await drag(at(view, 0.3, 0.25), { x: 0.3 * width, y: 0.5 * height });
  await kept(view, "yaxis");
  await eventually(() => probe(view).ranges).toEqual({ xaxis: laidOut(view), yaxis: laidOut(view, "yaxis") });
  const [x1, y1] = [laidOut(view), laidOut(view, "yaxis")];
  const [dx, dy] = [x0[1] - x0[0], y0[1] - y0[0]];
  near(x1[0], x0[0] + 0.3 * dx, dx / width);
  near(x1[1], x0[0] + 0.6 * dx, dx / width);
  near(y1[1], y0[1] - 0.25 * dy, dy / height);
  near(y1[0], y0[1] - 0.75 * dy, dy / height);
});

test("test_ver103_u_shift_and_a_drag_pans_the_plot", async () => {
  const { view, x0 } = await fitted();
  const { width } = area(view);
  await userEvent.keyboard("{Shift>}");
  await drag(at(view, 0.6, 0.5), { x: -0.2 * width, y: 0 });
  await userEvent.keyboard("{/Shift}");
  await kept(view);
  const x1 = laidOut(view);
  const dx = x0[1] - x0[0];
  near(x1[1] - x1[0], dx, 1e-9 * dx);
  near(x1[0], x0[0] + 0.2 * dx, dx / width);
});

test("test_ver103_u_the_wheel_zooms_the_plot", async () => {
  const { view, x0 } = await fitted();
  await commands.mouse([
    { do: "move", ...at(view, 0.5, 0.5) },
    { do: "wheel", dy: WHEEL_DELTA_PX },
  ]);
  await kept(view);
  const x1 = laidOut(view);
  expect(x0[0]).toBeLessThan(x1[0]);
  expect(x1[0]).toBeLessThan(x1[1]);
  expect(x1[1]).toBeLessThan(x0[1]);
});

test("test_ver103_u_a_read_keeps_the_plots_zoom", async () => {
  const { view, x0 } = await fitted();
  await pressed(view, "zoom-in");
  await eventually(() => laidOut(view)[1] - laidOut(view)[0]).toBeLessThan(x0[1] - x0[0]);
  const zoomed = laidOut(view);
  await drew(view, () => view.changed(TOPIC));
  expect(laidOut(view)).toEqual(zoomed);
});

test("test_ver125_o_a_plots_zoom_is_dropped_once_its_axis_has_another_title", async () => {
  const { view, x0, y0 } = await fitted();
  await pressed(view, "zoom-in");
  await eventually(() => laidOut(view)).not.toEqual(x0);
  const zoomed = laidOut(view);
  const [panel] = sceneOf("gallery/cut?cut=c1&quantity=potential").panels;
  panel.y.label = "potential (V)";
  await drew(view, () => view.changed(TOPIC));
  expect(laidOut(view)).toEqual(zoomed);
  expect(laidOut(view, "yaxis")).toEqual(y0);
  expect(Object.keys(probe(view).ranges)).toEqual(["xaxis"]);
});

test("test_ver103_u_fit_gives_back_the_scenes_range", async () => {
  const { view, x0, y0 } = await fitted();
  await pressed(view, "zoom-in");
  await eventually(() => laidOut(view)).not.toEqual(x0);
  await pressed(view, "fit");
  await eventually(() => [laidOut(view), laidOut(view, "yaxis")]).toEqual([x0, y0]);
  expect(probe(view).ranges).toEqual({});
});

test("test_ver103_u_a_double_click_gives_back_the_scenes_range", async () => {
  const { view, x0, y0 } = await fitted();
  await pressed(view, "zoom-in");
  await eventually(() => laidOut(view)).not.toEqual(x0);
  await drew(view, () => commands.mouse([{ do: "double", ...at(view, 0.5, 0.5) }]));
  await eventually(() => probe(view).ranges).toEqual({});
  await eventually(() => [laidOut(view), laidOut(view, "yaxis")]).toEqual([x0, y0]);
});

/** The I-V chart with a second series beside its first, so that a key stands over two entries. */
async function keyed(): Promise<Mounted> {
  const scene = sceneOf(IV);
  const [first] = scene.series;
  scene.series.push({
    ...first,
    id: "iv-twice",
    label: "Twice the current",
    colour: "#d62728",
    y: first.y.map((y) => (y === null ? null : 2 * y)),
  });
  scene.topics = [TOPIC];
  const view = await plot("chart", { which: "iv" });
  await eventually(() => all(view, ".legend .traces").length).toBe(2);
  return view;
}
const visible = (view: Mounted): unknown[] => graph(view).data.map((trace) => trace.visible ?? true);

test("test_ver103_u_a_legend_entry_clicked_hides_its_series_which_a_read_keeps_hidden", async () => {
  const view = await keyed();
  await press(() => all<Element>(view, ".legend .traces")[1]);
  await eventually(() => probe(view).hidden).toEqual(["iv-twice"]);
  await drew(view, () => view.changed(TOPIC));
  expect(probe(view).hidden).toEqual(["iv-twice"]);
  await eventually(() => visible(view)).toEqual([true, "legendonly"]);
});

test("test_ver103_u_a_legend_entry_double_clicked_leaves_its_series_alone_shown", async () => {
  const view = await keyed();
  await press(() => all<Element>(view, ".legend .traces")[1], "double");
  await eventually(() => probe(view).hidden).toEqual(["iv"]);
  await eventually(() => visible(view)).toEqual(["legendonly", true]);
});

test("test_ver103_u_after_the_dark_theme_the_plot_draws_on_the_dark_canvas", async () => {
  const canvas = (): string =>
    getComputedStyle(document.documentElement).getPropertyValue("--canvas-plot").trim().toLowerCase();
  const view = await cut();
  const light = canvas();
  await scheme("dark");
  const dark = canvas();
  expect(dark).not.toBe(light);
  await eventually(() => graph(view).layout.paper_bgcolor.toLowerCase()).toBe(dark);
});

// -- (x): the copies and the pictures -------------------------------------------------------------------------------

test("test_ver103_x_a_plots_copy_csv_holds_its_columns_and_each_value_whole", async () => {
  const view = await cut();
  const { columns, rows } = sceneOf(CUT).table;
  const text = await copied(view, "copy-csv");
  expect(text.endsWith("\r\n")).toBe(true);
  const [head, ...lines] = csvRows(text);
  expect(head).toEqual(columns);
  const read = lines.map((line, row) =>
    line.map((field, column) => (rows[row][column].value === null ? field : Number(field))),
  );
  expect(read).toEqual(rows.map((row) => row.map((cell) => cell.value ?? cell.text)));
});

test("test_ver125_o_a_low_views_table_switched_on_has_no_height_to_be_read_in", async () => {
  // The panels keep their height, so the table gave up all of its own, and no scroll reached it.
  const scene = sceneOf(CUT);
  scene.panels.push(structuredClone(scene.panels[0]));
  scene.series.push({ ...structuredClone(scene.series[0]), panel: 1 });
  const view = await mountView(
    "views:plot",
    { source: "gallery/cut", quantity: "potential", cut: "c1" },
    answers,
    [560, 300],
  );
  await tabled(view);
  const [body, holder] = [one(view, ".np-views-body"), one(view, ".np-views-tableholder")];
  body.scrollTop = body.scrollHeight;
  const [box, edge] = [holder, body].map((each) => each.getBoundingClientRect());
  expect(box.height).toBeGreaterThanOrEqual(120);
  expect(box.bottom).toBeLessThanOrEqual(edge.bottom + 1);
  expect(one(view, ".np-views-chart").clientHeight).toBeGreaterThanOrEqual(2 * 180);
});

test("test_ver103_x_a_plots_copy_latex_holds_a_table_of_the_servers_texts", async () => {
  const view = await cut();
  const { columns, rows } = sceneOf(CUT).table;
  const lines = (await copied(view, "copy-latex")).trim().split("\n");
  expect(lines).toEqual([
    `\\begin{tabular}{${"l".repeat(columns.length)}}`,
    `${columns.map(latex).join(" & ")} \\\\`,
    "\\hline",
    ...rows.map((row) => `${row.map((cell) => latex(cell.text)).join(" & ")} \\\\`),
    "\\end{tabular}",
  ]);
});

test("test_ver125_i_a_plots_copies_and_saves_open_from_export_by_the_keys_alone", async () => {
  await walkExports(await cut(), ["Copy CSV", "Copy LaTeX", "Save PNG", "Save SVG"]);
});

/** Press a save tool; return the file's bytes and the plot's size on the page. */
async function picture(id: string): Promise<{ blob: Blob; width: number; height: number }> {
  const view = await cut();
  const files = saved();
  const { width, height } = graph(view)._fullLayout;
  await pressTool(view, id);
  await eventually(() => files.length).toBe(1);
  expect(files[0].name).toMatch(new RegExp(`\\.${id.replace("save-", "")}$`));
  return { blob: files[0].blob, width, height };
}

test("test_ver103_x_a_plots_save_png_is_white_at_twice_its_pixels", async () => {
  const { blob, width, height } = await picture("save-png");
  const image = await pixels(blob);
  expect([image.width, image.height]).toEqual([2 * width, 2 * height]);
  expect([...image.data.subarray(0, 3)]).toEqual([255, 255, 255]);
  expect([...image.data.subarray(-4, -1)]).toEqual([255, 255, 255]);
});

test("test_ver103_x_a_plots_save_png_is_lettered_in_the_font_that_the_page_serves", async () => {
  // A picture drawn from an SVG takes the system's font in silence. With another font served in its place, the same
  // plot's letters differ, also where the system has the page's font installed.
  const served = await pixels((await picture("save-png")).blob);
  const other = await fetch("/fonts/newsreader-latin-wght-normal.woff2");
  answers["fonts/InterVariable.woff2"] = await other.blob();
  const swapped = await pixels((await picture("save-png")).blob);
  expect([swapped.width, swapped.height]).toEqual([served.width, served.height]);
  expect(swapped.data.some((channel, at) => Math.abs(channel - served.data[at]) > 100)).toBe(true);
});

test("test_ver103_x_a_plots_save_svg_is_white_at_twice_its_pixels", async () => {
  const { blob, width, height } = await picture("save-svg");
  const root = new DOMParser().parseFromString(await blob.text(), "image/svg+xml").documentElement;
  expect([root.namespaceURI, root.localName]).toEqual(["http://www.w3.org/2000/svg", "svg"]);
  expect([Number(root.getAttribute("width")), Number(root.getAttribute("height"))]).toEqual([2 * width, 2 * height]);
  expect(root.querySelector("rect")?.getAttribute("style")).toContain("rgb(255, 255, 255)");
});

test("test_ver126_m_a_plot_that_draws_nothing_leaves_its_reader_no_button_to_what_is_missing", async () => {
  answers[IV] = { ...sceneOf(IV), series: [], notes: ["No run yet."], next: NEXT, topics: [TOPIC] };
  await leadsOn(await mountView("views:plot", { source: "gallery/chart", which: "iv" }, answers), "No run yet.");
});
