// VER-142 (h), on the page's side: views laid side by side stand one under another in a narrow window, and the wide
// arrangement they came from stays the saved one, with what was changed meanwhile.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { userEvent, page as window_ } from "vitest/browser";
import type { SavedArea } from "../../src/platform/dock";
import { stacked, widened } from "../../src/platform/stacking";
import { drag, middle } from "../browser";
import { type OpenPage, openPage } from "../page";
import { all, areas, eventually, first, found, pane, pressed, servedForm, settled } from "./frame";

let page: OpenPage;
let workspace: typeof import("../../src/platform/workspace").workspace;
let commands: typeof import("../../src/platform/commands").commands;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
  // The page's own modules, imported after it, as `openPage` imports them.
  ({ workspace } = await import("../../src/platform/workspace"));
  ({ commands } = await import("../../src/platform/commands"));
});
beforeEach(async () => {
  await page.fresh();
  await window_.viewport(...WIDE);
  await page.execute("workspace:reset-layout", { asked: true });
  await servedForm(page);
  // With the two panes folded, two areas of the column stand in a window 1200 px high.
  await page.execute("app:toggle-rail", { folded: true });
  await page.execute("app:toggle-properties", { folded: true });
});

const WIDE = [1280, 1200] as const;
const NARROW = [700, 1200] as const;
const [A, B, C, D, X] = ["a", "b", "c", "d", "x"].map((name) => pane(name));

const tabs = (...views: string[]): SavedArea => ({ tabs: views, current: 0 });
const beside = (...children: SavedArea[]): SavedArea => split("horizontal", children);
const under = (...children: SavedArea[]): SavedArea => split("vertical", children);
const split = (way: "horizontal" | "vertical", children: SavedArea[], sizes = children.map(() => 1)): SavedArea => ({
  split: way,
  children,
  sizes,
});

/** A tree with each split's shares of 1 in hundredths: the dock gives them back as it laid them out, in whole pixels. */
function shares(tree: SavedArea | null): unknown {
  if (tree === null || "tabs" in tree) return tree?.tabs ?? null;
  const whole = tree.sizes.reduce((sum, each) => sum + each, 0);
  return { [tree.split]: tree.children.map((each, at) => [Math.round((100 * tree.sizes[at]) / whole), shares(each)]) };
}

/** Lay `tree` in the wide window, then narrow it, and wait until its areas stand in the column. */
async function narrowed(tree: SavedArea, count: number): Promise<void> {
  const suite = workspace.suite() ?? "";
  workspace.restore({ [suite]: tree }, suite);
  await settled(page);
  expect(shares(workspace.saveShown())).toEqual(shares(tree));
  await window_.viewport(...NARROW);
  await columned(count);
  expect(shares(workspace.saveShown())).toEqual(shares(tree));
}

/** Wait until `count` areas stand one under another, each over the view area's width, and give their views. */
async function columned(count: number): Promise<string[][]> {
  await eventually(() => (page.state().boxes as unknown[]).length).toBe(count);
  await eventually(() => first("[data-region='views']").getBoundingClientRect().width).toBe(NARROW[0]);
  await settled(page);
  const boxes = (await areas(page)).toSorted((one, other) => one.top - other.top);
  const { height } = first("[data-region='views']").getBoundingClientRect();
  for (const [at, box] of boxes.entries()) {
    // The area's own margin at each side.
    expect(box.width).toBeGreaterThanOrEqual(NARROW[0] - 2 * 8);
    expect(box.height).toBeGreaterThan((0.95 * height) / count);
    if (count > 1) expect(box.height).toBeGreaterThanOrEqual(480);
    if (at > 0) expect(box.top).toBeGreaterThanOrEqual(boxes[at - 1].top + boxes[at - 1].height);
  }
  return boxes.map((box) => box.views);
}

