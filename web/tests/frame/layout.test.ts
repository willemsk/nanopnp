// VER-102 (q), on the page's side: the frame's regions at each width, its folds, its footer, and its dock's areas; and
// VER-153 (h): the assistant's column beside them.

import { beforeAll, beforeEach, expect, onTestFinished, test } from "vitest";
import { userEvent, page as window_ } from "vitest/browser";
import type { Form, ViewHandle } from "../../src/workbench-api";
import { aim, press } from "../browser";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import {
  all,
  anyModel,
  areas,
  button,
  drawn,
  eventually,
  FORM,
  first,
  focused,
  focusedField,
  found,
  type Item,
  items,
  note,
  pane,
  pressed,
  STUDY,
  section,
  servedForm,
  settled,
} from "./frame";

let page: OpenPage;
let workspace: typeof import("../../src/platform/workspace").workspace;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
  // The page's own module, imported after it, as `openPage` imports it.
  ({ workspace } = await import("../../src/platform/workspace"));
});
beforeEach(async () => {
  await page.fresh();
  await window_.viewport(1280, 800);
  // The view the page opens on is closed: each test counts the areas and tabs of its own.
  await page.execute("workspace:reset-layout", { asked: true });
  await servedForm(page);
});

const region = (name: string): HTMLElement | undefined => all(`[data-region='${name}']`)[0];
const width = (name: string): number => region(name)?.getBoundingClientRect().width ?? 0;
const visible = (element: HTMLElement | undefined): boolean =>
  element?.checkVisibility({ visibilityProperty: true }) ?? false;

interface Frame {
  focus: boolean;
  rail_folded: boolean;
  properties_folded: boolean;
  assistant_open: boolean;
  assistant_px: number;
}
const frame = (): Frame => (page.state().workspace as { frame: Frame }).frame;
const suites = () =>
  all("[data-region='suites'] [data-suite]").map((each) => ({
    name: each.getAttribute("aria-label"),
    keys: each.getAttribute("aria-keyshortcuts"),
  }));

test("test_ver102_q_at_1280_the_suite_bar_is_52_px_and_the_views_keep_760_px", async () => {
  await eventually(() => [width("suites"), width("rail"), width("properties")]).toEqual([52, 188, 230]);
  await eventually(() => width("views")).toBeGreaterThanOrEqual(760);
  expect(all("[data-drawer]")).toEqual([]);
  expect(suites().map((each) => each.keys)).toEqual([0, 1, 2, 3, 4, 5, 6].map((n) => `Control+Alt+${n}`));
});

test("test_ver102_q_focus_gives_the_views_1200_px_and_a_second_press_undoes_it", async () => {
  const before = await still(() => width("views"));
  await userEvent.keyboard("{Control>}{Shift>}f{/Shift}{/Control}");
  await eventually(() => frame().focus).toBe(true);
  await eventually(() => width("views")).toBeGreaterThanOrEqual(1200);
  await eventually(() => [visible(region("rail")), visible(region("properties"))]).toEqual([false, false]);
  await eventually(() => region("bottom")?.dataset.folded).toBe("true");
  await userEvent.keyboard("{Control>}{Shift>}f{/Shift}{/Control}");
  await eventually(() => frame().focus).toBe(false);
  await eventually(() => width("views")).toBe(before);
});

/** What a suite's button says of its kind's items: how many, and whether one is changed or refused. */
function counted(held: Item[], one: string, more: string): string {
  const changed = held.some((each) => each.changed) ? ", changed" : "";
  const blocked = held.some((each) => each.refused) ? ", blocked" : "";
  return `, ${held.length} ${held.length === 1 ? one : more}${changed}${blocked}`;
}

test("test_ver102_q_the_tree_folded_leaves_no_strip_and_four_suites_name_its_counts", async () => {
  const names = (): (string | null)[] => suites().map((each) => each.name);
  await eventually(names).toEqual(["Library", "Molecular", "Meso", "Continuum", "Physics", "Study", "Analysis"]);
  const views = await still(() => width("views"));
  await page.execute("app:toggle-rail");
  await eventually(() => frame().rail_folded).toBe(true);
  await eventually(() => width("rail")).toBe(0);
  await eventually(() => width("views")).toBe(views + 188 + 4);
  const { molecular, continuum, physics, study } = items(page);
  await eventually(names).toEqual([
    "Library",
    `Molecular${counted(molecular, "model", "models")}`,
    "Meso",
    `Continuum${counted(continuum, "model", "models")}`,
    `Physics${counted(physics, "model", "models")}`,
    `Study${counted(study, "study", "studies")}`,
    "Analysis",
  ]);
});

test("test_ver102_q_the_properties_fold_and_unfold_and_hold_one_head", async () => {
  // The form's own sections and tables keep their titles; the pane's heads are its h2 and the item's and tool's heads
  // it held before.
  const heads = (): (string | null)[] => all("[data-region='properties'] h2").map((each) => each.textContent);
  await eventually(() => heads()[0]).toContain("charged-tube");
  await eventually(() => heads()[0]).toContain("Served");
  expect(heads()).toHaveLength(1);
  expect(all("[data-region='properties'] :is(h1, .np-ItemHead, .np-ToolHead)")).toEqual([]);
  await page.execute("app:toggle-properties");
  await eventually(() => [frame().properties_folded, visible(region("properties"))]).toEqual([true, false]);
  await page.execute("app:toggle-properties");
  await eventually(() => [frame().properties_folded, visible(region("properties"))]).toEqual([false, true]);
});

const FOOTER = "[data-region='properties'] .np-Footer";
const CHECKS = `${FOOTER} [data-note='checks']`;

/** Add the note of the form's checks, as the fixture's write of a verdict does. */
async function verdict(checks: Record<string, unknown>): Promise<void> {
  section(page).notes.push(checks);
  page.changed("panes:form");
  await found(CHECKS);
}

test("test_ver102_q_the_primary_action_and_a_passed_verdict_stand_in_the_footer_in_view", async () => {
  const lines = ["First line.", "Second line.", "Third line."];
  await verdict(note("checks", "Checks passed", lines, { tone: "ok", verdict: true }));
  const form = "[data-tool='panes:served'].np-Tool";
  expect(all(`${form} [data-action='build'], ${form} [data-note='checks']`)).toEqual([]);
  const build = `${FOOTER} [data-action='build']`;
  await eventually(() => first(build).dataset.primary).toBe("true");
  await eventually(() => first(CHECKS).dataset.tone).toBe("ok");
  const shown = () => all(`${CHECKS} > .np-FormNoteBody > .np-FormNoteLine`).map((each) => each.textContent);
  await eventually(shown).toEqual(["First line.", "Second line."]);
  await eventually(() => first(`${CHECKS} details`).textContent).toContain("Third line.");
  const properties = await found("[data-region='properties']");
  expect(properties.lastElementChild?.classList).toContain("np-Footer");
  await eventually(() => properties.scrollHeight - properties.clientHeight).toBeGreaterThan(0);
  const inView = (): boolean => {
    const [box, own] = [properties.getBoundingClientRect(), first(build).getBoundingClientRect()];
    return own.top >= box.top && own.bottom <= box.bottom + 0.5;
  };
  await eventually(inView).toBe(true);
  properties.scrollTop = properties.scrollHeight;
  expect(properties.scrollTop).toBeGreaterThan(0);
  await eventually(inView).toBe(true);
});

