// VER-103 (d), (h) and (t) and VER-118 (p), on the page's side: a map and a molecule in the whole page, with the
// plot that follows a cut, the properties beside a map and the areas each is moved between. The page is that of the frame's fixture plugin,
// to which the gallery's recorded scenes are added.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent } from "vitest/browser";
import { viewId } from "../../src/platform/ids";
import type { MapHead, Marks, PlotScene } from "../../src/scenes";
import type { Arrays } from "../../src/workbench-api";
import { answersOf } from "../answers";
import { press } from "../browser";
import { type OpenPage, openPage } from "../page";
import { eventually, pointerAway, still, TOPIC } from "./helpers";

type Workspace = typeof import("../../src/platform/workspace");

const MARKS = "gallery/marks?quantity=potential";
const CUT = "gallery/cut?cut=c1&quantity=potential";
const STUDY = "study/charged-tube";
/** Where the cut starts and where it is dragged to, towards the axis, and the pointer's z, in nm. */
const [START, END, Z] = [1.0, 0.5, 0.5];

let page: OpenPage;
let platform: Workspace;
beforeAll(async () => {
  const gallery = await answersOf("gallery/solved");
  page = await openPage("panes/charged-tube", (answers) => {
    Object.assign(answers, structuredClone(gallery));
    answers["gallery/value"] = () => gallery["gallery/value?quantity=potential&r_nm=1&z_nm=0.5"];
  });
  platform = await import("../../src/platform/workspace");
});
beforeEach(async () => {
  await pointerAway();
  await page.fresh();
});

const panel = (view: string): HTMLElement => {
  const found = document.querySelector<HTMLElement>(`[data-view-id='${CSS.escape(view)}']`);
  if (found === null) throw new Error(`the page shows no view ${view}`);
  return found;
};
function part<T extends Element = HTMLElement>(view: string, selector: string): T {
  const found = panel(view).querySelector<T>(selector);
  if (found === null) throw new Error(`the view holds no ${selector}`);
  return found;
}

/** Open a view on a read of the gallery and wait until it has drawn; return its id. */
async function open(kind: string, source: string, subject: Record<string, string> = {}): Promise<string> {
  const named = { source: `gallery/${source}`, ...subject };
  platform.workspace.open(kind, named);
  const id = viewId(kind, named);
  await eventually(() => platform.revs[id] ?? 0).toBeGreaterThan(0);
  await eventually(() => page.probe(id)).toBeDefined();
  return id;
}
const potential = (): Promise<string> => open("views:map", "field", { quantity: "potential" });

interface Probe {
  camera: { centre: [number, number]; scale: number };
  plot: { left: number; top: number; width: number; height: number };
  cuts: { at_nm: number }[];
  handles: unknown[];
  chosen: { kind: string; id?: string } | null;
  frames: number;
  canvasCreated: number;
  contextLost: number;
  bars: Record<string, { scale: string; span: number[]; high: number; reversed: boolean }>;
}
const probe = (view: string): Probe => page.probe(view) as unknown as Probe;
const groups = () => page.state().groups as { views: string[]; active: string | null }[];

const inProperties = <T extends HTMLElement>(field: string, control: string): T | null =>
  document.querySelector<T>(`[data-region='properties'] [data-field='${field}'] ${control}`);
/** The box of a field of the properties pane, once it is drawn. */
async function box(field: string): Promise<HTMLInputElement> {
  const find = () => inProperties<HTMLInputElement>(field, "input");
  await eventually(find).not.toBeNull();
  return find() as HTMLInputElement;
}
async function type(field: string, value: string): Promise<void> {
  await userEvent.fill(await box(field), value);
  await userEvent.keyboard("{Enter}");
}
/** Press what `find` gives, once the page has read all it asked and nothing moves it or draws it anew. */
async function pressed(find: () => HTMLElement | null): Promise<void> {
  await eventually(find).not.toBeNull();
  await page.quiet();
  await press(() => {
    const each = find();
    if (each === null) throw new Error("the element to press left the page");
    return each;
  });
}
const focusedField = (): string | null =>
  document.activeElement?.closest<HTMLElement>("[data-region='properties'] [data-field]")?.dataset.field ?? null;