/** Make the window wide again, and expect `tree` both saved and laid out. */
async function widenedTo(tree: SavedArea): Promise<void> {
  expect(shares(workspace.saveShown())).toEqual(shares(tree));
  await window_.viewport(...WIDE);
  await eventually(() => first("[data-region='views']").getBoundingClientRect().width).toBeGreaterThan(NARROW[0]);
  await settled(page);
  expect(shares(workspace.saveShown())).toEqual(shares(tree));
  const boxes = await areas(page);
  for (const box of boxes) expect(box.width).toBeLessThan(0.8 * WIDE[0]);
}

/** A view's tab. */
function tabOf(view: string): HTMLElement {
  const id = all("[data-view-id]").find((each) => each.dataset.viewId === view)?.id;
  const tab = all("[role='tab']").find((each) => each.getAttribute("aria-controls") === id);
  if (id === undefined || tab === undefined) throw new Error(`no tab shows ${view}`);
  return tab;
}

/** Make a view the active one by its tab. */
async function activate(view: string): Promise<void> {
  await pressed(() => tabOf(view));
  await eventually(() => page.state().activeView).toBe(view);
}

const TWO = split("horizontal", [tabs(A), tabs(B, X)], [3, 2]);

test("test_ver142_h_two_areas_side_by_side_stand_one_under_another_and_come_back_with_the_width", {
  tags: ["ci"],
}, async () => {
  await narrowed(TWO, 2);
  expect(await columned(2)).toEqual([[A], [B, X]]);
  await widenedTo(TWO);
});

test("test_ver142_h_four_areas_two_by_two_stand_in_the_order_in_which_they_nest", { tags: ["ci"] }, async () => {
  const four = beside(split("vertical", [tabs(A), tabs(B)], [1, 3]), under(tabs(C), tabs(D)));
  await narrowed(four, 4);
  expect(await columned(4)).toEqual([[A], [B], [C], [D]]);
  await widenedTo(four);
});

test("test_ver142_h_a_view_closed_in_the_column_leaves_the_wide_arrangement_too", { tags: ["ci"] }, async () => {
  await narrowed(beside(under(tabs(A), tabs(C)), tabs(B, X)), 3);
  await activate(C);
  await page.execute("workspace:close-view");
  expect(await columned(2)).toEqual([[A], [B, X]]);
  await widenedTo(beside(tabs(A), tabs(B, X)));
});

test("test_ver142_h_a_view_opened_in_the_column_joins_the_wide_area_of_the_view_it_was_opened_from", {
  tags: ["ci"],
}, async () => {
  await narrowed(TWO, 2);
  await activate(A);
  await page.execute("panes:open", { n: "d" });
  expect(await columned(2)).toEqual([
    [A, D],
    [B, X],
  ]);
  await widenedTo(split("horizontal", [tabs(A, D), tabs(B, X)], [3, 2]));
});

test("test_ver142_h_a_view_moved_to_the_next_area_moves_in_the_wide_arrangement", { tags: ["ci"] }, async () => {
  await narrowed(split("horizontal", [tabs(A, X), tabs(B)], [3, 2]), 2);
  await activate(X);
  await page.execute("workspace:move-to-next");
  expect(await columned(2)).toEqual([[A], [B, X]]);
  await widenedTo(TWO);
});

test("test_ver142_h_a_view_moved_to_an_earlier_area_moves_in_the_wide_arrangement", { tags: ["ci"] }, async () => {
  // From the last area the next one is the first.
  await narrowed(TWO, 2);
  await activate(X);
  await page.execute("workspace:move-to-next");
  expect(await columned(2)).toEqual([[A, X], [B]]);
  await widenedTo(split("horizontal", [tabs(A, X), tabs(B)], [3, 2]));
});

test("test_ver142_h_a_view_split_off_in_the_column_stands_under_its_own_wide_area", { tags: ["ci"] }, async () => {
  await narrowed(TWO, 2);
  await activate(X);
  await page.execute("workspace:split-down");
  expect(await columned(3)).toEqual([[A], [B], [X]]);
  await widenedTo(split("horizontal", [tabs(A), under(tabs(B), tabs(X))], [3, 2]));
});

