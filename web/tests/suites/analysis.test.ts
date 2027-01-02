// VER-112 (i) to (m) and VER-115 (m), on the page's side: Analysis over the recorded solved project, its tree of
// results, the views each plot group opens, the bottom panel's tables and a plot's Python.

import { beforeAll, beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { commands, userEvent, page as window_ } from "vitest/browser";
import type { MapHead, Marks, PlotScene, RevolvedHead, TableScene } from "../../src/scenes";
import type { Arrays } from "../../src/workbench-api";
import { answersOf } from "../answers";
import { clipboard, drag, middle, tabs, wideFont } from "../browser";
import { all, areas, eventually, type Field, first, focused, found, named, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";

const SHOWN = "analysis/data:shown";
const CUT = "analysis/marks:cut/axis";
const POTENTIAL = "analysis/groups:map/potential";
const FLOW = "analysis/groups:map/u_z";
const COMPARED = "analysis/groups:map/tube-bias";
const AXIAL = "analysis/groups:line/axial";
const AGAINST_BIAS = "analysis/groups:global/current-bias";
/** The topics each write of the results names. */
const TOPICS = ["analysis:results", "frame:history"];

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("analysis/solved");
});
beforeEach(async () => {
  await page.fresh();
  // The pointer rests on a map in some tests, which asks for the value there.
  page.answers["analysis/value"] = () => ({ value: null, text: "no value here" });
  await commands.mouse([{ do: "move", x: 0, y: 0 }]);
  // Each test starts with no view open. With no plot group listed the suite opens none, whose map each test would else
  // draw and close.
  const listed = page.answers["analysis/tree"] as Tree;
  page.answers["analysis/tree"] = {
    ...listed,
    branches: listed.branches.map((each) => (each.id === "groups" ? { ...each, nodes: [] } : each)),
  };
  page.changed("analysis:results");
  await page.execute("app:suite-analysis");
  await found(row(SHOWN));
  await page.execute("workspace:reset-layout", { asked: true });
  await eventually(() => groups().length).toBe(0);
  await page.quiet();
  page.answers["analysis/tree"] = listed;
  // The plugin holds how each group is drawn, which the test before may have changed.
  page.changed("analysis:results");
  await found(row(POTENTIAL));
  await page.quiet();
  before = { ...(page.state().revs as Record<string, number>) };
});
/** Each view's draws at the test's start: the page counts them over its life. */
let before: Record<string, number>;

/** Every view closed, the one that the suite opens on too, once its layout has run. */
async function emptied(): Promise<void> {
  await page.execute("workspace:reset-layout", { asked: true });
  await eventually(() => opened().length).toBeGreaterThan(0);
  await page.quiet();
  while (opened().length > 0) await page.execute("workspace:close-view");
  await eventually(() => groups().length).toBe(0);
}

// -- What the page shows ------------------------------------------------------------------------------------------

const row = (node: string): string => `[data-region='rail'] [data-node='${node}']`;
const form = (tool: string, inner = ""): string =>
  `[data-region='properties'] [data-tool='analysis:${tool}'] ${inner}`.trim();
const field = (tool: string, path: string): string => form(tool, `[data-field='${path}']`);

const groups = (): { views: string[] }[] => page.state().groups as { views: string[] }[];
const opened = (kind = ""): string[] =>
  groups()
    .flatMap((each) => each.views)
    .filter((each) => each.startsWith(kind));
const viewsOf = (node: string, kind = "views:"): string[] =>
  opened(kind).filter((each) => decodeURIComponent(each).includes(`item=${node}`));
const revision = (view: string): number =>
  ((page.state().revs as Record<string, number>)[view] ?? 0) - (before[view] ?? 0);
/** A view's own element. */
const panel = (view: string): HTMLElement => {
  const each = all("[data-view-id]").find((one) => one.dataset.viewId === view);
  if (each === undefined) throw new Error(`no view ${view} stands`);
  return each;
};

/** Select a node of the tree, and wait for its tool's form. */
async function select(node: string, tool = "group"): Promise<void> {
  await pressed(row(node));
  await found(form(tool, ":is([data-field], [data-note], [data-table])"));
}

/** The view `node` opens, once it is drawn. */
async function viewOf(node: string, kind = "views:"): Promise<string> {
  await eventually(() => viewsOf(node, kind).length).toBeGreaterThan(0);
  const view = viewsOf(node, kind).at(-1) ?? "";
  await eventually(() => revision(view)).toBeGreaterThan(0);
  return view;
}

/** What a map draws, as its probe gives it. */
interface MapProbe {
  coloured: string[];
  shown: string[];
  triangles: number;
  frames: number;
  linked: boolean;
  vertices: [number, number][];
  readout: string;
  probes: { r_nm: number; z_nm: number }[];
}
const probe = <T = MapProbe>(view: string): T => page.probe(view) as T;
async function framed(view: string): Promise<MapProbe> {
  await eventually(() => page.probe(view)?.frames ?? 0).toBeGreaterThan(0);
  return probe(view);
}

// -- What the server would answer ---------------------------------------------------------------------------------

interface Node {
  id: string;
  label: string;
  icon: string;
  tool: string;
  mark?: string;
  word?: string;
  count?: number;
  stale?: string;
  draws?: string;
  actions: { id: string; label: string; primary: boolean }[];
  nodes?: Node[];
}
interface Tree {
  branches: { id: string; nodes: Node[] }[];
}
const tree = (): Tree => page.answers["analysis/tree"] as Tree;
const branch = (id: string): Node[] => tree().branches.find((each) => each.id === id)?.nodes ?? [];
const nodeOf = (branchOf: string, id: string): Node => {
  const each = branch(branchOf).find((one) => one.id === id);
  if (each === undefined) throw new Error(`the recorded tree holds no ${id}`);
  return each;
};
const walk = (nodes: Node[]): string[] => nodes.flatMap((each) => [each.id, ...walk(each.nodes ?? [])]);

const map = (group: string, read = "map"): Arrays => page.answers[`analysis/${read}?group=${group}`] as Arrays;
const headOf = (group: string, read = "map"): MapHead => map(group, read).head as unknown as MapHead;
const marks = (group: string): Marks => page.answers[`analysis/marks?group=${group}`] as Marks;
const against = (): PlotScene => page.answers["analysis/global?group=current-bias"] as PlotScene;

interface Form {
  sections: { fields: Field[]; notes: { id: string; title: string; list: string[] | null }[] }[];
}
const paneOf = (item: string, tool = "group"): Form =>
  page.answers[`analysis/pane?item=${item}&tool=analysis:${tool}`] as Form;
const fieldOf = (item: string, path: string, tool = "group") => {
  const each = paneOf(item, tool)
    .sections.flatMap((section) => section.fields)
    .find((one) => one.id === path);
  if (each === undefined) throw new Error(`the recorded form of ${item} holds no ${path}`);
  return each as Field & { choices: { value: string; label: string }[] | null };
};

const written = (name: string): Record<string, unknown>[] =>
  page.writes.filter((each) => each.name === `analysis/${name}`).map((each) => each.values);

/** Answer the write `name` by `change`, which changes the answers as the server's own would, then name its topics. */
function answering<V = Record<string, unknown>>(name: string, change: (values: V) => unknown, topics = TOPICS): void {
  page.answers[`write/analysis/${name}`] = (values: Record<string, unknown>) => {
    const value = change(values as V) ?? true;
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value, topics })]);
  };
}
/** The answers changed by another page's write, and the page told. */
function changing(change: () => void): void {
  change();
  page.changed(...TOPICS);
}

// -- (i) the tree and the layout ----------------------------------------------------------------------------------

const TREE_ROWS = "[data-region='rail'] :is([data-node], [data-branch])";
const nameOfRow = (each: HTMLElement | null | undefined): string | null =>
  each?.dataset.node ?? each?.dataset.branch ?? null;
const rows = (): (string | null)[] => all(TREE_ROWS).map(nameOfRow);

test("test_ver112_i_analysis_shows_the_tree_of_results_in_place_of_the_items_each_row_reached_by_keys", async () => {
  const expected = tree().branches.flatMap((each) => [`analysis/${each.id}`, ...walk(each.nodes)]);
  await eventually(rows).toEqual(expected);
  expect(all("[data-region='rail'] [data-item]")).toHaveLength(0);
  const at = (): string | null =>
    nameOfRow(document.activeElement?.querySelector<HTMLElement>("[data-node], [data-branch]"));
  await focused("[data-region='rail'] [role='row']");
  for (const [k, each] of expected.entries()) {
    if (k > 0) await userEvent.keyboard("{ArrowDown}");
    await eventually(at).toBe(each);
  }
  // The last row is the last one reached.
  await userEvent.keyboard("{ArrowDown}");
  await page.quiet();
  expect(at()).toBe(expected.at(-1));
});

const REVOLUTION = "shown-3d-1";
const TURNED = `analysis/groups:map/${REVOLUTION}-map-1`;
const REVOLVED = `analysis/revolved?group=${REVOLUTION}-map-1`;