test("test_ver103_d_while_a_cut_is_dragged_the_plot_that_follows_it_draws_again_before_release", {
  tags: ["ci"],
}, async () => {
  // The curve along the cut at `r_nm`, or where the cut stands: its values are the recorded one's, each moved by r.
  const recorded = page.answers[CUT] as PlotScene;
  const marks = page.answers[MARKS] as Marks;
  const along = (r_nm: number): (number | null)[] => recorded.series[0].y.map((y) => (y === null ? null : y + r_nm));
  delete page.answers[CUT];
  page.answers["gallery/cut"] = ({ r_nm }: Record<string, unknown>) => {
    const scene = structuredClone(recorded);
    scene.series[0].y = along(Number(r_nm ?? marks.cuts[0].at_nm));
    return scene;
  };
  page.answers["write/gallery/move-cut"] = ({ at_nm }: Record<string, unknown>) => {
    marks.cuts[0].at_nm = Number(at_nm);
    queueMicrotask(() => page.changed(TOPIC));
    return null;
  };
  const plot = await open("views:plot", "cut", { quantity: "potential", cut: "c1" });
  const map = await potential();
  // The map moved to an area of its own beside the plot: both are shown at once.
  await page.execute("workspace:split-right");
  await eventually(() => new Set(groups().map((group) => group.active))).toEqual(new Set([map, plot]));

  const curve = (): unknown => {
    const drawn = part<HTMLElement & { data?: { y: ArrayLike<number | null> }[] }>(plot, ".js-plotly-plot");
    return Array.from(drawn.data?.[0]?.y ?? [], (y) => (y === null || Number.isNaN(y) ? null : y));
  };
  await type("cut:c1", String(START));
  await eventually(() => probe(map).cuts[0].at_nm).toBe(START);
  await eventually(curve).toEqual(along(START));

  const [camera, area] = await still(() => [probe(map).camera, probe(map).plot] as const);
  const x = (r: number): number => area.left + area.width / 2 + (r - camera.centre[0]) * camera.scale;
  const y = area.top + area.height / 2 - (Z - camera.centre[1]) * camera.scale;
  const written = page.writes.length;
  await commands.mouse([{ do: "move", x: x(START), y }, { do: "down" }, { do: "move", x: x(END), y, steps: 10 }]);
  // The pointer is still down: the line stands at the dragged place, and nothing is written.
  const lineAt = (): number => {
    const { camera: now, plot: box } = probe(map);
    const at = Number(part(map, "[data-cut='c1'] line.np-map-mark").getAttribute("x1"));
    return Number((now.centre[0] + (at - box.width / 2) / now.scale).toFixed(2));
  };
  await eventually(() => Math.abs(lineAt() - END)).toBeLessThanOrEqual(0.01);
  const dragged = await still(lineAt);
  await eventually(curve).toEqual(along(dragged));
  expect(page.writes).toHaveLength(written);
  await commands.mouse([{ do: "up" }]);

  await eventually(() => page.writes.length).toBe(written + 1);
  const stored = Number(page.writes[written].values.at_nm);
  expect(stored).not.toBe(START);
  await eventually(() => probe(map).cuts[0].at_nm).toBe(stored);
  expect(page.writes.slice(written)).toEqual([
    { name: "gallery/move-cut", values: { id: "c1", axis: "r", at_nm: stored }, files: {} },
  ]);
  await eventually(curve).toEqual(along(stored));
  expect(page.errors).toEqual([]);
});

test("test_ver103_h_a_map_moved_hidden_and_shown_again_is_mounted_once_and_keeps_its_canvas", async () => {
  const map = await potential();
  const mounted = platform.mounts[map];
  const kept = part<HTMLCanvasElement>(map, "canvas");
  const area = () => groups().filter((group) => group.views.includes(map))[0];
  // Moved to an area of its own, then hidden behind a view opened there.
  await open("views:map", "plane");
  await potential();
  const before = area().views;
  await page.execute("workspace:split-right");
  await eventually(() => area().views).not.toEqual(before);
  await open("views:map", "field", { quantity: "c_Na+_mol_m3" });
  await eventually(() => area().active).not.toBe(map);
  const { frames } = probe(map);
  await potential();
  await eventually(() => probe(map).frames).toBeGreaterThan(frames);
  expect(part(map, "canvas")).toBe(kept);
  expect(kept.getContext("webgl2")?.isContextLost()).toBe(false);
  expect(platform.mounts[map]).toBe(mounted);
  expect([probe(map).canvasCreated, probe(map).contextLost]).toEqual([1, 0]);
  expect(page.errors).toEqual([]);
});