test("test_ver102_q_an_action_marked_beside_stands_plain_in_the_footer_after_the_main_one", async () => {
  // Found by its form's actions: the fixture's *Cancel*, held as nothing is building, is marked here.
  const { actions } = section(page) as unknown as { actions: Record<string, unknown>[] };
  const [main, beside] = actions;
  Object.assign(beside, { beside: true });
  page.changed("panes:form");
  const shown = () => all(`${FOOTER} button[data-action]`).map((each) => [each.dataset.action, each.dataset.primary]);
  await eventually(shown).toEqual([
    ["build", "true"],
    ["cancel", undefined],
  ]);
  expect(all("[data-tool='panes:served'].np-Tool [data-action='cancel']")).toEqual([]);
  const reasons = () =>
    all(`${FOOTER} .np-Held`)
      .filter((each) => !each.classList.contains("sr-only"))
      .map((each) => each.textContent);
  await eventually(reasons).toEqual(["Nothing is building."]);
  // One reason for both is said once, under them, and with each button to a reader.
  Object.assign(main, { held: "Nothing is building." });
  page.changed("panes:form");
  await eventually(() => first<HTMLButtonElement>(`${FOOTER} [data-action='build']`).disabled).toBe(true);
  expect(reasons()).toEqual(["Nothing is building."]);
  for (const each of ["build", "cancel"]) {
    const by = first(`${FOOTER} [data-action='${each}']`).getAttribute("aria-describedby") ?? "";
    expect(document.getElementById(by)?.textContent).toBe("Nothing is building.");
  }
  // With no main action to stand beside, it stays in the form.
  Object.assign(main, { primary: false, held: null });
  page.changed("panes:form");
  await found("[data-tool='panes:served'].np-Tool [data-action='cancel']");
  expect(all(`${FOOTER} button[data-action]`)).toEqual([]);
});

/** Set the settings' density and spacing, and wait for the page to take them. */
// -- The assistant's column -----------------------------------------------------------------------------------------

const ASSISTANT_BUTTON = "[data-assistant-button]";
const shownPanes = (): string[] => ["rail", "properties", "views", "assistant"].filter((name) => visible(region(name)));
const seen = () => eventually(shownPanes);
/** The page's right edge is the window's: nothing makes it wider. */
const within = (): boolean => document.documentElement.scrollWidth <= window.innerWidth;

test("test_ver153_h_at_1440_the_column_opens_at_316_px_and_two_views_still_fit_beside_both_panes", async () => {
  await window_.viewport(1440, 900);
  await seen().toEqual(["rail", "properties", "views"]);
  expect(first(ASSISTANT_BUTTON).getAttribute("aria-expanded")).toBe("false");
  await pressed(ASSISTANT_BUTTON);
  await seen().toEqual(["rail", "properties", "views", "assistant"]);
  expect(width("assistant")).toBe(316);
  expect(width("views")).toBeGreaterThanOrEqual(640);
  expect(first(ASSISTANT_BUTTON).getAttribute("aria-expanded")).toBe("true");
  // The focus goes in with it, and back to the button.
  await eventually(() => region("assistant")?.contains(document.activeElement)).toBe(true);
  await button("Size or hide assistant");
  await pressed(() => found("[role='menuitem'][data-key='wider']"));
  await eventually(() => width("assistant")).toBe(380);
  expect(frame()).toMatchObject({ assistant_open: true, assistant_px: 380 });
  await userEvent.keyboard("{Escape}");
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["rail", "properties", "views"]);
  await eventually(() => document.activeElement).toBe(first(ASSISTANT_BUTTON));
  expect(frame().assistant_open).toBe(false);
});

test("test_ver153_h_at_1280_the_properties_fold_for_the_column_and_come_back_as_it_closes", {
  tags: ["ci"],
}, async () => {
  const set = (patch: Partial<Frame>) => page.execute("app:toggle-properties", { folded: patch.properties_folded });
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["rail", "views", "assistant"]);
  expect(width("views")).toBeGreaterThanOrEqual(640);
  expect(frame().properties_folded).toBe(false);
  // *Show value* unfolds them, and both stay.
  await page.execute("app:show-field", { item: STUDY, path: "panes.count", tool: "panes:served" });
  await seen().toEqual(["rail", "properties", "views", "assistant"]);
  await eventually(focusedField).toBe("panes.count");
  await eventually(() => width("views")).toBeGreaterThanOrEqual(420);
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["rail", "properties", "views"]);
  // Opened again, it folds them again, and one that the user folds stays folded.
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["rail", "views", "assistant"]);
  await set({ properties_folded: false });
  await set({ properties_folded: true });
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["rail", "views"]);
});

test("test_ver153_h_at_1024_the_tree_gives_way_to_properties_unfolded_beside_the_column", {
  tags: ["ci"],
}, async () => {
  await window_.viewport(1024, 768);
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["rail", "views", "assistant"]);
  await page.execute("app:toggle-properties");
  await seen().toEqual(["properties", "views", "assistant"]);
  await eventually(() => width("views")).toBeGreaterThanOrEqual(420);
  await page.execute("app:toggle-rail");
  await seen().toEqual(["rail", "views", "assistant"]);
  await eventually(() => width("views")).toBeGreaterThanOrEqual(420);
  await page.execute("app:toggle-properties");
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["rail", "properties", "views"]);
  expect(frame()).toMatchObject({ rail_folded: false, properties_folded: false });
});

test.each([1124, 960, 768])("test_ver153_h_at_%i_the_views_keep_420_px_beside_the_column", async (at) => {
  await window_.viewport(at, 800);
  await page.execute("app:toggle-assistant");
  if (at >= 960) await page.execute("app:toggle-properties");
  await eventually(() => width("assistant")).toBeGreaterThanOrEqual(280);
  await eventually(() => width("views")).toBeGreaterThanOrEqual(420);
  expect(within()).toBe(true);
});