/** Answer *Turn in 3D* as the server does: a revolution last under *Data*, its map last under *Plot groups*. */
async function revolving(): Promise<void> {
  const scene = (await answersOf("gallery/solved"))["gallery/revolved?quantity=c_Na+_mol_m3"] as Arrays;
  const { topics } = headOf("potential");
  page.answers[REVOLVED] = { ...scene, head: { ...scene.head, topics } };
  const pane = structuredClone(paneOf(POTENTIAL));
  const [text, number] = [fieldOf(POTENTIAL, "label"), fieldOf(CUT, "at_nm", "marks")];
  const fields = [
    { ...number, id: "materials.electrolyte.opacity", label: "Electrolyte, opacity", unit: null, value: 1 },
    { ...text, id: "materials.protein.colour", label: "Protein, colour", value: "" },
  ];
  pane.sections.splice(1, 0, { ...pane.sections[0], fields, notes: [] });
  page.answers[`analysis/pane?item=${TURNED}&tool=analysis:group`] = pane;
  answering("act", () => {
    const at = { actions: [], label: "shown revolved" };
    branch("data").push({ ...at, id: `analysis/data:${REVOLUTION}`, icon: "revolution", tool: "analysis:data" });
    branch("groups").push({ ...at, id: TURNED, icon: "map", tool: "analysis:group", draws: "revolved" });
    return { select: TURNED, tool: "analysis:group" };
  });
}

test("test_ver112_i_data_lists_the_shown_run_then_each_study_then_comparisons_and_revolutions", async () => {
  // A revolution listed among a study's runs, or Shown run anywhere but first, reads as a run of its own.
  await revolving();
  await pressed(`[data-node-menu='${SHOWN}']`);
  await pressed(() => named("[role='menuitem']", "Turn in 3D"));
  await found(row(`analysis/data:${REVOLUTION}`));
  const data = branch("data");
  expect(data.map((each) => each.icon)).toEqual(["run", "data", "comparison", "revolution"]);
  expect(data[0].id).toBe(SHOWN);
  await eventually(() => first(row(SHOWN)).textContent).toContain("Shown: ");
  const study = data[1].nodes ?? [];
  expect(study.map((each) => each.icon)).toEqual(["run", "sweep"]);
  expect(study[1].nodes?.map((each) => each.icon)).toEqual(["run", "run"]);
  await eventually(() => rows().filter((each) => each?.startsWith("analysis/data:"))).toEqual(walk(data));
  await viewOf(TURNED, "views:revolved");
});

const TWO_RUNS = "analysis/data:tube-bias";
/** What the area says while no view is open, as a reader hears it: the note's title and its buttons. */
const said = (): (string | null)[] =>
  all("[data-nothing-yet] :is(.np-FormNoteTitle, [data-action])").map((each) => each.textContent);

test("test_ver142_k_analysis_opens_on_the_plot_group_selected_else_on_its_first_with_its_form", {
  tags: ["ci"],
}, async () => {
  // An area with no view, no word and no button left the user to guess that a row of the tree opens one.
  const [head] = branch("groups");
  await select(POTENTIAL);
  await page.execute("workspace:reset-layout", { asked: true });
  await viewOf(POTENTIAL);
  expect(viewsOf(head.id)).toEqual([]);
  expect(page.state().selection).toBe(POTENTIAL);
  // A date and time breaks after its `T` alone: its clock and its offset stand on one line.
  const clock = await found(form("group", "[data-field='data'] .np-Time > span:last-child"));
  await eventually(() => new Set([...clock.getClientRects()].map(({ top }) => top)).size).toBe(1);
  // Shown first with an item of another suite selected, Analysis opens its first group.
  await emptied();
  await page.execute("app:suite-study");
  await page.execute("app:show-item", { item: "study/charged-tube" });
  await page.quiet();
  await page.execute("app:suite-analysis");
  await viewOf(head.id);
  expect(page.state().selection).toBe(head.id);
  await found(form("group", "[data-field='data']"));
  // The row that says which plot this is stands in sight, though its branch is the tree's last.
  const tree = first(".np-RailScroll", document.body).getBoundingClientRect();
  const row = () => first("[data-suite-tree] [aria-selected='true']", document.body).getBoundingClientRect();
  await eventually(() => row().bottom).toBeLessThanOrEqual(tree.bottom + 1);
  expect(row().top).toBeGreaterThanOrEqual(tree.top - 1);
});

test("test_ver142_k_a_run_selected_keeps_its_form_as_the_first_plot_opens", async () => {
  // *Show result* leads to the run: the plot that opens beside it must not take its place.
  await select(SHOWN, "data");
  await page.execute("workspace:reset-layout", { asked: true });
  await viewOf(branch("groups")[0].id);
  await page.quiet();
  expect(page.state().selection).toBe(SHOWN);
});

test.each(["workspace:reset-layout", "analysis:lay-out-tiles"])(
  "test_ver142_k_a_suite_gone_to_before_%s_has_read_the_tree_is_left_alone",
  async (layout) => {
    // Each layout waits for the tree. Run on after the user had gone, the plot brought Analysis back, and the tiles
    // opened in the other suite.
    const tree = page.answers["analysis/tree"];
    let answer = (): void => undefined;
    const held = new Promise<void>((resolve) => {
      answer = resolve;
    });
    let asked = 0;
    page.answers["analysis/tree"] = async () => {
      asked += 1;
      await held;
      return tree;
    };
    await page.execute(layout, { asked: true });
    await eventually(() => asked).toBeGreaterThan(0);
    // Clicked at once: `pressed` and `execute` would wait for the read.
    first("[data-region='suites'] [data-suite='study']").click();
    await eventually(() => page.state().suite).toBe("study");
    answer();
    await page.quiet();
    expect(page.state().suite).toBe("study");
    expect(opened().filter((each) => each.includes("analysis"))).toEqual([]);
  },
);

test("test_ver142_k_with_every_view_closed_the_area_says_so_and_offers_the_first_plot", async () => {
  const [head] = branch("groups");
  await eventually(said).toEqual(["Note: No plot open", `Open ${head.label} No plot open`]);
  await pressed("[data-nothing-yet] [data-action='open-first']");
  await viewOf(head.id);
  expect(said()).toEqual([]);
});

test("test_ver142_k_a_comparison_selected_opens_the_table_of_its_numbers", async () => {
  const numbers = page.answers["analysis/numbers?data=tube-bias"] as { columns: string[]; rows: string[][] };
  await select(TWO_RUNS, "data");
  const table = panel(await viewOf(TWO_RUNS, "views:table"));
  expect(all("thead th", table).map((each) => each.textContent)).toEqual(numbers.columns);
  const cells = all("tbody tr", table).map((each) => all("th, td", each).map((cell) => cell.textContent));
  expect(cells).toEqual(numbers.rows);
  // Its title takes the view's width, and not the table's, which is narrower.
  const [title, sheet] = [first(".np-views-title", table), first("table", table)];
  expect(title.getBoundingClientRect().width).toBeGreaterThan(sheet.getBoundingClientRect().width);
  expect(table.scrollWidth).toBeLessThanOrEqual(table.clientWidth);
});

test("test_ver153_j_two_runs_compared_from_elsewhere_show_analysis_with_the_table_of_their_numbers", async () => {
  await page.execute("app:suite-study");
  // The comparison is new: no tree that was read before the write lists it.
  const whole = tree();
  const without = (nodes: Node[]): Node[] =>
    nodes
      .filter((node) => node.id !== TWO_RUNS)
      .map((node) => (node.nodes === undefined ? node : { ...node, nodes: without(node.nodes) }));
  page.answers["analysis/tree"] = {
    ...whole,
    branches: whole.branches.map((branch) => ({ ...branch, nodes: without(branch.nodes) })),
  };
  page.answers["write/analysis/compare-runs"] = () => {
    page.answers["analysis/tree"] = whole;
    page.changed("analysis:results");
    return { select: TWO_RUNS, tool: "analysis:data" };
  };
  const [first, second] = ["runs/charged-tube/b", "runs/charged-tube/a"];
  await page.execute("analysis:compare-runs", { first, second });
  await eventually(() => written("compare-runs")).toEqual([{ root: "/project", first, second }]);
  expect(page.state()).toMatchObject({ suite: "analysis" });
  await viewOf(TWO_RUNS, "views:table");
});

interface Frame {
  rail_folded: boolean;
  properties_folded: boolean;
  rail_px: number;
}
const frame = (): Frame => structuredClone((page.state().workspace as { frame: Frame }).frame);

