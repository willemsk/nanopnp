// VER-102 (k) to (o) and (v), VER-112 (k) and VER-142 (o), on the page's side: the project tree's tool rows, a tool's views beside
// one another, a suite's served tree with its nodes, and the bottom panel's tabs of a suite, over the fixture plugin
// `panes`'s recorded tools and tree.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { userEvent, page as window_ } from "vitest/browser";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import { all, areas, button, eventually, focusedField, found, named, pressed, STUDY, viewIds } from "./frame";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});
beforeEach(() => page.fresh());

const PANE = "[data-region='properties']";
const toolRow = (tool: string): string => `[data-tool-row='${STUDY}#${tool}']`;

test("test_ver102_k_show_field_selects_the_row_of_the_tool_that_holds_the_path_and_focuses_it", async () => {
  await page.execute("app:show-field", { item: STUDY, path: "panes.label" });
  await eventually(focusedField).toBe("panes.label");
  expect(page.state().suite).toBe("study");
  const selected = () => all("[role='row'][aria-selected='true'] [data-tool-row]").map((each) => each.dataset.toolRow);
  await eventually(selected).toEqual([`${STUDY}#panes:other`]);
  // The tool's section and its footer each name the tool.
  await eventually(() => new Set(all(`${PANE} [data-tool]`).map((each) => each.dataset.tool))).toEqual(
    new Set(["panes:other"]),
  );
});

test("test_ver102_l_a_tool_row_shows_its_states_glyph_and_word_and_a_bar_while_it_builds", async () => {
  // The study's tools stand under its row once Study's suite shows.
  await page.execute("app:show-field", { item: STUDY, path: "panes.count" });
  await found(toolRow("panes:served"));
  const states = page.answers["panes/states"] as Record<string, Record<string, { state: string; word: string }>>;
  for (const [state, glyph] of [
    ["empty", "○"],
    ["building", "●"],
    ["built", "✓"],
    ["blocked", "✕"],
  ]) {
    states[STUDY]["panes:served"] = { state, word: `word ${state}` };
    page.changed("panes:form");
    const row = await found(`${toolRow("panes:served")}[data-state='${state}']`);
    expect(row.querySelector(".np-ToolState")?.textContent, state).toBe(glyph);
    expect(row.title, state).toBe(`Served: word ${state}`);
    expect(
      all(".sr-only", row).map((each) => each.textContent),
      state,
    ).toContain(`, word ${state}`);
    expect(all(".np-ToolBar", row), state).toHaveLength(state === "building" ? 1 : 0);
  }
});

test("test_ver142_o_a_blocked_tool_says_why_and_a_tool_that_builds_nothing_has_no_mark", async () => {
  await page.execute("app:show-field", { item: STUDY, path: "panes.count" });
  const row = await found(toolRow("panes:served"));
  const states = page.answers["panes/states"] as Record<string, Record<string, Record<string, string>>>;
  const footer = `${PANE} .np-FooterState`;
  const reason = "Type a number at Count.";
  /** The mark and its tooltip on the row in the tree, then in the footer of the tool's form; null for no mark. */
  const marks = () =>
    [toolRow("panes:served"), footer].map((place) => {
      const [mark] = all(`${place} .np-ToolState`);
      return mark === undefined ? null : [mark.textContent, all(place)[0].title];
    });
  for (const [state, expected] of [
    [
      { state: "blocked", word: "blocked", tip: reason },
      [
        ["✕", `Served: ${reason}`],
        ["✕", reason],
      ],
    ],
    // A stage that the model does not walk: a dash with the reason.
    [
      { state: "none", word: "outline supplied" },
      [
        ["\u2013", "Served: outline supplied"],
        ["\u2013", ""],
      ],
    ],
    [{ state: "none", word: "" }, [null, null]],
  ] as const) {
    states[STUDY]["panes:served"] = state;
    page.changed("panes:form");
    await eventually(marks, JSON.stringify(state)).toEqual(expected);
    // The footer says the word itself, so its tooltip adds a reason alone.
    if (state.word) expect(all(footer)[0].textContent).toContain(state.word);
  }
  expect(row.isConnected).toBe(true);
});

/** The areas of the fixture's tool of three views, by the view each holds: `file`, `beside` it and `under` it. */
async function threeAreas(width = 1440) {
  await window_.viewport(width, 900);
  await page.execute("app:show-field", { item: STUDY, path: "panes.file" });
  await eventually(() => viewIds().some((each) => each.includes("n=under"))).toBe(true);
  const boxes = await areas(page);
  const holding = (name: string) => {
    const each = boxes.filter((box) => box.views.some((view) => view.includes(`n=${name}`)));
    expect(each, `the areas that hold ${name}`).toHaveLength(1);
    return each[0];
  };
  return { boxes, file: holding("file"), beside: holding("beside"), under: holding("under") };
}
const within = (value: number, of: number, by: number): void => expect(Math.abs(value - of)).toBeLessThanOrEqual(by);

test("test_ver102_m_a_view_named_beside_opens_in_a_second_area", async () => {
  const { beside, file } = await threeAreas();
  expect(beside).not.toEqual(file);
});