test("test_ver153_h_at_800_the_column_stands_beside_the_views_and_at_700_under_them", async () => {
  await window_.viewport(800, 800);
  await page.execute("app:toggle-assistant");
  await seen().toEqual(["views", "assistant"]);
  await eventually(() => width("views")).toBeGreaterThanOrEqual(420);
  await window_.viewport(700, 800);
  const box = (name: string): DOMRect => (region(name) as HTMLElement).getBoundingClientRect();
  await eventually(() => box("assistant").top >= box("views").bottom).toBe(true);
  expect(box("assistant").height).toBeGreaterThanOrEqual(480);
  expect(within()).toBe(true);
  expect(visible(all("[data-separator='assistant_px']")[0])).toBe(false);
});

test("test_ver153_h_focus_folds_the_column_and_the_tree_unfolded_from_it_is_the_one_pane_shown", {
  tags: ["ci"],
}, async () => {
  await page.execute("app:toggle-assistant");
  await page.execute("app:focus");
  await seen().toEqual(["views"]);
  await page.execute("app:focus");
  await seen().toEqual(["rail", "views", "assistant"]);
  await page.execute("app:focus");
  await page.execute("app:toggle-rail");
  await seen().toEqual(["rail", "views"]);
  expect(frame().assistant_open).toBe(false);
});

async function look(density: string, spacing: string): Promise<void> {
  for (const each of page.answers["frame/settings"] as { id: string; value: unknown }[])
    if (each.id === "density" || each.id === "spacing") each.value = each.id === "density" ? density : spacing;
  page.changed("frame:settings");
  await eventually(() => ({ ...document.documentElement.dataset })).toMatchObject({ density, spacing });
}

test("test_ver102_q_at_the_densest_look_the_frame_tightens_and_no_control_is_under_24_px", async () => {
  // A row or a gap left in px stays as it is at any density; one tightened too far leaves a target under 24 px.
  const small = (within: string): string[] =>
    all(
      `${within} :is(button, [role='tab'], [role='option'], [role='menuitem'], [role='combobox'], input[type='text'])`,
    )
      .filter((each) => each.checkVisibility({ visibilityProperty: true }) && !each.closest("[aria-hidden='true']"))
      // React Aria ends a popover with a button of 1 px, for a reader alone.
      .filter((each) => each.getAttribute("aria-label") !== "Dismiss")
      .filter((each) => Math.round(each.getBoundingClientRect().height * 64) < 24 * 64)
      .map((each) => each.outerHTML.slice(0, 200));
  const paddings = () => {
    const footer = getComputedStyle(first(FOOTER));
    return [footer.paddingTop, footer.paddingLeft, footer.rowGap];
  };
  await found(FOOTER);
  expect(paddings()).toEqual(["8px", "12px", "6px"]);
  await look("compact", "tight");
  expect(paddings().map(Number.parseFloat)).toEqual([4, 8, expect.closeTo(8 / 3, 2)]);
  expect(first(".np-MenuButton").getBoundingClientRect().height).toBe(24);
  expect(small(".np-Frame")).toEqual([]);
  await pressed(".np-MenuButton");
  await found(".np-Popover[data-placement] [role='menuitem']");
  expect(small(".np-Popover")).toEqual([]);
  await userEvent.keyboard("{Escape}");
  for (const [command, part] of [
    ["app:palette", "[role='option']"],
    ["app:settings", ".np-NavItem"],
    ["app:help", "button"],
  ]) {
    await page.execute(command);
    await found(`[role='dialog'] ${part}`);
    expect(small("[role='dialog']"), command).toEqual([]);
    await userEvent.keyboard("{Escape}");
    await eventually(() => all("[role='dialog']").length).toBe(0);
  }
});

test("test_ver102_q_the_gaps_and_paddings_of_a_bar_a_dialog_and_a_form_tighten_with_the_look", async () => {
  // Each part stands on a page of its own, so an empty element of its class is read: a length left in px stays as it
  // is at every look, and nothing says so.
  const probe = document.body.appendChild(document.createElement("div"));
  onTestFinished(() => probe.remove());
  const lengths = (part: string): number[] => {
    probe.className = part;
    const { rowGap, columnGap, paddingTop, paddingLeft } = getComputedStyle(probe);
    return [rowGap, columnGap, paddingTop, paddingLeft].map((each) => Number.parseFloat(each) || 0);
  };
  const wide: Record<string, number[]> = {
    "np-TitleBar": [6, 6, 0, 12],
    "np-StatusLine": [14, 14, 0, 6],
    "np-Banner": [8, 16, 8, 12],
    "np-Switch": [6, 6, 0, 0],
    "np-ComboBox": [4, 4, 0, 0],
    "np-RouteCard": [6, 6, 12, 14],
    "np-RouteText": [4, 4, 0, 0],
    "np-RouteActions": [6, 6, 0, 0],
  };
  const narrow: Record<string, number[]> = { "np-RouteCard": [6, 6, 8, 10], "np-RouteHead": [0, 8, 0, 0] };
  const read = (parts: Record<string, number[]>) =>
    Object.fromEntries(Object.keys(parts).map((part) => [part, lengths(part)]));
  for (const [px, parts] of [
    [1280, wide],
    [700, narrow],
  ] as const) {
    await window_.viewport(px, 800);
    await look("medium", "default");
    expect(read(parts)).toEqual(parts);
    await look("compact", "tight");
    for (const [part, found] of Object.entries(read(parts)))
      for (const [at, length] of found.entries())
        if (parts[part][at] > 0) expect(length, `${part}, its length ${at}`).toBeLessThan(parts[part][at]);
  }
});

test("test_ver102_q_a_refused_verdict_in_the_footer_keeps_its_actions", async () => {
  const action = { icon: null, symbol: null, primary: false, held: null, field: null, confirm: null };
  const actions = [
    { ...action, id: "see", label: "Show the count", field: "panes.count" },
    { ...action, id: "dismiss-checks", label: "Dismiss" },
  ];
  const detail = ["The library's own words."];
  await verdict(
    note("checks", "Refused", ["A check refused the value."], { tone: "error", verdict: true, detail, actions }),
  );
  await eventually(() => first(CHECKS).dataset.tone).toBe("error");
  await eventually(() => all(`${CHECKS} [data-action]`).map((each) => each.dataset.action)).toEqual([
    "see",
    "dismiss-checks",
  ]);
  await pressed(`${CHECKS} [data-action='see']`);
  await eventually(focusedField).toBe("panes.count");
});

const DRAWER = "[role='dialog'][aria-label='Project and properties']";