test("test_ver112_i_analysis_opens_in_layout_b_tiles_lays_out_four_and_reset_gives_b_again", {
  tags: ["ci"],
}, async () => {
  const start = frame();
  expect([start.rail_folded, start.properties_folded]).toEqual([false, false]);
  await page.execute("analysis:lay-out-tiles", { asked: true });
  await eventually(() => (page.state().boxes as unknown[]).length).toBe(4);
  for (const view of opened()) await eventually(() => revision(view)).toBeGreaterThan(0);
  const boxes = await areas(page);
  const at = (kind: string, source: string): [number, number] => {
    const [box, ...more] = boxes.filter(
      ({ views: [first] }) => first.startsWith(`${kind}?`) && first.split("source=")[1].split("&")[0] === source,
    );
    expect(more).toEqual([]);
    return [box.left, box.top];
  };
  const [drawing, line] = [at("views:map", "analysis/map"), at("views:plot", "analysis/line")];
  const [table, bias] = [at("views:table", "analysis/quantities"), at("views:plot", "analysis/global")];
  expect([line[1], bias[1]]).toEqual([drawing[1], table[1]]);
  expect(drawing[1]).toBeLessThan(table[1]);
  expect([table[0], bias[0]]).toEqual([drawing[0], line[0]]);
  expect(drawing[0]).toBeLessThan(line[0]);
  await eventually(() => frame().properties_folded).toBe(true);
  await eventually(() => frame().rail_px).toBeLessThan(start.rail_px);
  // The tree beside the tiles breaks a run's time before its offset too, and cuts none of it.
  const tree = document.querySelector<HTMLElement>(".np-RailScroll") as HTMLElement;
  const times = [...tree.querySelectorAll(".np-Time > span")];
  expect(times.length).toBeGreaterThan(0);
  const right = tree.getBoundingClientRect().left + tree.clientWidth;
  const end = (): number => Math.max(...times.map((time) => time.getBoundingClientRect().right));
  await eventually(end).toBeLessThanOrEqual(right);
  // Nor in the wider font of a machine without the workbench's own.
  wideFont();
  await page.quiet();
  expect(end()).toBeLessThanOrEqual(right);
  // There the + of a branch's head passed the pane's edge, and the tree scrolled sideways.
  expect(tree.scrollWidth).toBeLessThanOrEqual(tree.clientWidth);
  await page.execute("workspace:reset-layout", { asked: true });
  await eventually(() => opened().length).toBe(1);
  await eventually(frame).toEqual(start);
});

test("test_ver142_h_tiles_laid_out_at_700_px_stand_one_under_another_and_two_by_two_once_the_window_is_wide", {
  tags: ["ci"],
}, async () => {
  const start = frame();
  await window_.viewport(700, 900);
  onTestFinished(() => window_.viewport(1440, 900));
  await page.execute("analysis:lay-out-tiles", { asked: true });
  await eventually(() => (page.state().boxes as unknown[]).length).toBe(4);
  const sorted = async () => (await areas(page)).toSorted((one, other) => one.top - other.top || one.left - other.left);
  await eventually(async () => (await sorted()).every((box) => box.width >= 700 - 2 * 8)).toBe(true);
  const column = await sorted();
  for (const [at, box] of column.slice(1).entries()) {
    expect(box.top).toBeGreaterThanOrEqual(column[at].top + column[at].height);
  }
  const kinds = (boxes: typeof column): string[] =>
    boxes.map(({ views: [first] }) => first.split("source=")[1].split("&")[0]);
  // In the order in which the wide arrangement nests them: the left column's two, then the right one's.
  expect(kinds(column)).toEqual(["analysis/map", "analysis/quantities", "analysis/line", "analysis/global"]);
  await window_.viewport(1440, 900);
  await eventually(async () => new Set((await sorted()).map((box) => Math.round(box.top))).size).toBe(2);
  const wide = await sorted();
  expect(kinds(wide)).toEqual(["analysis/map", "analysis/line", "analysis/quantities", "analysis/global"]);
  expect([wide[0].top, wide[2].top]).toEqual([wide[1].top, wide[3].top]);
  expect([wide[0].left, wide[1].left]).toEqual([wide[2].left, wide[3].left]);
  await page.execute("workspace:reset-layout", { asked: true });
  await eventually(frame).toEqual(start);
});

test("test_ver120_i_a_press_from_one_tile_to_another_is_no_place_that_back_returns_to", { tags: ["ci"] }, async () => {
  await page.execute("analysis:lay-out-tiles", { asked: true });
  await eventually(() => (page.state().boxes as unknown[]).length).toBe(4);
  await page.quiet();
  const { trail, activeView } = page.state();
  const values = opened().find((view) => view.includes("quantities")) as string;
  for (const view of [values, activeView as string, values]) {
    const panel = all("[data-view-id]").find((each) => each.dataset.viewId === view);
    await pressed(`[role='tab'][aria-controls='${panel?.id}']`);
    await eventually(() => page.state().activeView).toBe(view);
    await page.quiet();
  }
  expect(page.state().trail).toBe(trail);
});

test("test_ver112_i_with_the_tree_folded_no_strip_stands_and_analysis_carries_no_count", async () => {
  await page.execute("app:toggle-rail");
  await eventually(() => frame().rail_folded).toBe(true);
  await eventually(() => all("[data-region='rail']")[0]?.getBoundingClientRect().width ?? 0).toBe(0);
  const names = all("[data-region='suites'] [data-suite='analysis']").map((each) => each.getAttribute("aria-label"));
  expect(names).toEqual(["Analysis"]);
});

test("test_ver112_i_a_runs_name_stands_whole_in_the_tree_and_its_mark_stays_while_it_is_selected_or_pointed_at", async () => {
  const marked = branch("data").flatMap(function every(node: Node): Node[] {
    return [node, ...(node.nodes ?? []).flatMap(every)];
  });
  const [first_, other] = marked.filter((each) => each.mark && (each.actions ?? []).length > 0);
  await pressed(row(first_.id));
  await eventually(() => all(`${row(first_.id)} [data-mark]`).length).toBe(1);
  const at = middle(await found(row(other.id)));
  await commands.mouse([{ do: "move", ...at }]);
  await eventually(() => first(`${row(other.id)} .np-RowMenu`).matches(":hover, [role=row]:hover *")).toBe(true);
  for (const { id, label } of [first_, other]) {
    const [name, mark, menu] = [".np-RowLabel", "[data-mark]", ".np-RowMenu"].map((part) =>
      first(`${row(id)} ${part}`),
    );
    expect(name.textContent).toBe(label);
    expect(mark.checkVisibility({ opacityProperty: true, visibilityProperty: true })).toBe(true);
    // Neither the mark nor the button stands over a line of the name, nor does the row's edge cut one.
    const edge = first(row(id)).getBoundingClientRect();
    const boxes = [mark, menu].map((each) => each.getBoundingClientRect());
    for (const line of name.getClientRects()) {
      expect(line.right).toBeLessThanOrEqual(edge.right + 0.5);
      expect(
        boxes.some((box) => line.right > box.left + 1 && line.top < box.top + 9 && line.bottom > box.top + 9),
      ).toBe(false);
    }
  }
});

test("test_ver112_i_no_line_of_a_name_in_the_tree_ends_inside_a_word_or_a_time_or_before_a_hyphen", async () => {
  // The points of a sweep stand four levels deep: beside their marks, *charged-tube* broke as "charged / -tube,".
  const tree = structuredClone(page.answers["analysis/tree"]) as { branches: { nodes: Node[] }[] };
  const points = tree.branches[0].nodes.flatMap((node) => (node.nodes ?? []).flatMap((each) => each.nodes ?? []));
  expect(points.length).toBeGreaterThan(1);
  points.forEach((point, k) => {
    const label = `charged-tube, +50\u202fmV, 2026-12-22T11:10:2${k}+01:00`;
    Object.assign(point, { label, mark: "warning", word: "7 deviations" });
  });
  page.answers["analysis/tree"] = tree as unknown as (typeof page.answers)[string];
  page.changed("analysis:results");
  await eventually(() => all(`${row(points[1].id)} .np-RowLabel`)[0]?.textContent).toBe(points[1].label);
  expect([window.innerWidth, window.innerHeight]).toEqual([1440, 900]);
  const names = all("[data-region='rail'] [data-suite-tree] .np-Row[data-node] .np-RowLabel");
  expect(names.length).toBeGreaterThan(points.length);
  wholeLines(names);
  // Nor in the wider font of a machine without the workbench's own.
  wideFont();
  await page.quiet();
  wholeLines(names);
  // Nor does a tree dragged a little narrower, which breaks a time before its offset too, cut one at its row's end.
  const width = frame().rail_px;
  await drag(middle(first("[data-separator='rail_px']")), { x: -8, y: 0 });
  await eventually(() => frame().rail_px).toBe(width - 8);
  await page.quiet();
  const past = names.flatMap((name) => {
    const { right } = (name.closest("[role='row']") as HTMLElement).getBoundingClientRect();
    return [...name.querySelectorAll(".np-Time > span")].map((time) => time.getBoundingClientRect().right - right);
  });
  expect(past.length).toBeGreaterThan(points.length);
  expect(Math.max(...past)).toBeLessThanOrEqual(0);
});