test("test_ver102_n_a_tools_three_views_beside_open_in_an_area_each", async () => {
  expect((await threeAreas()).boxes).toHaveLength(3);
});

test("test_ver102_n_the_view_beside_right_stands_over_the_full_height", async () => {
  const { file, beside, under } = await threeAreas();
  expect(beside.left).toBeGreaterThan(file.left);
  within(beside.top, file.top, 2);
  within(beside.height, under.top + under.height - file.top, 2);
});

test("test_ver102_n_the_view_beside_down_stands_under_the_first", async () => {
  const { file, beside, under } = await threeAreas();
  within(under.left, file.left, 2);
  expect(under.top).toBeGreaterThan(file.top);
  expect(under.left + under.width).toBeLessThanOrEqual(beside.left + 2);
});

// At 700 px the view area is wide enough for two, and the frame stands in one column.
test.each([600, 700])("test_ver102_o_at_%i_px_a_tools_views_beside_open_as_tabs_of_one_area", async (wide) => {
  const { boxes, file, beside, under } = await threeAreas(wide);
  expect(boxes).toHaveLength(1);
  expect(beside).toEqual(file);
  expect(under).toEqual(file);
});

test("test_ver102_n_a_tools_shown_write_hears_its_row_selected", async () => {
  await page.execute("app:show-field", { item: STUDY, path: "panes.count" });
  await pressed(toolRow("panes:file"));
  await found("[data-tool='panes:file'] [data-field='panes.file']");
  await eventually(() => page.writes.filter((each) => each.name === "panes/shown").map((each) => each.values)).toEqual([
    { root: "/project", item: STUDY, tool: "panes:file" },
  ]);
});

interface Model {
  name: string;
  item: string;
}

// Each row's name: what stands before each of its line breaks, whether it is cut, and its tooltip.
function namesDrawn() {
  return all("[data-region='rail'] [data-item]").map((row) => {
    const label = row.querySelector<HTMLElement>(".np-RowLabel");
    if (label === null) throw new Error(`the row ${row.dataset.item} has no name`);
    const tops = [...label.childNodes]
      .filter((each): each is Text => each instanceof Text)
      .flatMap((node) =>
        [...node.data].map((_, at) => {
          const range = document.createRange();
          range.setStart(node, at);
          range.setEnd(node, at + 1);
          return Math.round(range.getBoundingClientRect().top);
        }),
      );
    const text = label.textContent ?? "";
    return {
      item: row.dataset.item ?? "",
      name: text,
      title: label.title,
      breaks: tops.flatMap((top, at) => (at > 0 && top !== tops[at - 1] ? [text[at - 1]] : [])),
      cut: label.scrollWidth > label.clientWidth,
    };
  });
}

test("test_a_name_in_the_tree_breaks_at_a_hyphen_or_an_underscore_and_is_else_cut_at_its_end", async () => {
  // Broken inside a word, `dielectric-tube` reads as `dielectri` and `c-tube`.
  const [long, underscored] = ["polyelectrolytebrush-9", "wild_type_pore_2020"];
  const names = ["dielectric-tube", underscored, long];
  const tree = page.answers["frame/tree"] as { studies: { name: string; models: Record<string, Model> }[] };
  const { items } = page.answers["frame/project"] as { items: Record<string, { name: string }[]> };
  const [study] = tree.studies;
  const [kept] = items.continuum;
  for (const name of names) {
    const continuum = { ...study.models.continuum, name, item: `continuum/${name}` };
    tree.studies.push({ ...study, name: `study-${name}`, models: { ...study.models, continuum } });
    items.study.push({ ...items.study[0], name: `study-${name}` });
    items.continuum.push({ ...kept, name });
  }
  page.changed("frame:project");
  const rows = new Map<string, ReturnType<typeof namesDrawn>[number]>();
  // The tree unfolds one study at a time, and a model's row stands under its study.
  for (const [unfolded, name] of [[study.name, kept.name], ...names.map((each) => [`study-${each}`, each])]) {
    if (page.state().study !== unfolded) await pressed(`[data-item='study/${unfolded}'] .np-Chevron`);
    await found(`[data-item='continuum/${name}']`);
    for (const each of await still(namesDrawn)) rows.set(each.item, each);
  }
  const drawn = [...rows.values()];
  expect(drawn.map((each) => each.title)).toEqual(drawn.map((each) => each.name));
  expect(drawn.flatMap((each) => each.breaks).filter((each) => !["-", "_", " "].includes(each))).toEqual([]);
  for (const name of ["dielectric-tube", underscored]) expect(rows.get(`continuum/${name}`)?.cut, name).toBe(false);
  expect(rows.get(`continuum/${long}`)?.cut).toBe(true);
  // The row's free width goes to the name before a second line does.
  expect(rows.get(`continuum/${kept.name}`)?.breaks).toEqual([]);
});