test("test_ver103_h_a_molecule_moved_hidden_and_shown_keeps_its_one_mount_and_canvas", { tags: ["ci"] }, async () => {
  const molecule = await open("views:molecule", "molecule");
  const drawn = () => page.probe(molecule) as Record<string, unknown>;
  await eventually(() => [drawn().busy, Number(drawn().loads) > 0]).toEqual([false, true]);
  const [mounted, { canvasCreated }] = [platform.mounts[molecule], drawn()];
  const kept = part<HTMLCanvasElement>(molecule, "canvas");
  await page.execute("workspace:split-right");
  await page.execute("workspace:move-to-next");
  await open("views:equations", "equations");
  const holding = () => groups().filter((group) => group.views.includes(molecule));
  await eventually(() => holding().map((group) => group.active === molecule)).toEqual([false]);
  await open("views:molecule", "molecule");
  await eventually(() => page.state().activeView).toBe(molecule);
  await page.quiet();
  await still(() => [platform.mounts[molecule], drawn().canvasCreated, drawn().builds, drawn().canvases]);
  expect(platform.mounts[molecule]).toBe(mounted);
  expect(part(molecule, "canvas")).toBe(kept);
  expect(drawn().representations).toBe(1);
  const { builds, canvases, contextLost } = drawn();
  expect({ builds, canvases, contextLost, canvasCreated: drawn().canvasCreated }).toEqual({
    builds: 1,
    canvases: 1,
    contextLost: 0,
    canvasCreated,
  });
  expect(page.errors).toEqual([]);
});

test("test_ver118_p_a_pick_that_answers_a_field_shows_that_field_focused", async () => {
  page.answers["write/gallery/pick-region"] = () => ({ item: STUDY, field: "panes.count" });
  const map = await open("views:map", "regions");
  await eventually(() => probe(map).handles).toHaveLength(2);
  part(map, ".np-map").focus();
  for (let each = 0; each < 4 && probe(map).chosen?.id !== "right"; each += 1) await userEvent.keyboard("]");
  expect(probe(map).chosen).toEqual({ kind: "pick", id: "right" });
  await userEvent.keyboard("{Enter}");
  await eventually(focusedField).toBe("panes.count");
  await eventually(() => document.activeElement?.tagName).toBe("INPUT");
  expect(page.writes.filter(({ name }) => name.startsWith("gallery/"))).toEqual([
    { name: "gallery/pick-region", values: { source: "gallery", id: "right" }, files: {} },
  ]);
  expect(page.errors).toEqual([]);
});

const SCALED = "test_ver103_t_a_bar_set_to_log_and_symlog_is_read_with_them_and_draws_the_servers_scale";
const bars = (read: string): MapHead["bars"] => ((page.answers[read] as Arrays).head as unknown as MapHead).bars;

test(`${SCALED}_chosen_in_the_properties`, async () => {
  const map = await open("views:map", "scales");
  await pressed(() => inProperties("bar:grid:scale", "button.np-SelectButton"));
  await pressed(() => document.querySelector("[role='option'][data-key='symlog']"));
  await eventually(() => probe(map).bars.grid.span).toEqual(bars("gallery/scales?grid.scale=symlog").grid.span);
  await type("bar:grid:width", "1");
  const narrow = "gallery/scales?grid.scale=symlog&grid.unit=nm²&grid.width=1";
  await eventually(() => probe(map).bars.grid.span).toEqual(bars(narrow).grid.span);
  expect(page.asked).toContain(narrow);
  expect(page.errors).toEqual([]);
});

test(`${SCALED}_and_an_ends_button_shows_its_box`, async () => {
  const map = await open("views:map", "scales");
  const low = (): HTMLElement => part(map, "[data-bar='cells'] .np-map-bar-low");
  await pressed(low);
  await eventually(focusedField).toBe("bar:cells:low");
  // Colours from typed above Colours to reverses the colour map; the bar's foot, its lesser end, is then Colours to's.
  await type("bar:cells:low", String(probe(map).bars.cells.high + 1));
  await eventually(() => probe(map).bars.cells.reversed).toBe(true);
  const reversed = bars("gallery/scales?cells.high=100&cells.low=101&cells.unit=").cells;
  expect(reversed.low).toBeLessThan(reversed.high);
  expect(page.asked).toContain("gallery/scales?cells.high=100&cells.low=101&cells.unit=");
  await pressed(low);
  await eventually(focusedField).toBe("bar:cells:high");
  expect(page.errors).toEqual([]);
});