/** Each name's lines break where they may and end in the row, under none of its marks. */
function wholeLines(names: HTMLElement[]): void {
  const range = document.createRange();
  for (const name of names) {
    // The name's letters, each with the text it stands in: a time in the name has two of its own.
    const walker = document.createTreeWalker(name, NodeFilter.SHOW_TEXT);
    const letters: [Text, number][] = [];
    while (walker.nextNode()) {
      const text = walker.currentNode as Text;
      for (let at = 0; at < text.data.length; at += 1) letters.push([text, at]);
    }
    const said = name.textContent ?? "";
    const box = (at: number): DOMRect => {
      const [text, place] = letters[at];
      range.setStart(text, place);
      range.setEnd(text, place + 1);
      return range.getBoundingClientRect();
    };
    // A break is seen between a sign and the next that draws ink: spaces alone, or a hyphen, may stand at it.
    let last = 0;
    for (let at = 1; at < said.length; at += 1) {
      if (said[at] === " ") continue;
      if (box(at).top > box(last).top + 4) expect(said.slice(last, at), said).toMatch(/^.* +$|^-$|^T$/);
      last = at;
    }
    // Nor does a line end past its row.
    const end = (name.closest("[role='row']") as HTMLElement).getBoundingClientRect().right;
    for (let at = 0; at < said.length; at += 1) expect(box(at).right, said).toBeLessThanOrEqual(end);
    // Neither the marks nor the button stand over a line of the name.
    const line = name.closest(".np-Row") as HTMLElement;
    const over = [...line.querySelectorAll(".np-RowEnd, .np-RowMenu")].map((each) => each.getBoundingClientRect());
    for (const drawn of name.getClientRects())
      for (const { left, right, top, bottom } of over) {
        const [across, down] = [
          Math.min(drawn.right, right) - Math.max(drawn.left, left),
          Math.min(drawn.bottom, bottom) - Math.max(drawn.top, top),
        ];
        // A line's box is taller than its letters by up to 3 px.
        expect(across > 1 && down > 3, said).toBe(false);
      }
  }
}

test("test_ver102_q_a_suites_tree_scrolls_under_its_panes_head_its_counts_in_one_column_and_its_guides_unbroken", async () => {
  const rail = first("[data-region='rail']");
  const head = first(".np-PaneHeadRow", rail);
  const [top, scroll] = [head.getBoundingClientRect().top, first(".np-RailScroll", rail)];
  await window_.viewport(1440, 420);
  onTestFinished(() => window_.viewport(1440, 900));
  await eventually(() => scroll.scrollHeight > scroll.clientHeight).toBe(true);
  scroll.scrollTop = scroll.scrollHeight;
  await eventually(() => scroll.scrollTop).toBeGreaterThan(0);
  expect(rail.scrollHeight).toBeLessThanOrEqual(rail.clientHeight);
  expect(head.getBoundingClientRect().top).toBe(top);
  const counts = all("[data-region='rail'] [data-branch] > .np-Count");
  expect(counts.length).toBeGreaterThan(2);
  expect(new Set(counts.map((each) => Math.round(each.getBoundingClientRect().right))).size).toBe(1);
  // A row draws the guide of every level above it: one under a head, three at the fourth level.
  const levels = [2, 3, 4].map((level) => first(`[data-region='rail'] [role='row'][data-level='${level}']`));
  const guides = levels.map((each) => getComputedStyle(each).backgroundImage.split("linear-gradient(").length - 1);
  expect(guides).toEqual([1, 2, 3]);
});

test("test_ver102_q_the_head_of_a_node_of_a_suites_tree_names_the_node_alone", { tags: ["ci"] }, async () => {
  await select(POTENTIAL);
  const [node] = branch("groups").filter((each) => each.id === POTENTIAL);
  await eventually(() => first("[data-region='properties'] .np-PaneHead").textContent).toBe(node.label);
});

// -- (j) the maps -------------------------------------------------------------------------------------------------

const float32 = (values: ArrayLike<number | null>): Float32Array =>
  Float32Array.from(values, (each) => (each === null ? Number.NaN : each));
const colouredBy = (view: string): Float32Array =>
  float32((page.measure(view, "values") as { field: { values: ArrayLike<number | null> } }).field.values);

test("test_ver112_j_a_map_draws_its_surface_and_with_arrows_on_their_segments", { tags: ["ci"] }, async () => {
  // Arrows drawn as one polyline would join each arrow's head to the next arrow's tail.
  await select(POTENTIAL);
  const potential = await viewOf(POTENTIAL, "views:map");
  const { arrays } = map("potential");
  const drawn = await framed(potential);
  expect(drawn.coloured).toEqual(["field"]);
  expect(drawn.triangles).toBe(arrays["field.triangles"].shape[0]);
  expect(colouredBy(potential)).toEqual(float32(arrays["field.values"].values as Float32Array));
  await select(FLOW);
  const flow = await viewOf(FLOW, "views:map");
  await eventually(() => probe(flow)?.shown).toContain("arrows");
  const arrows = headOf("u_z").layers.filter((each) => each.id === "arrows");
  expect(arrows).toMatchObject([{ kind: "lines", segments: true }]);
  expect(map("u_z").arrays["arrows.points"].values.length).toBeGreaterThan(0);
});

test("test_ver112_f_a_solved_map_says_the_value_under_the_pointer_after_its_place", async () => {
  // The line said r and z alone (RUL-8.16-13). The value is the map's own by test_gui_analysis_side.py.
  const asked: Record<string, unknown>[] = [];
  page.answers["analysis/value"] = (query: Record<string, unknown>) => {
    asked.push(query);
    return { value: 0.0421, text: "42.1 mV" };
  };
  await select(POTENTIAL);
  const view = await viewOf(POTENTIAL, "views:map");
  await framed(view);
  const canvas = await still(() => middle(first(".np-map", panel(view))));
  await commands.mouse([{ do: "move", ...canvas }]);
  await eventually(() => probe(view).readout).toMatch(/r = .+ nm, z = .+ nm, 42\.1 mV$/);
  expect(asked.at(-1)).toMatchObject({ group: "potential" });
  expect(page.errors).toEqual([]);
});