test("test_ver102_q_a_tools_name_stands_one_indent_right_of_its_models", async () => {
  const [model] = all("[data-region='rail'] [data-item^='continuum/']");
  const [tool] = all(`[data-region='rail'] [data-tool-row^='${model.dataset.item}#']`);
  const [over, under] = [model, tool].map(
    (each) => each.querySelector(".np-RowLabel")?.getBoundingClientRect().left ?? 0,
  );
  const indent = Number.parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--tree-indent"));
  const rem = Number.parseFloat(getComputedStyle(document.documentElement).fontSize);
  expect(under - over).toBeCloseTo(indent * rem, 1);
});

const nodeRow = (node: string): string => `[data-region='rail'] [data-node='${node}']`;
const nodeShown = (): string | undefined => all<HTMLInputElement>(`${PANE} [data-field='panes.node'] input`)[0]?.value;

async function analysisTree(): Promise<void> {
  await page.execute("app:suite-analysis");
  await found(nodeRow("panes/things:one"));
}

test("test_ver102_v_a_served_tree_stands_for_the_items_and_a_node_shows_its_tools_form_and_views", async () => {
  await analysisTree();
  expect(all("[data-region='rail'] [data-item]")).toEqual([]);
  const one = nodeRow("panes/things:one");
  await eventually(() => all(`${one} [data-mark='warning']`)[0]?.title).toBe("two deviations");
  await pressed(one);
  await eventually(nodeShown).toBe("panes/things:one");
  await eventually(() => viewIds().some((each) => each.includes("node panes/things:one"))).toBe(true);
  expect(page.state().selection).toBe("panes/things:one");
  // The keys reach the node under it: down, then Enter selects.
  await userEvent.keyboard("{ArrowDown}{Enter}");
  await eventually(nodeShown).toBe("panes/things:inner");
  await page.quiet();
  // A node is no item of the project: no write names it the current one.
  expect(page.writes.filter((each) => each.name.startsWith("frame/"))).toEqual([]);
});

interface Nodes {
  branches: { nodes: { id: string; label: string; icon?: string; tool: string }[] }[];
}

test("test_ver102_v_a_heads_add_selects_its_answer_and_a_node_deleted_closes_its_views", async () => {
  // The fixture's own tree, as each action leaves it.
  page.answers["write/panes/act"] = ({ action }: Record<string, unknown>) => {
    const [branch] = (page.answers["panes/tree"] as Nodes).branches;
    if (action === "add") branch.nodes.push({ id: "panes/things:two", label: "Two", icon: "map", tool: "panes:node" });
    else branch.nodes.shift();
    queueMicrotask(() => page.changed("panes:tree"));
    return action === "add" ? { select: "panes/things:two" } : null;
  };
  await analysisTree();
  await pressed("[data-branch='panes/things'] button[aria-label='Add a thing']");
  await eventually(() => page.state().selection).toBe("panes/things:two");
  await pressed(nodeRow("panes/things:one"));
  await eventually(nodeShown).toBe("panes/things:one");
  await eventually(() => viewIds().filter((each) => each.includes("things")).length).toBeGreaterThanOrEqual(1);
  await pressed("[data-node-menu='panes/things:one']");
  await pressed(() => named("[role='menuitem']", "Delete"));
  await button("Delete", "[role='alertdialog']");
  await eventually(() => all(nodeRow("panes/things:one")).length).toBe(0);
  await eventually(() => viewIds().filter((each) => each.includes("things:one"))).toEqual([]);
  expect(page.writes.filter((each) => each.name === "panes/act").map((each) => each.values)).toEqual([
    { root: "/project", node: "panes/things", action: "add" },
    { root: "/project", node: "panes/things:one", action: "drop" },
  ]);
});

const TABS = "[data-region='bottom'] [role='tab']";
const tabs = () => ({
  names: all(TABS).map((each) => (each.textContent ?? "").trim()),
  shown: all(`${TABS}[aria-selected='true']`).map((each) => (each.textContent ?? "").trim()),
});

test("test_ver112_k_analysis_lists_its_tables_in_the_bottom_panel_and_another_suite_the_queue", async () => {
  // A table tab left in every suite would read Analysis's results under Study; a saved tab the suite does not list
  // would leave the panel with no tab shown.
  await analysisTree();
  await page.execute("app:show-queue");
  await pressed(() => named(TABS, "Probes"));
  await found("[data-region='bottom'] .np-PanelView .np-ViewContent :is(table, p)");
  const frame = ["Queue", "Requests", "Log", "Problems", "Changed values"];
  await eventually(tabs).toEqual({
    names: [...frame, "Probes", "Quantities", "Cut values", "Console"],
    shown: ["Probes"],
  });
  await page.execute("app:suite-study");
  await eventually(tabs).toEqual({ names: [...frame, "Console"], shown: ["Queue"] });
  const { frame: saved } = page.state().workspace as { frame: { bottom_tab: string } };
  expect(saved.bottom_tab).toBe("analysis:probes");
  await page.execute("app:suite-analysis");
  await eventually(() => tabs().shown).toEqual(["Probes"]);
  await eventually(() => tabs().names).toHaveLength(9);
});