test("test_ver102_q_at_900_the_drawer_holds_the_tree_and_properties_over_the_views", async () => {
  await window_.viewport(900, 800);
  await eventually(() => width("views")).toBe(900 - 52);
  await eventually(() => [visible(region("rail")), visible(region("properties"))]).toEqual([false, false]);
  const views = await still(() => first("[data-region='views']").getBoundingClientRect());
  await pressed("[data-drawer]");
  // Measured once the drawer has slid in: a box read under its moving transform is off by a float's last bits.
  await found(".np-Drawer:not([data-entering])");
  const [drawer, left, right] = await still(() =>
    [DRAWER, `${DRAWER} [data-region='rail']`, `${DRAWER} [data-region='properties']`].map((each) =>
      first(each).getBoundingClientRect(),
    ),
  );
  expect(drawer.left).toBeLessThan(views.right);
  expect(drawer.right).toBeGreaterThan(views.left);
  // Compared in Chromium's layout unit, 1/64 px: a box's float edges differ below it.
  expect(Math.round(left.right * 64)).toBeLessThanOrEqual(Math.round(right.left * 64));
  expect([left.width, right.width]).toEqual([188, 230]);
  for (let each = 0; each < 12; each += 1) {
    await userEvent.keyboard("{Tab}");
    await drawn();
    await eventually(() => document.activeElement?.closest(DRAWER), `after ${each + 1} tabs`).not.toBeNull();
  }
  // The tree would keep Escape to clear its selection; from its selected row Escape still closes the drawer.
  await focused(`${DRAWER} [role='row'][aria-selected='true']`);
  await userEvent.keyboard("{Escape}");
  await eventually(() => all(DRAWER).length).toBe(0);
  await eventually(() => document.activeElement?.hasAttribute("data-drawer")).toBe(true);
});

test("test_ver142_i_at_900_the_drawer_leaves_the_title_and_the_suites_in_sight_and_closes_by_its_button", async () => {
  await window_.viewport(900, 800);
  await pressed("[data-drawer]");
  await found(".np-Drawer:not([data-entering])");
  const [overlay, title, suites] = await still(() =>
    [".np-DrawerOverlay", "[data-region='title']", "[data-region='suites']"].map((each) =>
      first(each).getBoundingClientRect(),
    ),
  );
  expect([overlay.top, overlay.left]).toEqual([title.bottom, suites.right]);
  expect([overlay.right, overlay.bottom]).toEqual([900, 800]);
  await button("Close", DRAWER);
  await eventually(() => all(DRAWER).length).toBe(0);
  await eventually(() => document.activeElement?.hasAttribute("data-drawer")).toBe(true);
});

/** A tool's row in the tree of one column, a press on which folds it. */
const RAIL = "[data-region='rail']";
const TOOL_ROW = `${RAIL} [data-tool-row='${STUDY}#panes:file']`;
const treeShown = (): boolean => visible(all(`${RAIL} [data-project-tree]`)[0]);

test("test_ver142_i_at_700_a_tool_picked_folds_the_tree_to_its_head_and_keeps_the_saved_fold", async () => {
  await window_.viewport(700, 800);
  await eventually(() => width("rail")).toBe(700);
  expect(frame().rail_folded).toBe(false);
  // A study's row shows more rows, which a fold would hide.
  await pressed(`${RAIL} [data-item='${STUDY}'] .np-RowLabel`);
  await settled(page);
  expect(treeShown()).toBe(true);
  await pressed(TOOL_ROW);
  await eventually(treeShown).toBe(false);
  await settled(page);
  expect(frame().rail_folded).toBe(false);
  const saved = page.writes.filter((each) => JSON.stringify(each.values).includes('"rail_folded":true'));
  expect(saved).toEqual([]);
  // The head holds the focus that stood on the row, and the form stands under it, in the window's upper half.
  const head = first(`${RAIL} .np-TreeHead`);
  expect([document.activeElement === head, head.getAttribute("aria-expanded")]).toEqual([true, "false"]);
  const [rail, form] = await still(() =>
    [RAIL, "[data-region='properties']"].map((each) => first(each).getBoundingClientRect()),
  );
  expect(rail.top).toBeGreaterThanOrEqual(0);
  expect(form.top).toBeGreaterThanOrEqual(rail.bottom - 1);
  expect(form.top).toBeLessThan(400);
  await userEvent.keyboard("{Enter}");
  await eventually(treeShown).toBe(true);
  // Folded again, it is whole in a wide window, and still whole once the window narrows.
  await pressed(TOOL_ROW);
  await eventually(treeShown).toBe(false);
  await window_.viewport(1280, 800);
  // The sheet shows the tree in a wide window at once: the fold is let go once the page has heard of the width.
  await eventually(() => first(RAIL).dataset.shut).toBeUndefined();
  expect(treeShown()).toBe(true);
  await window_.viewport(700, 800);
  await eventually(() => width("rail")).toBe(700);
  await eventually(treeShown).toBe(true);
});

test("test_ver142_i_at_600_the_page_opens_at_its_top_whatever_row_is_selected", async () => {
  await window_.viewport(600, 300);
  await eventually(() => width("rail")).toBe(600);
  const [item, tool] = [STUDY, "panes:file"];
  await page.execute("app:show-tool", { item, tool });
  await eventually(() => all(`${RAIL} [aria-selected='true'] [data-tool-row]`)[0]?.dataset.toolRow).toBe(
    `${item}#${tool}`,
  );
  expect(first(`${RAIL} [aria-selected='true']`).getBoundingClientRect().top).toBeGreaterThan(300);
  await settled(page);
  expect(document.scrollingElement?.scrollTop).toBe(0);
});

test("test_ver142_i_in_a_row_the_suite_shown_is_marked_on_its_lower_edge_and_the_title_ends_wrap_together", async () => {
  await window_.viewport(700, 800);
  await eventually(() => width("suites")).toBe(700);
  const toolbar = first("[data-region='suites'] [role='toolbar']");
  await eventually(() => toolbar.getAttribute("aria-orientation")).toBe("horizontal");
  const look = getComputedStyle(first("[data-region='suites'] [aria-current='page']"));
  expect([look.borderLeftWidth, look.borderBottomWidth]).toEqual(["0px", "3px"]);
  expect(look.borderBottomColor).not.toBe(
    getComputedStyle(first("[data-region='suites'] [data-suite]:not([aria-current])")).borderBottomColor,
  );
  for (const wide of [700, 480, 400]) {
    await window_.viewport(wide, 800);
    const [changed, palette] = await still(() =>
      [".np-Changed", ".np-PaletteButton"].map((each) => first(each).getBoundingClientRect()),
    );
    expect(changed.top, `at ${wide} px`).toBe(palette.top);
  }
});