test("test_a_maps_streamlines_and_a_cut_between_two_points_show_and_its_dragged_end_is_written", {
  tags: ["ci"],
}, async () => {
  // A thin smoke test of WP8.24's maps: their values are the side test's (VER-114 (k)).
  await select(FLOW);
  const flow = await viewOf(FLOW, "views:map");
  const drawn = revision(flow);
  changing(() => {
    const scene = map("u_z");
    const [arrows] = headOf("u_z").layers.filter((each) => each.id === "arrows");
    const points = `streamlines.points`;
    scene.arrays[points] = { ...scene.arrays["arrows.points"], name: points };
    headOf("u_z").layers.push({ ...arrows, id: "streamlines", points } as typeof arrows);
  });
  await eventually(() => revision(flow)).toBeGreaterThan(drawn);
  await eventually(() => probe(flow).shown).toContain("streamlines");

  const ends: [number, number][] = [
    [0, -13],
    [0, 13],
  ];
  changing(() => {
    const scene = map("potential");
    const [outline] = headOf("potential").layers.filter((each) => each.kind === "lines");
    const points = "cut/axis.points";
    const of = scene.arrays[(outline as unknown as { points: string }).points];
    scene.arrays[points] = { ...of, name: points, shape: [2, 2], values: new Float32Array(ends.flat()) };
    headOf("potential").layers.push({ ...outline, id: "cut/axis", points } as typeof outline);
    const held = marks("potential");
    held.cuts = [];
    held.vertices = { layer: "cut/axis", points: ends, closed: false } as unknown as Marks["vertices"];
    held.writes.vertex = "analysis/ends";
    held.context = { ...held.context, cut: "axis" };
  });
  await select(POTENTIAL);
  const view = await viewOf(POTENTIAL, "views:map");
  await eventually(() => probe(view)?.vertices ?? []).toHaveLength(2);
  await eventually(() => probe(view).shown).toContain("cut/axis");
  answering<{ index: number; r_nm: number; z_nm: number }>("ends", ({ index, r_nm, z_nm }) => {
    ends[index] = [r_nm, z_nm];
    Object.assign(marks("potential").vertices ?? {}, { points: ends });
  });
  // The canvas under the marks takes the pointer: the end need only stand still. A draw may have it gone for a moment.
  await drag(await still(() => middle(first("[data-vertex='1']", panel(view)))), { x: 40, y: 60 });
  await eventually(() => written("ends").length).toBe(1);
  const [sent] = written("ends");
  expect(sent).toMatchObject({ root: "/project", group: "potential", cut: "axis", index: 1 });
  expect(sent.z_nm).toBeLessThan(13);
  expect(sent.r_nm).toBeGreaterThan(0);
  await eventually(() => probe(view).vertices).toEqual([
    [0, -13],
    [sent.r_nm, sent.z_nm],
  ]);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

/** Answer the group's form and strip as the server does where its view is set. */
function viewsSet(): void {
  answering<{ value: string }>("set", ({ value }) => {
    nodeOf("groups", COMPARED).draws = value;
    for (const [key, answer] of Object.entries(page.answers)) {
      if (!/^analysis\/(pair|difference)\?/.test(key)) continue;
      const chooser = (answer as { head: MapHead }).head.choosers?.find((each) => each.id === "view");
      if (chooser !== undefined) chooser.value = value;
    }
  });
}

test("test_ver112_j_the_comparison_draws_mirrored_side_by_side_and_as_a_difference_outlined", {
  tags: ["ci"],
}, async () => {
  viewsSet();
  const label = { value: 1, r_nm: 2, z_nm: 0 };
  // The probe's one mark on each half of the mirrored map.
  (page.answers["analysis/pair_marks?group=tube-bias"] as Marks).probes = [
    { ...label, r_nm: -2, text: "Probe p1 at r = 2 nm, z = 0 nm: −1 mV" },
    { ...label, text: "Probe p1 at r = 2 nm, z = 0 nm: 1 mV" },
  ] as Marks["probes"];
  // Its marks are read by the name the scene gives.
  await select(COMPARED);
  await viewOf(COMPARED, "views:map");
  const compared = (): string[] => viewsOf(COMPARED, "views:map");
  const drawnAs = async (how: string, source: string, sides: number): Promise<MapProbe[]> => {
    const view = compared().at(-1) ?? "";
    await userEvent.selectOptions(await found("select[data-chooser='view']", panel(view)), how);
    // The open views are the new drawing's alone, with no reset: its views opened, the last drawing's closed (WB-117).
    await eventually(
      () =>
        compared().length === Math.max(sides, 1) &&
        compared().every(
          (view) => decodeURIComponent(view).includes(`source=${source}`) && view.includes("side=") === sides > 0,
        ),
    ).toBe(true);
    return Promise.all(compared().map(framed));
  };
  const [pair] = await drawnAs("mirrored", "analysis/pair", 0);
  const mirrored = map("tube-bias", "pair");
  expect(pair.triangles).toBe(mirrored.arrays["field.triangles"].shape[0]);
  const radii = (mirrored.arrays["field.points"].values as Float32Array).filter((_, at) => at % 2 === 0);
  expect(Math.min(...radii)).toBeLessThan(0);
  expect(Math.max(...radii)).toBeGreaterThan(0);
  expect(Object.keys(headOf("tube-bias", "pair").bars)).toHaveLength(1);
  // Each run's value stands on that run's half: opened over the axis, the two labels cross.
  await eventually(() => all(".np-map-probe text").length).toBe(2);
  await eventually(() => {
    const [left, right] = all(".np-map-probe text").map((each) => each.getBoundingClientRect());
    return right.left - left.right;
  }).toBeGreaterThan(0);

  const sides = await drawnAs("side_by_side", "analysis/pair", 2);
  expect(sides.map((each) => [each.linked, each.coloured])).toEqual([
    [true, ["field"]],
    [true, ["field"]],
  ]);
  const [difference] = await drawnAs("difference", "analysis/difference", 0);
  expect(difference.shown).toEqual(expect.arrayContaining(["field", "outline"]));
  expect(difference.coloured).toEqual(["field"]);
  expect(written("set").map((each) => [each.item, each.field, each.value])).toEqual([
    [COMPARED, "view", "mirrored"],
    [COMPARED, "view", "side_by_side"],
    [COMPARED, "view", "difference"],
  ]);
});

test("test_a_map_of_a_run_out_of_date_says_so_over_it_and_the_line_leaves_with_the_change", {
  tags: ["ci"],
}, async () => {
  const first = branch("groups").find((each) => each.icon === "map")?.id ?? "";
  await select(first);
  await framed(await viewOf(first, "views:map"));
  const line = (): (string | null)[] =>
    all(".np-views-map .np-views-stale")
      .filter((each) => each.checkVisibility())
      .map((each) => each.textContent);
  expect(line()).toEqual([]);
  const said = "Continuum model charged-tube: Reservoir radius was 30 nm, now 32 nm.";
  const read = decodeURIComponent(viewsOf(first)[0]).split("source=")[1].split("&")[0].split("/")[1];
  const stale = (words: string | null): void => {
    Object.assign(headOf(first.split("/").at(-1) ?? "", read), { stale: words });
    const shown = nodeOf("data", SHOWN);
    if (words === null) delete shown.stale;
    else shown.stale = words;
    page.changed("study:stale");
  };
  stale(said);
  await eventually(() => line().join()).toContain("Reservoir radius was 30");
  await eventually(() => all(`${row(SHOWN)} [data-stale]`)[0]?.title).toMatch(/^Out of date/);
  stale(null);
  await eventually(line).toEqual([]);
  await eventually(() => all(`${row(SHOWN)} [data-stale]`).length).toBe(0);
});

const barNumbers = async (height: number): Promise<void> => {
  // In a low window the numbers come to stand over one another, or zero is the one dropped.
  await window_.viewport(1440, height);
  await select(POTENTIAL);
  const view = await viewOf(POTENTIAL, "views:map");
  await framed(view);
  await eventually(() => all("[data-zero]", panel(view)).some((each) => each.checkVisibility())).toBe(true);
  const boxes = (): DOMRect[] =>
    all(":is(.np-map-bar-end, .np-map-bar-tick-text)", panel(view))
      .filter((each) => getComputedStyle(each).visibility !== "hidden")
      .map((each) => each.getBoundingClientRect())
      .sort((a, b) => a.top - b.top);
  await eventually(() => boxes().length).toBeGreaterThan(2);
  await eventually(() =>
    boxes()
      .slice(1)
      .every((each, at) => boxes()[at].bottom <= each.top + 0.5),
  ).toBe(true);
};
test("test_a_maps_bar_numbers_zero_and_no_number_crosses_another", { tags: ["ci"] }, () => barNumbers(900));
test("test_a_maps_bar_numbers_zero_and_no_number_crosses_another_in_a_low_window", () => barNumbers(420));

test("test_a_mirrored_maps_cut_stands_on_both_halves_and_no_label_covers_another", { tags: ["ci"] }, async () => {
  // Two cuts 0.2 nm apart and a probe between them: drawn at one place, no label could be read.
  changing(() => {
    nodeOf("groups", COMPARED).draws = "mirrored";
    const held = page.answers["analysis/pair_marks?group=tube-bias"] as Marks;
    const [axis] = held.cuts;
    for (const [id, at_nm] of [["c1", 0.4] as const, ["c2", 0.6] as const])
      held.cuts.push({ ...axis, id, at_nm, text: `Cut ${id}, r = ${at_nm} nm` });
    held.probes = [
      { r_nm: -0.5, z_nm: 9.5, value: 1.9786, text: "Probe p1 at r = 0.5 nm, z = 9.5 nm: 1.979 mV" },
      { r_nm: 0.5, z_nm: 9.5, value: -1.9798, text: "Probe p1 at r = 0.5 nm, z = 9.5 nm: −1.98 mV" },
    ] as Marks["probes"];
  });
  // The tree's read names how the group is drawn, before its views are opened.
  await page.quiet();
  await select(COMPARED);
  const view = await viewOf(COMPARED, "views:map");
  await framed(view);
  const at = (cut: string): number[] =>
    all(`[data-cut='${cut}'] line.np-map-mark`, panel(view)).map((each) => Number(each.getAttribute("x1")));
  await eventually(() => [at("c2").length, at("axis").length]).toEqual([2, 1]);
  const [[centre], pair] = await still(() => [at("axis"), at("c2")]);
  const [low, high] = pair.map((each) => each - centre).toSorted((a, b) => a - b);
  expect(low).toBeLessThan(0);
  expect(high).toBeGreaterThan(0);
  expect(Math.abs(low + high)).toBeLessThanOrEqual(0.01);
  const labels = (): { words: string; box: DOMRect }[] =>
    all(":is(.np-map-cut-label, .np-map-probe) text", panel(view)).map((each) => ({
      words: each.textContent ?? "",
      box: each.getBoundingClientRect(),
    }));
  for (const words of ["Probe p1", "Cut c2"])
    await eventually(() => labels().filter((each) => each.words.startsWith(words))).toHaveLength(2);
  const crossing = (): string[] =>
    labels().flatMap(({ words, box }, k) =>
      labels()
        .slice(0, k)
        .filter(
          ({ box: other }) =>
            !(box.right <= other.left || other.right <= box.left || box.bottom <= other.top || other.bottom <= box.top),
        )
        .map((other) => `${words} over ${other.words}`),
    );
  await eventually(crossing).toEqual([]);
});

type Point = [number, number, number];
interface TurnedProbe {
  parts: { id: string; mapped: boolean; opacity: number; colours: Point | null }[];
  camera: { position: Point; focal: Point };
  frames: number;
}

/** Turn the shown run in 3D from its node's menu; give the view of its map group, once it is drawn. */
async function turned(): Promise<string> {
  await revolving();
  await pressed(`[data-node-menu='${SHOWN}']`);
  await pressed(() => named("[role='menuitem']", "Turn in 3D"));
  await eventually(() => page.state().selection).toBe(TURNED);
  await found(field("group", "quantity"));
  const view = await viewOf(TURNED, "views:revolved");
  await eventually(() => page.probe(view)?.frames ?? 0).toBeGreaterThan(0);
  expect(written("act")).toEqual([{ root: "/project", node: SHOWN, action: "revolve" }]);
  return view;
}
/** Whether each coordinate stands where it did, as `numpy.allclose` reads it. */
const same = (a: Point, b: Point): boolean =>
  a.every((each, at) => Math.abs(each - b[at]) <= 1e-8 + 1e-5 * Math.abs(b[at]));

test("test_ver112_j_a_revolution_draws_its_parts_turns_by_the_keys_and_is_built_once_through_a_move", {
  tags: ["ci"],
}, async () => {
  // A second view in the area, so that the revolution can be split off from it and moved.
  await select(POTENTIAL);
  await viewOf(POTENTIAL, "views:map");
  // The count runs over the file's tests, which turn the same run.
  const mounts = (): number => (page.state().mounts as Record<string, number>)[viewsOf(TURNED)[0]] ?? 0;
  const turns = Object.entries(page.state().mounts as Record<string, number>)
    .filter(([id]) => decodeURIComponent(id).includes(`item=${TURNED}`))
    .reduce((sum, [, count]) => sum + count, 0);
  const view = await turned();
  const start = structuredClone(probe<TurnedProbe>(view));
  const { parts } = (page.answers[REVOLVED] as Arrays).head as unknown as RevolvedHead;
  expect(start.parts.map((each) => each.id)).toEqual(parts.map((each) => each.id));
  await focused(() => found(".np-revolved", panel(view)));
  await userEvent.keyboard("{ArrowRight}");
  await eventually(() => probe<TurnedProbe>(view).frames).toBeGreaterThan(start.frames);
  const after = probe<TurnedProbe>(view).camera;
  expect(same(after.position, start.camera.position)).toBe(false);
  expect(same(after.focal, start.camera.focal)).toBe(true);
  await page.execute("workspace:split-right");
  await eventually(() => groups().length).toBe(2);
  await page.execute("workspace:move-to-next");
  await eventually(() => page.state().activeView).toBe(view);
  expect(mounts() - turns).toBe(1);
  expect((page.state().probes as Record<string, { contextLost: number }>)[view].contextLost).toBe(0);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver112_j_a_materials_opacity_is_the_forms_and_an_unmapped_one_grey_unless_coloured", {
  tags: ["ci"],
}, async () => {
  // The sodium's concentration maps the fluid alone: the protein is drawn from its own elements.
  const view = await turned();
  const part = (id: string) => probe<TurnedProbe>(view).parts.find((each) => each.id === id);
  answering<{ field: string; value: string }>("set", ({ field: path, value }) => {
    const [, id, what] = path.split(".");
    const held = ((page.answers[REVOLVED] as Arrays).head as unknown as RevolvedHead).parts.find(
      (each) => each.id === id,
    );
    Object.assign(held ?? {}, { [what]: what === "opacity" ? Number(value) : value });
    fieldOf(TURNED, path).value = what === "opacity" ? Number(value) : value;
  });
  const typed = async (path: string, text: string): Promise<void> => {
    await userEvent.fill(await found(`${field("group", path)} input`), text);
    await userEvent.keyboard("{Enter}");
  };
  // The grey of an unmapped part on the light canvas, #bcb8ae.
  const grey = [0xbc / 255, 0xb8 / 255, 0xae / 255];
  expect(part("protein")?.mapped).toBe(false);
  for (const [k, each] of (part("protein")?.colours ?? [0]).entries()) expect(each).toBeCloseTo(grey[k], 6);
  await typed("materials.electrolyte.opacity", "0.4");
  await eventually(() => part("electrolyte")?.opacity).toBeCloseTo(0.4, 6);
  await typed("materials.protein.colour", "#ff0000");
  await eventually(() => part("protein")?.colours).toEqual([1, 0, 0]);
  expect(part("electrolyte")?.mapped).toBe(true);
  for (const [k, each] of (part("membrane")?.colours ?? [0]).entries()) expect(each).toBeCloseTo(grey[k], 6);
  expect(written("set").map((each) => [each.item, each.field, each.value])).toEqual([
    [TURNED, "materials.electrolyte.opacity", "0.4"],
    [TURNED, "materials.protein.colour", "#ff0000"],
  ]);
});

// -- (k) the bottom panel's tables --------------------------------------------------------------------------------

const BOTTOM = "[data-region='bottom']";
const TABS = `${BOTTOM} [role='tab']`;
const tabNames = (): (string | undefined)[] => all(TABS).map((each) => each.textContent?.trim());
const chosen = (): (string | undefined)[] =>
  all(`${TABS}[aria-selected='true']`).map((each) => each.textContent?.trim());
/** The cells of each row of the table the bottom panel shows; a number cell's text is its box's. */
const bottomRows = (): string[][] =>
  all<HTMLTableRowElement>(`${BOTTOM} .np-PanelView tbody tr:not(.np-views-group)`).map((each) =>
    [...each.children].map((cell) => cell.querySelector("input")?.value ?? cell.textContent ?? ""),
  );

async function tab(name: string): Promise<void> {
  await pressed(() => named(TABS, name));
  await found(`${BOTTOM} .np-PanelView .np-ViewContent :is(table, p)`);
}

test("test_ver112_k_the_tables_are_bottom_tabs_in_analysis_alone_and_another_suite_opens_queue", {
  tags: ["ci"],
}, async () => {
  await page.execute("app:show-queue");
  await tab("Cut values");
  const shared = ["Queue", "Requests", "Log", "Problems", "Changed values"];
  const analysis = [...shared, "Probes", "Quantities", "Cut values", "Console"];
  const stand = (names: string[], picked: string) =>
    eventually(() => ({ names: tabNames(), chosen: chosen() })).toEqual({ names, chosen: [picked] });
  await stand(analysis, "Cut values");
  await page.execute("app:suite-study");
  await stand([...shared, "Console"], "Queue");
  await page.execute("app:suite-analysis");
  await stand(analysis, "Cut values");
});

const probesTable = (): TableScene => page.answers["analysis/probes"] as TableScene;
const PROBE_ROW = `${BOTTOM} .np-PanelView tr[data-key='probe/p1']`;
const probeBox = (path: string): string => `${PROBE_ROW} input[data-field='${path}']`;

/** One probe at (0.5, 1) nm in the answers that show it, and the *Probes* tab open. */
async function probesTabWithOne(): Promise<void> {
  const [cut] = branch("marks");
  const pane = structuredClone(paneOf(CUT, "marks"));
  const number = fieldOf(CUT, "at_nm", "marks");
  Object.assign(pane.sections[0], {
    fields: ["r_nm", "z_nm"].map((id) => ({ ...number, id, label: id[0], value: id === "r_nm" ? 0.5 : 1 })),
  });
  changing(() => {
    page.answers["analysis/pane?item=analysis/marks:probe/p1&tool=analysis:marks"] = pane;
    branch("marks").unshift({ ...cut, id: "analysis/marks:probe/p1", label: "Probe p1", icon: "probe" });
    Object.assign(probesTable(), {
      rows: [["p1", "0.5", "1", "12.49", "0.9969", "0.9969"]],
      values: [[null, 0.5, 1, 12.48825136859356, 0.9968656028981789, 0.9968871609044581]],
      keys: ["probe/p1"],
      edits: [[null, "r_nm", "z_nm", null, null, null]],
      notes: [],
    });
  });
  await page.execute("app:show-queue");
  await tab("Probes");
  await found(probeBox("r_nm"));
}
const probeForm = (): Field[] => paneOf("analysis/marks:probe/p1", "marks").sections[0].fields;

test("test_ver112_k_a_probes_r_and_z_typed_in_its_row_are_its_marks_and_its_forms", { tags: ["ci"] }, async () => {
  // A box that writes nothing, or writes its text to the other field, leaves the probe where the map and its form
  // still show it.
  await probesTabWithOne();
  answering<{ field: string; value: string }>("edit", ({ field: path, value }) => {
    const at = path === "r_nm" ? 1 : 2;
    Object.assign(probesTable().rows[0], { [at]: value.replace("-", "\u2212") });
    Object.assign(probesTable().values?.[0] ?? [], { [at]: Number(value) });
    Object.assign(probeForm()[at - 1], { value: Number(value) });
  });
  const sent = (): unknown[] => written("edit").map((each) => [each.key, each.field, each.value]);
  await userEvent.fill(await found(probeBox("r_nm")), "0.25");
  await userEvent.keyboard("{Enter}");
  await eventually(sent).toEqual([["probe/p1", "r_nm", "0.25"]]);
  await eventually(() => bottomRows()[0]?.[1]).toBe("0.25");
  await userEvent.fill(await found(probeBox("z_nm")), "-2");
  await userEvent.keyboard("{Tab}");
  await eventually(sent).toEqual([
    ["probe/p1", "r_nm", "0.25"],
    ["probe/p1", "z_nm", "-2"],
  ]);
  await select("analysis/marks:probe/p1", "marks");
  const typed = (path: string): number =>
    Number(all<HTMLInputElement>(`${field("marks", path)} input`)[0]?.value.replace("\u2212", "-"));
  await eventually(() => [typed("r_nm"), typed("z_nm")]).toEqual([0.25, -2]);
});

test("test_ver112_k_a_probes_text_refused_is_said_by_its_box_and_escape_gives_back_the_read", async () => {
  await probesTabWithOne();
  const refusal = "A probe's r is a finite number in nm, not abc.";
  page.answers["write/analysis/edit"] = () => {
    throw { refusal };
  };
  const box = await found<HTMLInputElement>(probeBox("r_nm"));
  const read = box.value;
  await userEvent.fill(box, "abc");
  await userEvent.keyboard("{Enter}");
  const described = (): string =>
    (first(`${probeBox("r_nm")}[aria-invalid='true']`).getAttribute("aria-describedby") ?? "")
      .split(" ")
      .map((id) => document.getElementById(id)?.textContent ?? "")
      .join(" ");
  await eventually(described).toContain(refusal);
  await eventually(() => all(`${BOTTOM} .np-PanelView .np-views-readout`)[0]?.textContent).toContain(refusal);
  await userEvent.keyboard("{Escape}");
  await eventually(() => {
    const after = first<HTMLInputElement>(probeBox("r_nm"));
    return [after.value, after.getAttribute("aria-invalid")];
  }).toEqual([read, null]);
  expect(written("edit")).toHaveLength(1);
});

test("test_ver112_k_quantities_and_cut_values_show_the_shown_runs_numbers_as_the_library_reads_them", async () => {
  await page.execute("app:show-queue");
  await tab("Quantities");
  await eventually(bottomRows).toEqual((page.answers["analysis/quantities"] as TableScene).rows);
  await tab("Cut values");
  await eventually(bottomRows).toEqual((page.answers["analysis/cuts"] as TableScene).rows);
});

// -- A plot's data and its Python ---------------------------------------------------------------------------------

interface Trace {
  x: number[];
  y: number[];
  mode?: string;
  xaxis?: string;
  yaxis?: string;
  error_y?: { visible?: boolean };
}
interface Axis {
  _offset: number;
  d2p(value: number): number;
}
interface Graph extends HTMLElement {
  data?: Trace[];
  _fullLayout?: Record<string, Axis>;
}
const graph = (view: string): Graph | null => panel(view).querySelector<Graph>(".js-plotly-plot");

test("test_a_section_plot_and_a_measured_file_sent_from_this_computer_show_with_error_bars", {
  tags: ["ci"],
}, async () => {
  // A thin smoke test of WP8.24's plots: their values are the side test's (VER-114 (k)).
  const item = "analysis/groups:section/shown-section1";
  page.answers["analysis/section?group=shown-section1"] = page.answers["analysis/line?group=axial"];
  page.answers[`analysis/pane?item=${item}&tool=analysis:group`] = paneOf(AXIAL);
  answering("act", () => {
    const [line] = branch("groups").filter((each) => each.id === AXIAL);
    branch("groups").push({ ...line, id: item, label: "Potential φ over sections", icon: "section", draws: "section" });
    return { select: item, tool: "analysis:group" };
  });
  await pressed(`[data-node-menu='${SHOWN}']`);
  await pressed(() => named("[role='menuitem']", "Plot over sections"));
  await found(row(item));
  const sections = await viewOf(item, "views:plot");
  await eventually(() => page.probe(sections)?.series).toBe(1);

  await select(AGAINST_BIAS);
  const plot = await viewOf(AGAINST_BIAS, "views:plot");
  answering("set", () => {
    const { series, notes } = against();
    series.push({
      ...series[0],
      id: "dataset-0",
      label: "Measured, measured.csv",
      x: [-50, 0, 50],
      y: [-0.03, 0.001, 0.035],
      errors: [0.003, 0.001, 0.002],
      marks: true,
      joined: false,
    });
    notes.push("Measured, measured.csv, simulated minus measured: RMSE 1.37 nA");
  });
  const sent = "bias,current,err\n-50,-30,3\n0,1,1\n50,35,2\n";
  const input = await found(`${field("group", "measured.file")} [data-file-input]`);
  await userEvent.upload(input, new File([sent], "measured.csv", { type: "text/csv" }));
  await eventually(() => written("set").length).toBe(1);
  const [write] = page.writes.filter((each) => each.name === "analysis/set");
  expect(write.values).toMatchObject({ item: AGAINST_BIAS, tool: "analysis:group", field: "measured.file" });
  const [[, file], ...more] = Object.entries(write.files);
  expect(more).toEqual([]);
  expect([file.name, await file.text()]).toEqual(["measured.csv", sent]);
  const measured = (): boolean =>
    (graph(plot)?.data ?? []).some((trace) => trace.mode === "markers" && trace.error_y?.visible === true);
  await eventually(measured).toBe(true);
  await eventually(() => panel(plot).textContent).toContain("RMSE");
  await page.quiet();
  expect(page.errors).toEqual([]);
});

const ADDRESS = "http://127.0.0.1:39971/?file=axial.py&access_token=recorded";

/** Marimo's server as the page's reads of a notebook's address find it: starting, until the test sets its answer. */
function marimo(): { answer: { address: string | null; refused: string | null }; reads: () => number } {
  const file = "notebooks/axial.py";
  page.answers["write/analysis/notebook"] = { file };
  const reads = (): number => page.asked.filter((each) => each.startsWith("analysis/notebook_address?")).length;
  const served = { answer: { address: null, refused: null }, reads };
  page.answers["analysis/notebook_address"] = (asked: Record<string, unknown>) => {
    expect(asked).toEqual({ root: "/project", file });
    return served.answer;
  };
  return served;
}

const script = (group: string): string => (page.answers[`analysis/python?group=${group}`] as { script: string }).script;

test("test_ver115_m_copy_python_copies_the_reads_script_and_open_in_marimo_opens_its_address", async () => {
  const copied = clipboard();
  const opening = tabs();
  const served = marimo();
  await select(AXIAL);
  await pressed(form("group", "button[data-action='copy-python']"));
  await eventually(() => copied.text).toBe(script("axial"));
  await pressed(form("group", "button[data-action='open-notebook']"));
  // The tab stays blank while the server starts, and is sent to its address once the page hears that it stands.
  await eventually(served.reads).toBe(1);
  await page.quiet();
  expect([opening.map((each) => each.address), served.reads()]).toEqual([["about:blank"], 1]);
  served.answer = { address: ADDRESS, refused: null };
  page.changed("analysis:notebook");
  await eventually(() => opening.map((each) => each.address)).toEqual([ADDRESS]);
  // Marimo's page is another program's: it is given no handle on this one.
  expect(opening.map((each) => [each.closed, each.opener])).toEqual([[false, null]]);
  expect(written("notebook")).toEqual([{ root: "/project", group: "axial" }]);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver115_m_a_notebook_whose_server_does_not_start_closes_its_tab_and_says_why", async () => {
  const opening = tabs();
  const served = marimo();
  await select(AXIAL);
  await pressed(form("group", "button[data-action='open-notebook']"));
  await eventually(served.reads).toBe(1);
  served.answer = { address: null, refused: "Marimo ended before it answered." };
  page.changed("analysis:notebook");
  await eventually(() => opening.map((each) => [each.address, each.closed])).toEqual([["about:blank", true]]);
  await eventually(() => document.body.textContent).toContain("Marimo ended before it answered.");
});

test("test_ver115_m_a_tab_closed_while_marimo_starts_is_said_and_the_notebook_named", async () => {
  const opening = tabs();
  const served = marimo();
  await select(AXIAL);
  await pressed(form("group", "button[data-action='open-notebook']"));
  await eventually(served.reads).toBe(1);
  // As the user closes it: the address then sent to it opens nothing.
  opening[0].closed = true;
  served.answer = { address: ADDRESS, refused: null };
  page.changed("analysis:notebook");
  await eventually(() => document.body.textContent).toContain("notebooks/axial.py is saved. Open it again.");
  expect(opening.map((each) => each.address)).toEqual(["about:blank"]);
});

test.each([
  ["opens_a_notebook_whose_event_was_lost", { address: ADDRESS, refused: null }],
  ["leaves_no_blank_tab_where_the_server_never_stands", { address: null, refused: null }],
])("test_ver115_m_the_wait_for_marimo_%s", async (_name, last) => {
  const opening = tabs();
  const served = marimo();
  await select(AXIAL);
  await page.quiet();
  vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
  onTestFinished(() => void vi.useRealTimers());
  await pressed(form("group", "button[data-action='open-notebook']"));
  await eventually(served.reads).toBe(1);
  served.answer = last;
  vi.advanceTimersByTime(40_000);
  await eventually(served.reads).toBe(2);
  if (last.address === null) {
    await eventually(() => opening.map((each) => each.closed)).toEqual([true]);
    await eventually(() => document.body.textContent).toContain("Marimo did not start within 40 s.");
  } else {
    await eventually(() => opening.map((each) => each.address)).toEqual([ADDRESS]);
  }
});

test("test_ver115_m_a_plots_strip_offers_its_python_as_icons_and_its_form_with_their_words", {
  tags: ["ci"],
}, async () => {
  // The author's answer on the digest's card copy-python (WB-122): icons alone in the plot's own strip, a map's and a
  // line's, and the form's buttons keep their words beside the icons.
  const copied = clipboard();
  for (const [node, group, kind] of [
    [POTENTIAL, "potential", "views:map"],
    [AXIAL, "axial", "views:plot"],
  ]) {
    await select(node);
    for (const [action, symbol, word] of [
      ["copy-python", "python", "Copy Python"],
      ["open-notebook", "notebook", "Open in Marimo"],
    ]) {
      const each = form("group", `button[data-action='${action}']`);
      await eventually(() => first(each).textContent).toContain(word);
      await eventually(() => all(`${each} [data-icon='${symbol}'] svg`)).toHaveLength(1);
    }
    const view = await viewOf(node, kind);
    // The strip is drawn again by a later read, as its commands: each of its buttons is found anew.
    const strip = (): Promise<HTMLElement> => found("[role='toolbar']", panel(view));
    const copy = async (): Promise<HTMLElement> => named("button", "Copy Python", await strip());
    await eventually(async () => {
      const each = await copy();
      return [each.dataset.tool, all("svg", each).length, each.textContent];
    }).toEqual(["copy-python", 1, ""]);
    await eventually(async () =>
      all("button", await strip()).filter((each) => each.ariaLabel === "Open in Marimo"),
    ).toHaveLength(1);
    copied.text = "";
    await pressed(copy);
    await eventually(() => copied.text).toBe(script(group));
  }
  await page.quiet();
  expect(page.errors).toEqual([]);
});

// -- (l) the shown run --------------------------------------------------------------------------------------------

/** The first series of the plot against the bias whose points are runs, and its first point's run. */
function firstPicked(): { joined: number; run: string } {
  const { series, picks } = against() as unknown as { series: { id: string }[]; picks: Record<string, string[]> };
  const joined = series.findIndex((each) => each.id in picks);
  return { joined, run: picks[series[joined].id][0] };
}
const PICKED = "Shown run: charged-tube, \u221250 mV.";
const COPY = "Shown: charged-tube, \u221250 mV";

/** Answer a point picked as the server does: its run is the shown one, and *Follow newest* sets it back. */
function picking(): void {
  const shown = nodeOf("data", SHOWN);
  const newest = structuredClone(shown);
  answering("picked", () => {
    shown.label = COPY;
    shown.actions.unshift({ ...shown.actions[0], id: "follow", label: "Follow newest" });
    return { select: SHOWN, tool: "analysis:data", said: PICKED };
  });
  answering("act", () => {
    Object.assign(shown, newest);
    return { select: SHOWN, tool: "analysis:data" };
  });
}

test("test_ver112_l_a_point_clicked_against_the_bias_shows_its_run_and_follow_newest_sets_it_back", {
  tags: ["ci"],
}, async () => {
  // The sweep's first point is the run at -50 mV, not the newest: only a click that reached the server shows it.
  await select(POTENTIAL);
  const potential = await viewOf(POTENTIAL, "views:map");
  await select(AGAINST_BIAS);
  const plot = await viewOf(AGAINST_BIAS, "views:plot");
  const { joined, run } = firstPicked();
  picking();
  const at = (): { x: number; y: number } | null => {
    const each = graph(plot);
    const [layout, trace] = [each?._fullLayout, each?.data?.[joined]];
    if (each === null || layout === undefined || trace === undefined) return null;
    const [xa, ya] = [
      layout[(trace.xaxis || "x").replace("x", "xaxis")],
      layout[(trace.yaxis || "y").replace("y", "yaxis")],
    ];
    const box = each.getBoundingClientRect();
    return { x: box.left + xa._offset + xa.d2p(trace.x[0]), y: box.top + ya._offset + ya.d2p(trace.y[0]) };
  };
  const drawn = revision(potential);
  await commands.mouse([{ do: "click", ...((await still(at)) as { x: number; y: number }) }]);
  await eventually(() => written("picked")).toEqual([{ root: "/project", key: run }]);
  await eventually(() => revision(potential)).toBeGreaterThan(drawn);
  expect(page.state().suite).toBe("analysis");
  await eventually(() => all(row(SHOWN))[0]?.textContent).toContain("\u221250 mV");
  await pressed(`[data-node-menu='${SHOWN}']`);
  await pressed(() => named("[role='menuitem']", "Follow newest"));
  await eventually(() => written("act")).toEqual([{ root: "/project", node: SHOWN, action: "follow" }]);
  await eventually(() => all(row(SHOWN))[0]?.textContent).not.toContain("\u221250 mV");
});

test("test_ver112_l_a_point_entered_says_the_run_it_shows_and_the_chart_says_enter_picks", async () => {
  // A pick that changes the shown run unsaid leaves a keyboard user unaware the click did anything; a chart whose
  // description leaves out Enter hides that the keys pick at all.
  await select(AGAINST_BIAS);
  const plot = await viewOf(AGAINST_BIAS, "views:plot");
  const { joined, run } = firstPicked();
  picking();
  await focused(() => found(".np-views-chart", panel(plot)));
  await userEvent.keyboard("{ArrowRight}");
  for (let each = 0; each < joined; each += 1) await userEvent.keyboard("{ArrowDown}");
  await userEvent.keyboard("{Enter}");
  await eventually(() => written("picked")).toEqual([{ root: "/project", key: run }]);
  await eventually(() => all(".np-views-readout", panel(plot))[0]?.textContent).toBe(PICKED);
  const says = "Enter selects the chosen point, as a click does.";
  await eventually(() => {
    const chart = first(".np-views-chart", panel(plot));
    const described = document.getElementById(chart.getAttribute("aria-describedby") ?? "")?.textContent;
    return [described, chart.title.endsWith(says)];
  }).toEqual([says, true]);
});

test("test_ver112_l_a_run_chosen_in_a_maps_strip_draws_that_run_and_the_form_names_it", async () => {
  await select(POTENTIAL);
  const view = await viewOf(POTENTIAL, "views:map");
  const chooser = await found<HTMLSelectElement>("select[data-chooser='data']", panel(view));
  await eventually(() => first("select[data-places]", panel(view)).checkVisibility()).toBe(true);
  // *Data* and, on its own row, *Zoom to*.
  const lefts = await still(() =>
    all(".np-views-chooser", panel(view)).map((each) => Math.round(each.getBoundingClientRect().left)),
  );
  expect(lefts).toHaveLength(2);
  expect(lefts[0]).toBe(lefts[1]);
  const run = [...chooser.options].map((each) => each.value).find((each) => /^run\/.*-/.test(each)) ?? "";
  const label = [...chooser.options].find((each) => each.value === run)?.text ?? "";
  answering<{ data: string }>("choose", ({ data }) => {
    const entry = data.split("/").at(-1) ?? "";
    const strip = headOf("potential").choosers?.find((each) => each.id === "data");
    const choice = { value: entry, label };
    Object.assign(strip ?? {}, { value: entry });
    strip?.choices.push({ ...strip.choices[0], ...choice });
    const held = fieldOf(POTENTIAL, "data");
    held.value = entry;
    held.choices?.push({ ...held.choices[0], ...choice });
    // The other run's own values: each of this one's with its sign turned.
    const values = map("potential").arrays["field.values"];
    values.values = (values.values as Float32Array).map((each) => -each);
  });
  const drawn = revision(view);
  await userEvent.selectOptions(chooser, run);
  await eventually(() => written("choose")).toEqual([{ root: "/project", group: "potential", data: run }]);
  await eventually(() => revision(view)).toBeGreaterThan(drawn);
  await eventually(() => all(`${field("group", "data")} button.np-SelectButton`)[0]?.textContent).toBe(
    `${label}\u25be`,
  );
  // The strip is drawn by a read of its own, which may end after the form's.
  const picked = (): string | undefined =>
    all<HTMLSelectElement>("select[data-chooser='data']", panel(view))[0]?.selectedOptions[0]?.text;
  await eventually(picked).toBe(label);
  await eventually(() => colouredBy(view)).toEqual(
    float32(map("potential").arrays["field.values"].values as Float32Array),
  );
});

// -- (m) ----------------------------------------------------------------------------------------------------------

test("test_ver112_m_the_runs_node_carries_its_deviations_and_its_form_heads_with_one_line_of_them", async () => {
  const shown = nodeOf("data", SHOWN);
  const mark = (): HTMLElement => first(`${row(SHOWN)} [data-mark='warning']`);
  const { count = 0 } = shown;
  expect(count).toBeGreaterThan(1);
  await eventually(() => mark().title).toBe(shown.word);
  await eventually(() => mark().textContent).toContain(String(count));
  const listed = Array.from({ length: count }, (_, at) => `electrolyte.corrections.${at}: none`);
  const notes = paneOf(SHOWN, "data").sections.flatMap((section) => section.notes);
  const held = notes.find((each) => each.id === "deviations") as (typeof notes)[0] & { actions: { label: string }[] };
  page.answers["write/analysis/set"] = () => {
    held.list = held.list === null ? listed : null;
    held.actions[0].label = held.list === null ? "Show list" : "Hide list";
    return new Blob([JSON.stringify({ value: true, topics: [] })]);
  };
  await select(SHOWN, "data");
  const DEVIATIONS = form("data", "[data-note='deviations']");
  await eventually(() => first(form("data", "[data-note]")).dataset.note).toBe("deviations");
  await eventually(() => first(`${DEVIATIONS} .np-FormNoteTitle`).textContent).toMatch(
    new RegExp(`${count} changed settings$`),
  );
  expect(all(`${DEVIATIONS} li`)).toHaveLength(0);
  // The button's spoken name adds the note's title after its label.
  const toggle = async (label: string): Promise<void> => {
    const button = `${DEVIATIONS} button[data-action='deviations']`;
    await eventually(() => first(button).textContent).toMatch(new RegExp(`^${label}`));
    await pressed(button);
  };
  await toggle("Show list");
  await eventually(() => all(`${DEVIATIONS} li`).map((each) => each.textContent)).toEqual(listed);
  await toggle("Hide list");
  await eventually(() => all(`${DEVIATIONS} li`).length).toBe(0);
  expect(written("set").map((each) => [each.item, each.action])).toEqual([
    [SHOWN, "deviations"],
    [SHOWN, "deviations"],
  ]);
});