test("test_ver142_h_an_area_maximised_in_the_column_is_restored_in_it_and_by_the_width", { tags: ["ci"] }, async () => {
  await narrowed(TWO, 2);
  await activate(X);
  await page.execute("workspace:maximise");
  expect(await columned(1)).toEqual([[B, X]]);
  expect(shares(workspace.saveShown())).toEqual(shares(TWO));
  await page.execute("workspace:maximise");
  expect(await columned(2)).toEqual([[A], [B, X]]);
  await page.execute("workspace:maximise");
  await columned(1);
  await widenedTo(TWO);
});

test("test_ver142_h_split_right_is_held_in_the_column_as_a_command_and_in_the_areas_menu", async () => {
  await narrowed(TWO, 2);
  await activate(X);
  expect([commands.enabled("workspace:split-right"), commands.enabled("workspace:split-down")]).toEqual([false, true]);
  await pressed(() => found(".np-TabMenu", tabOf(X).closest(".lm-TabBar") ?? document));
  await found("[data-area-menu] [data-command='workspace:split-right']");
  const held = all("[data-area-menu] [data-command]").map((each) => [
    each.dataset.command,
    each.getAttribute("aria-disabled") === "true",
  ]);
  expect(Object.fromEntries(held)).toMatchObject({
    "workspace:split-right": true,
    "workspace:split-down": false,
  });
  await userEvent.keyboard("{Escape}");
  await eventually(() => all("[data-area-menu]").length).toBe(0);
});

test.each([
  ["right", 0.5, 2],
  ["left", 0.5, 2],
  ["right", 0.85, 3],
  ["left", 0.85, 3],
] as const)(
  "test_ver142_h_a_tab_dragged_to_the_%s_edge_at_%s_of_an_areas_height_stands_beside_none",
  { tags: ["ci"] },
  async (side, height, count) => {
    await narrowed(TWO, 2);
    const [over] = (await areas(page)).toSorted((one, other) => one.top - other.top);
    const from = middle(tabOf(X));
    const to = { x: side === "right" ? over.left + over.width - 6 : over.left + 6, y: over.top + height * over.height };
    await drag(from, { x: to.x - from.x, y: to.y - from.y });
    // In the area where the drop was, or in one of its own under it.
    const wanted = count === 2 ? [[A, X], [B]] : [[A], [X], [B]];
    await eventually(() => workspace.groups().find((each) => each.views.includes(B))?.views.length).toBe(1);
    expect(await columned(count)).toEqual(wanted);
  },
);

test("test_ver142_h_areas_made_in_the_column_share_the_room_of_the_one_beside_them", () => {
  const area = (from: number[] | null, ...views: string[]) => ({ tabs: views, current: 0, from });
  const four = beside(split("vertical", [tabs(A), tabs(B)], [1, 3]), tabs(C));
  expect(stacked(four)).toEqual(under(tabs(A), tabs(B), tabs(C)));
  // A split that has its areas one under another already takes the new one as a further part.
  const made = widened(four, [area([0, 0], A), area([0, 1], B), area(null, X), area([1], C)]);
  expect(shares(made)).toEqual(shares(beside(split("vertical", [tabs(A), tabs(B), tabs(X)], [2, 3, 3]), tabs(C))));
  // One over every other stands above the next.
  const over = widened(TWO, [area(null, D), area([0], A), area([1], B, X)]);
  expect(shares(over)).toEqual(shares(split("horizontal", [under(tabs(D), tabs(A)), tabs(B, X)], [3, 2])));
  // With no area left of the wide tree, the column itself is it.
  expect(widened(TWO, [area(null, C), area(null, D)])).toEqual(under(tabs(C), tabs(D)));
  expect(widened(TWO, [])).toBeNull();
});