test("test_ver102_q_at_700_the_frame_stacks_with_no_drawer", async () => {
  await window_.viewport(700, 800);
  await eventually(() => width("suites")).toBe(700);
  await eventually(() => width("views")).toBe(700);
  const boxes = await still(() =>
    ["suites", "rail", "properties", "views"].map((name) => first(`[data-region='${name}']`).getBoundingClientRect()),
  );
  const box = (name: string): DOMRect => boxes[["suites", "rail", "properties", "views"].indexOf(name)];
  expect(box("rail").top).toBeGreaterThanOrEqual(box("suites").bottom);
  expect(box("properties").top).toBeGreaterThanOrEqual(box("rail").bottom);
  expect(box("views").top).toBeGreaterThanOrEqual(box("properties").bottom);
  expect(box("views").width).toBe(700);
  expect(all("[data-drawer]")).toEqual([]);
  // The views' dock keeps its old width until its `ResizeObserver` hears of the new one.
  await eventually(() => document.documentElement.scrollWidth).toBeLessThanOrEqual(700);
});

/** Open a view of the test's own, named `name`. */
async function openOwn(name: string): Promise<void> {
  const mount = (element: HTMLElement): ViewHandle => {
    element.innerHTML = `<div data-own="${name}">${name}</div>`;
    return { dispose: () => element.replaceChildren() };
  };
  onTestFinished(workspace.register({ kind: `own:${name}`, title: () => name, mount }, "own"));
  workspace.open(`own:${name}`, {});
  await found(`[data-own='${name}']`);
}

test("test_ver102_q_stacked_each_area_under_another_adds_its_own_height", async () => {
  // Two areas shared the height of one, and a map kept 40 px of it at 320 px wide and at 200 % (WCAG 2.2 1.4.4).
  await window_.viewport(700, 450);
  await openOwn("over");
  const height = () => region("views")?.getBoundingClientRect().height ?? 0;
  await eventually(height).toBe(480);
  await openOwn("under");
  await page.execute("workspace:split-down");
  await eventually(() => groups().length).toBe(2);
  await eventually(height).toBe(976);
  expect(Math.min(...(await areas(page)).map((each) => each.height))).toBeGreaterThanOrEqual(480);
  await page.execute("workspace:maximise");
  await eventually(height).toBe(480);
  await page.execute("workspace:maximise");
  await eventually(height).toBe(976);
});

/** How far `box` cuts, at its left or its top, the ring that stands 4 px out from a control, scrolled to its start. */
const ringCut = (control: HTMLElement, box: HTMLElement): number => {
  const [c, b] = [control.getBoundingClientRect(), box.getBoundingClientRect()];
  return Math.max(b.left + box.clientLeft - box.scrollLeft - (c.left - 4), b.top - box.scrollTop - (c.top - 4));
};

test.each([[1280, 800] as const, [320, 256] as const])(
  "test_ver102_q_at_%s_by_%s_the_settings_cut_no_controls_ring",
  async (wide, high) => {
    await window_.viewport(wide, high);
    await page.execute("app:settings");
    const search = (await found(".np-SettingsNav input")) as HTMLElement;
    const boxes = () =>
      all(".np-SettingsNav, .np-SettingsBody, .np-SettingsBody > .np-SheetBody").filter(
        (each) => getComputedStyle(each).overflowX !== "visible",
      );
    const cut = () =>
      [search, ...all(".np-SettingsBody button").filter((each) => each.offsetWidth > 1)].flatMap((control) =>
        boxes()
          .filter((box) => box.contains(control))
          .map((box) => ringCut(control, box)),
      );
    await eventually(() => cut().length).toBeGreaterThan(5);
    expect(Math.max(...cut())).toBeLessThanOrEqual(0.01);
  },
);

test("test_ver102_q_the_changed_values_table_lengthens_no_page", async () => {
  // The heads a reader alone hears were placed in the page, which scrolled some 400 px past its end at 320 px.
  await page.execute("app:show-changes");
  await button("Table", "[data-region='bottom']");
  await found("[data-region='bottom'] table");
  await eventually(() => document.documentElement.scrollHeight).toBe(800);
});

test("test_ver115_l_the_consoles_empty_box_is_as_high_as_the_words_it_shows", async () => {
  // At 320 px the words that say how a new line starts ran onto a second line, which the box of one line hid.
  const state = { started: true, prompt: "ipython", running: false };
  page.answers["console/lines?after=0"] = { root: "charged-tube", lines: [], state };
  await page.execute("app:show-bottom", { tab: "console:console" });
  const box = (await found(".np-console-box")) as HTMLTextAreaElement;
  await eventually(() => box.disabled).toBe(false);
  await eventually(() => box.rows).toBe(1);
  await window_.viewport(320, 800);
  await eventually(() => box.rows).toBeGreaterThan(1);
  await eventually(() => box.scrollHeight - box.clientHeight).toBeLessThanOrEqual(1);
  await window_.viewport(1280, 800);
  await eventually(() => box.rows).toBe(1);
});

test("test_ver102_q_a_long_choice_stands_whole_in_its_box_on_as_many_lines_as_it_needs", async () => {
  const label = "Same as in Settings (Positive blue, negative red)";
  const form = structuredClone(page.answers[FORM]) as Form;
  const mode = form.sections.flatMap((each) => each.fields).find((each) => each.id === "panes.mode");
  Object.assign(mode ?? {}, { choices: [{ value: "a", label, held: null }] });
  page.answers[FORM] = form;
  page.changed("panes:form");
  const box = "[data-field='panes.mode'] .np-SelectButton";
  await eventually(() => first(`${box} > span`).textContent).toBe(label);
  const [button, value] = [first(box), first(`${box} > span`)];
  const [outer, inner] = [button.getBoundingClientRect(), value.getBoundingClientRect()];
  // It is wider than the pane, so it wraps: no line of it ends past its box, nor its box past the pane.
  expect(inner.height).toBeGreaterThan(1.5 * Number.parseFloat(getComputedStyle(value).lineHeight));
  expect([value.scrollWidth <= value.clientWidth, value.scrollHeight <= value.clientHeight]).toEqual([true, true]);
  expect(inner.left >= outer.left && inner.right <= outer.right).toBe(true);
  expect(inner.top >= outer.top && inner.bottom <= outer.bottom).toBe(true);
  expect(outer.right).toBeLessThanOrEqual(first("[data-region='properties']").getBoundingClientRect().right);
});

/** A view with a form of its own, whose one section folds, beside a view with none, the active one: each takes focus. */
async function besideOneWithAForm(): Promise<void> {
  const field = (n: number) => ({ id: `own.${n}`, label: `Value ${n}`, kind: "number" as const, value: n });
  const form: Form = { sections: [{ title: "Own", folds: true, folded: true, fields: [1, 2, 3, 4, 5, 6].map(field) }] };
  for (const [name, properties] of [
    ["formed", () => form],
    ["plain", undefined],
  ] as const) {
    const mount = (element: HTMLElement): ViewHandle => {
      element.innerHTML = `<div data-own="${name}" tabindex="0" style="height: 100%">${name}</div>`;
      return { dispose: () => element.replaceChildren(), properties };
    };
    onTestFinished(workspace.register({ kind: `own:${name}`, title: () => name, mount }, "own"));
    workspace.open(`own:${name}`, {});
    await found(`[data-own='${name}']`);
    await settled(page);
  }
  await page.execute("workspace:split-right");
  await eventually(() => groups().length).toBe(2);
  await settled(page);
  await eventually(() => all(FOLLOWS).length).toBe(0);
}
const FOLLOWS = "[data-region='properties'] [data-follows='view']";

test("test_ver125_l_at_320_px_a_press_in_a_view_leaves_the_views_where_they_were", { tags: ["ci"] }, async () => {
  // The section that the press adds above the views moved them some 600 px, and a drag begun there was lost.
  // Split first: in the narrow window *Split right* is held.
  await besideOneWithAForm();
  await window_.viewport(320, 800);
  await eventually(() => width("views")).toBe(320);
  const top = (): number => first("[data-region='views']").getBoundingClientRect().top;
  for (const scrolled of [0, 40]) {
    window.scrollTo(0, document.documentElement.scrollHeight);
    window.scrollBy(0, -scrolled);
    for (const [view, sections] of [
      ["[data-own='formed']", 1],
      ["[data-own='plain']", 0],
    ] as const) {
      await aim(() => first(view));
      const before = await still(top);
      await press(() => first(view));
      await eventually(() => all(FOLLOWS).length).toBe(sections);
      expect(Math.abs((await still(top)) - before)).toBeLessThanOrEqual(1);
    }
  }
  await press(() => first("[data-own='formed']"));
  const fold = () => first(`${FOLLOWS} button[aria-expanded]`);
  await aim(fold);
  const scroll = await still(() => window.scrollY);
  const opens = fold().getAttribute("aria-expanded") === "false" ? "true" : "false";
  await press(fold);
  await eventually(() => fold().getAttribute("aria-expanded")).toBe(opens);
  expect(await still(() => window.scrollY)).toBe(scroll);
});

interface Group {
  views: string[];
  active: string;
}
const groups = (): Group[] => page.state().groups as Group[];
const active = (): string => page.state().activeView as string;
async function opened(...names: string[]): Promise<void> {
  for (const n of names) await page.execute("panes:open", { n });
  await eventually(active).toBe(pane(names[names.length - 1]));
  // A view opened takes the focus a frame later, and a chord before that would act on the view before it.
  await settled(page);
}

test("test_ver102_q_a_press_in_a_view_that_kept_the_focus_makes_it_active_again", async () => {
  // A press on the other view's tab leaves the focus where it was, so the second press here moves no focus.
  await besideOneWithAForm();
  const view = (): HTMLElement => first("[data-own='formed']");
  await press(view);
  await eventually(active).toMatch(/^own:formed/);
  await press(() => first("[role='tab'][title='plain']"));
  await eventually(active).toMatch(/^own:plain/);
  expect(view().contains(document.activeElement)).toBe(true);
  await press(view);
  await eventually(active).toMatch(/^own:formed/);
});

test.each([
  ["a_view_with_the_same_box", true, "[data-own='two']"],
  ["a_view_with_no_box", false, "[data-own='two']"],
  ["the_tab_of_a_view_with_the_same_box", true, "[role='tab'][title='two']"],
  ["a_shortcut_to_a_view_with_the_same_box", true, null],
])(
  "test_ver102_q_a_number_typed_and_not_sent_goes_to_its_own_view_as_%s_is_pressed",
  { tags: ["ci"] },
  async (_, boxed, pressedAt) => {
    // The press makes the other view active before the browser takes the focus from the box: kept for the other's form,
    // the box sent its number there, and where that form has no such box the number was lost.
    const sent: [string, unknown][] = [];
    const form = (name: string): Form => ({
      sections: [
        {
          title: "Own",
          fields: [
            { id: "own.end", label: "End", kind: "number", value: 1, set: (value) => void sent.push([name, value]) },
          ],
        },
      ],
    });
    for (const name of ["one", "two"]) {
      const mount = (element: HTMLElement): ViewHandle => {
        element.innerHTML = `<div data-own="${name}" tabindex="0" style="height: 100%">${name}</div>`;
        const properties = name === "two" && !boxed ? undefined : () => form(name);
        return { dispose: () => element.replaceChildren(), properties };
      };
      onTestFinished(workspace.register({ kind: `own:${name}`, title: () => name, mount }, "own"));
      workspace.open(`own:${name}`, {});
      await found(`[data-own='${name}']`);
      await settled(page);
    }
    await page.execute("workspace:split-right");
    await eventually(() => groups().length).toBe(2);
    await settled(page);
    await press(() => first("[data-own='one']"));
    await eventually(active).toMatch(/^own:one/);
    const box = `${FOLLOWS} [data-field='own.end'] input`;
    await userEvent.fill(await found<HTMLInputElement>(box), "5");
    expect(sent).toEqual([]);
    if (pressedAt === null) await page.execute("workspace:next-group");
    else await press(() => first(pressedAt));
    await eventually(active).toMatch(/^own:two/);
    await settled(page);
    expect(sent).toEqual([["one", "5"]]);
    // The other view's box holds its own value, not what was typed for the first.
    if (boxed) expect(first<HTMLInputElement>(box).value).toBe("1");
    // Moved to by the keys alone, it has the focus, which would else fall to the page (WCAG 2.2 2.4.3).
    if (pressedAt === null) expect(document.activeElement).toBe(first(box));
  },
);

test("test_ver102_q_a_number_typed_in_a_tools_form_is_sent_as_a_key_shows_another_items_view", {
  tags: ["ci"],
}, async () => {
  // The tool's form goes with its item, and a key takes no focus from a box as a press does. A chord of Ctrl and Alt is
  // left to the box (WB-70), so the command runs here as the user's own key, or Cmd with Alt on macOS, runs it.
  anyModel(page);
  items(page).physics.push({ name: "second", changed: false, refused: false });
  page.changed("frame:project");
  await page.execute("panes:open", { n: "a", item: STUDY });
  await page.execute("panes:open", { n: "c", item: "physics/second" });
  await page.execute("workspace:split-right");
  await eventually(() => groups().length).toBe(2);
  await settled(page);
  const other = pane("c", "physics/second");
  await eventually(active).toBe(other);
  // The tool brings its own view of the study forward.
  await servedForm(page);
  await eventually(active).not.toBe(other);
  await settled(page);
  const box = await found<HTMLInputElement>("[data-tool='panes:served'] [data-field='panes.count'] input");
  const sent = (): unknown[] => page.writes.filter(({ name }) => name === "panes/set").map(({ values }) => values);
  await userEvent.fill(box, "7");
  expect(document.activeElement).toBe(box);
  expect(sent()).toEqual([]);
  await page.execute("workspace:next-group");
  await eventually(() => page.state().selection).toBe("physics/second");
  await settled(page);
  expect(all("[data-tool='panes:served']")).toEqual([]);
  expect(sent()).toEqual([expect.objectContaining({ item: STUDY, value: "7" })]);
  // The box is gone with its form, and the focus stays in the pane rather than fall to the page (WCAG 2.2 2.4.3).
  expect(region("properties")?.contains(document.activeElement)).toBe(true);
});

test("test_ver102_q_close_view_closes_the_active_view_and_its_area_shows_the_next", async () => {
  await opened("1", "2", "3");
  await userEvent.keyboard("{Control>}{Alt>}w{/Alt}{/Control}");
  await eventually(() => groups().filter((each) => each.views.includes(pane("3")))).toEqual([]);
  await eventually(() => groups().map((each) => each.active)).toEqual([active()]);
  await eventually(() => [pane("1"), pane("2")].includes(active())).toBe(true);
  expect(active()).toBe(groups()[0].active);
});

test("test_ver102_q_next_group_activates_the_next_areas_view_and_comes_round", async () => {
  await opened("1", "2");
  await page.execute("workspace:split-right");
  await eventually(() => groups().length).toBe(2);
  // The view split off takes the focus a frame later: a chord before that is answered, then undone by it.
  await settled(page);
  const start = active();
  const other = groups().find((each) => !each.views.includes(start));
  await userEvent.keyboard("{Control>}{Alt>}g{/Alt}{/Control}");
  await eventually(active).toBe(other?.active);
  // The active area's front tab alone is marked in the accent: marked alike, no area shows that it is active.
  const marker = (area: string) => getComputedStyle(all(`${area} .lm-TabBar-tab.lm-mod-current`)[0]).borderBottomColor;
  expect(marker(".lm-DockPanel-tabBar:not([data-active-area])")).not.toBe(marker("[data-active-area]"));
  await userEvent.keyboard("{Control>}{Alt>}g{/Alt}{/Control}");
  await eventually(active).toBe(start);
});

/** Press `entry` in the menu of the area that shows the tab titled `title`. */
async function areaMenu(title: string, entry: string): Promise<void> {
  await pressed(async () => {
    const bar = (await found(`.lm-TabBar-tab[title='${title}']`)).closest(".lm-DockPanel-tabBar");
    return found(".np-TabMenu", bar ?? document);
  });
  await pressed(async () => {
    await found("[data-area-menu] [role='menuitem']");
    const each = all("[data-area-menu] [role='menuitem']").find((one) => one.textContent?.includes(entry));
    if (each === undefined) throw new Error(`the area's menu has no ${entry}`);
    return each;
  });
  await eventually(() => all("[data-area-menu]").length).toBe(0);
}

test("test_ver102_q_a_tab_bars_menu_splits_maximises_restores_and_closes_the_others", { tags: ["ci"] }, async () => {
  const [one, two] = [pane("1"), pane("2")];
  const holding = (view: string): Group | undefined => groups().find((each) => each.views.includes(view));
  await opened("1", "2");
  await areaMenu("Pane 2", "Split right");
  await eventually(() => groups().length).toBe(2);
  await eventually(() => holding(two)?.views).toEqual([two]);
  const before = await areas(page);
  await areaMenu("Pane 2", "Maximise area");
  await eventually(groups).toEqual([{ views: [two], active: two }]);
  const [box] = await areas(page);
  expect(box.width).toBeGreaterThanOrEqual(width("views") - 2 * 8);
  // The arrangement saved meanwhile is the whole one.
  expect(page.state().shownDock).toHaveProperty("split");
  await areaMenu("Pane 2", "Restore areas");
  await eventually(() => groups().length).toBe(2);
  const sorted = (each: typeof before) => each.toSorted((a, b) => a.left - b.left);
  await eventually(async () => sorted(await areas(page))).toEqual(sorted(before));
  await areaMenu("Pane 1", "Close other views");
  await eventually(() => holding(one)).toEqual({ views: [one], active: one });
});

test("test_ver102_q_a_tab_names_no_item_while_one_items_views_are_open_and_each_its_own_after", async () => {
  // Each tab's text by its tooltip's: `Pane a` for `Pane a, charged-tube`.
  const tabs = (): Record<string, string> =>
    Object.fromEntries(
      all("#workspace .lm-TabBar-tab").map((each) => [
        each.title,
        each.querySelector(".lm-TabBar-tabLabel")?.textContent ?? "",
      ]),
    );
  anyModel(page);
  items(page).physics.push({ name: "second", changed: false, refused: false });
  page.changed("frame:project");
  for (const n of ["a", "b"]) await page.execute("panes:open", { n, item: STUDY });
  const served = "Pane served study/charged-tube";
  // Study's own view of the study stands beside the panes: every view shown is of one item.
  await eventually(tabs).toEqual({
    "Case, charged-tube": "Case",
    [served]: served,
    "Pane a, charged-tube": "Pane a",
    "Pane b, charged-tube": "Pane b",
  });
  await page.execute("panes:open", { n: "c", item: "physics/second" });
  await eventually(tabs).toEqual(
    Object.fromEntries(
      ["Case, charged-tube", served, "Pane a, charged-tube", "Pane b, charged-tube", "Pane c, second"].map((each) => [
        each,
        each,
      ]),
    ),
  );
});

const tabMarks = (): HTMLElement[] => all("#workspace .lm-TabBar-tab .lm-TabBar-tabCloseIcon");

test("test_ver102_q_the_tab_in_front_draws_a_close_mark_that_no_reader_is_told_and_a_press_on_it_closes_its_view", async () => {
  await opened("1", "2", "3");
  const shown = (): HTMLElement[] => tabMarks().filter((mark) => mark.getBoundingClientRect().width > 0);
  await eventually(() => shown().map((mark) => mark.parentElement?.title)).toEqual(["Pane 3"]);
  expect(tabMarks().filter((mark) => mark.getAttribute("aria-hidden") !== "true")).toEqual([]);
  expect(getComputedStyle(shown()[0], "::before").content).toContain("\u00d7");
  await pressed(".lm-TabBar-tab[title='Pane 3'] .lm-TabBar-tabCloseIcon");
  await eventually(() => groups().flatMap((each) => each.views)).not.toContain(pane("3"));
});

test("test_ver102_q_at_320_px_a_press_in_the_middle_of_a_shrunk_tab_closes_no_view", { tags: ["ci"] }, async () => {
  await window_.viewport(320, 800);
  await opened("1", "2", "3", "4", "5", "6");
  const open = groups().flatMap((each) => each.views).length;
  for (const title of ["Pane 6", "Pane 4"]) {
    await pressed(`.lm-TabBar-tab[title='${title}']`);
    await eventually(active).toBe(pane(title.slice(-1)));
    await settled(page);
    expect(groups().flatMap((each) => each.views)).toHaveLength(open);
  }
});

test.each([
  ["as_tabs_of_one_area", 600],
  ["beside_one_another", 1280],
])("test_ver102_q_a_tools_views_opened_%s_leave_the_first_of_them_active_and_in_front", async (_, width) => {
  await window_.viewport(width, 800);
  await page.execute("app:show-tool", { item: STUDY, tool: "panes:file" });
  const own = pane(`file ${STUDY}`);
  await eventually(() => groups().flatMap((each) => each.views).length).toBeGreaterThanOrEqual(3);
  await settled(page);
  expect(groups().map((each) => each.active)).toContain(own);
  expect(active()).toBe(own);
});

test("test_ver102_q_a_view_mounted_after_it_became_active_gives_the_pane_its_form", async () => {
  const form: Form = {
    sections: [{ title: "Own", fields: [{ id: "own.n", label: "N", kind: "number", value: 1 }] }],
  };
  let finish: (() => void) | undefined;
  const mount = (): Promise<ViewHandle> =>
    new Promise((resolve) => {
      finish = () => resolve({ dispose: () => undefined, properties: () => form });
    });
  onTestFinished(workspace.register({ kind: "own:late", title: () => "late", mount }, "own"));
  workspace.open("own:late", {});
  await eventually(active).toMatch(/^own:late/);
  await eventually(() => finish).toBeDefined();
  await settled(page);
  expect(all(FOLLOWS)).toEqual([]);
  finish?.();
  await eventually(() => all(FOLLOWS).length).toBe(1);
});

/** Choose the command `label` in the palette, by the keys, and wait until it has closed. */
async function chosen(label: string): Promise<void> {
  await userEvent.keyboard("{Control>}k{/Control}");
  await found(".np-Palette input");
  await userEvent.keyboard(label);
  await userEvent.keyboard("{Enter}");
  await eventually(() => all(".np-Palette").length).toBe(0);
  await settled(page);
}

const tabFocused = (): string | null =>
  document.activeElement?.classList.contains("lm-TabBar-tab") ? (document.activeElement as HTMLElement).title : null;

test.each([
  ["delete_on", () => userEvent.keyboard("{Delete}")],
  ["the_close_mark_of", () => pressed(".lm-TabBar-tab[title='Pane 3'] .lm-TabBar-tabCloseIcon")],
])("test_ver102_q_%s_a_focused_tab_among_others_leaves_the_focus_on_the_tab_shown_next", async (_, close) => {
  await opened("1", "2", "3");
  await focused(".lm-TabBar-tab[title='Pane 3']");
  await close();
  await eventually(() => groups().flatMap((each) => each.views)).not.toContain(pane("3"));
  await eventually(tabFocused).not.toBeNull();
  expect(document.activeElement?.classList.contains("lm-mod-current")).toBe(true);
});

test("test_ver102_q_the_close_mark_of_the_active_view_makes_the_view_its_own_area_shows_next_active", {
  tags: ["ci"],
}, async () => {
  await onItsTab(true);
  await pressed(".lm-TabBar-tab[title='Pane 2']");
  await eventually(active).toBe(pane("2"));
  await page.execute("workspace:move-to-next");
  await eventually(() => groups().at(-1)?.views).toEqual([pane("3"), pane("2")]);
  await pressed(".lm-TabBar-tab[title='Pane 2'] .lm-TabBar-tabCloseIcon");
  await eventually(() => groups().at(-1)?.views).toEqual([pane("3")]);
  await eventually(active).toBe(pane("3"));
});

/** Three panes, in two areas where `split`, with the focus on the active view's tab, whose title it returns. */
async function onItsTab(split: boolean): Promise<string> {
  await opened("1", "2", "3");
  if (split) {
    await page.execute("workspace:split-right");
    await eventually(() => groups().length).toBe(2);
    await settled(page);
  }
  const title = `Pane ${new URLSearchParams(active().split("?")[1]).get("n")}`;
  await focused(`.lm-TabBar-tab[title='${title}']`);
  return title;
}

test.each([
  ["split_down", "workspace:split-down", false],
  ["split_right", "workspace:split-right", false],
  ["moved_to_the_next_area", "workspace:move-to-next", true],
  ["maximised", "workspace:maximise", true],
  ["kept_as_the_others_close", "workspace:close-others", false],
])(
  "test_ver102_q_a_view_%s_by_its_focused_tab_leaves_the_focus_on_its_tab",
  { tags: ["ci"] },
  async (_, command, split) => {
    const title = await onItsTab(split);
    await page.execute(command);
    await settled(page);
    await eventually(tabFocused).toBe(title);
    if (command === "workspace:maximise") {
      await page.execute(command);
      await settled(page);
      await eventually(tabFocused).toBe(title);
    }
  },
);

test.each([
  ["split_down", "Split down", false],
  ["moved_to_the_next_area", "Move view to next area", true],
])(
  "test_ver102_q_a_view_%s_from_the_palette_gives_the_focus_back_to_its_tab",
  { tags: ["ci"] },
  async (_, label, split) => {
    const title = await onItsTab(split);
    await chosen(label);
    await eventually(tabFocused).toBe(title);
  },
);

test("test_ver102_q_a_view_closed_from_the_palette_gives_the_focus_to_the_tab_shown_next", {
  tags: ["ci"],
}, async () => {
  await onItsTab(false);
  // *Close other views* stands first of the two that "Close view" finds, so the list moves down once.
  await userEvent.keyboard("{Control>}k{/Control}");
  await found(".np-Palette input");
  await userEvent.keyboard("Close view{ArrowDown}{Enter}");
  await eventually(() => all(".np-Palette").length).toBe(0);
  await eventually(() => groups().flatMap((each) => each.views)).not.toContain(pane("3"));
  await eventually(tabFocused).not.toBeNull();
  expect(document.activeElement?.classList.contains("lm-mod-current")).toBe(true);
});

test.each([
  ["grow", "Grow active area", 1],
  ["shrink", "Shrink active area", -1],
] as const)(
  "test_ver102_q_%s_chosen_in_the_palette_moves_the_separator_as_in_the_view_menu",
  { tags: ["ci"] },
  async (_, label, sign) => {
    await opened("1", "2");
    await page.execute("workspace:split-right");
    await eventually(() => groups().length).toBe(2);
    await settled(page);
    const own = decodeURIComponent(active());
    const widthOf = async (): Promise<number> =>
      (await areas(page)).find((each) => each.views.includes(own))?.width ?? 0;
    const before = await widthOf();
    await chosen(label);
    expect(sign * ((await widthOf()) - before)).toBeGreaterThan(30);
  },
);
