// VER-108, VER-112 (l), VER-121 (i) to (m) and VER-123 (m), on the page's side: Study over the recorded solved project, its four
// tools' forms and views, what they write, and what they draw of a run, a sweep and a refused value.

import { beforeAll, beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { commands, userEvent, page as window_ } from "vitest/browser";
import type { PlotScene, TableScene } from "../../src/scenes";
import { aim, drag, press } from "../browser";
import { all, button, dialogFocused, eventually, first, focused, found, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";

const NAME = "charged-tube";
const ITEM = `study/${NAME}`;
const BIAS = "boundary_conditions.bias_V";
const TYPED_BIAS_V = 0.1;
/** The topics a write of the study's file names. */
const WRITTEN = ["study:study", "frame:project", "frame:changes", "frame:problems", "frame:history"];

let page: OpenPage;
/** Each view's draws at the test's start: the page counts them over its life. */
let before: Record<string, number>;
beforeAll(async () => {
  page = await openPage("study/solved");
});
beforeEach(async () => {
  await page.fresh();
  await commands.mouse([{ do: "move", x: 0, y: 0 }]);
  // A view the page starts on is drawn already.
  const open = (page.state().groups as { views: string[] }[]).flatMap((each) => each.views);
  before = Object.fromEntries(
    Object.entries(page.state().revs as Record<string, number>).filter(([view]) => !open.includes(view)),
  );
});

// -- What the page shows ------------------------------------------------------------------------------------------

type Tool = "overview" | "setup" | "sweep" | "runs";
/** The views each tool opens: the kind, the read and the title of each. */
const VIEWS: Record<Tool, [string, string, string][]> = {
  overview: [["views:table", "case", "Case"]],
  setup: [["study:map", "map", "Study"]],
  sweep: [["views:table", "points", "Points"]],
  runs: [
    ["views:plot", "convergence", "Convergence"],
    ["views:table", "manifest", "Manifest"],
    ["views:table", "differences", "Differences"],
    ["views:table", "runs", "Runs"],
    ["views:table", "rungs", "Rungs"],
  ],
};
/** What each tool's form holds once it is drawn. */
const SHOWN: Record<Tool, string> = {
  overview: "[data-field='whole']",
  setup: "[data-field='more']",
  sweep: "[data-field='sweep-mode']",
  runs: "[data-note='picked']",
};
const viewsOf = (tool: Tool): string[] =>
  VIEWS[tool].map(([kind, read, title]) => {
    const subject = { item: ITEM, source: `study/${read}`, study: NAME, title: `${title}, ${NAME}` };
    return `${kind}?${Object.entries(subject)
      .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
      .join("&")}`;
  });
const [PLOT, MANIFEST, DIFFERENCES, RUNS, RUNGS] = viewsOf("runs");

const PROPERTIES = "[data-region='properties']";
const row = (tool: Tool): string =>
  tool === "overview"
    ? `[data-project-tree] [data-item='${ITEM}'] .np-StudyName`
    : `[data-tool-row='${ITEM}#study:${tool}']`;
const form = (tool: Tool, inner = ""): string => `${PROPERTIES} [data-tool='study:${tool}'] ${inner}`.trim();
const field = (tool: Tool, path: string): string => form(tool, `[data-field='${path}']`);
const action = (tool: Tool, name: string): string => form(tool, `button[data-action='${name}']`);
const input = (tool: Tool, path: string): Promise<HTMLInputElement> => found(`${field(tool, path)} input`);

/** The box of an axis' values, which wraps onto more lines. */
const listBox = (path: string): Promise<HTMLTextAreaElement> => found(`${field("sweep", path)} textarea`);

/** A view's own element. */
const panel = (view: string): HTMLElement => {
  const each = all("[data-view-id]").find((one) => one.dataset.viewId === view);
  if (each === undefined) throw new Error(`no view ${view} stands`);
  return each;
};
const revision = (view: string): number =>
  ((page.state().revs as Record<string, number>)[view] ?? 0) - (before[view] ?? 0);
const drawn = (view: string, after = 0): Promise<void> =>
  eventually(() => revision(view)).toBeGreaterThan(after) as unknown as Promise<void>;

/** Select a tool's row under the study, and wait for its form. */
async function select(tool: Tool): Promise<void> {
  await pressed(row(tool));
  await found(form(tool, SHOWN[tool]));
}

interface Row {
  key: string | null;
  picked: boolean;
  cells: string[];
  group: string | null;
  head: string;
}
/** The rows of a table view, not its groups' headers: the head whole, its group and a dot before it. */
const rowsOf = (view: string): Row[] =>
  all<HTMLTableRowElement>("tbody tr:not(.np-views-group)", panel(view)).map((each) => ({
    key: each.dataset.key ?? null,
    picked: each.dataset.picked !== undefined,
    cells: [...each.children].map((cell) => cell.textContent ?? ""),
    group: each.dataset.group ?? null,
    head: `${each.dataset.prefix ?? ""}${each.children[0]?.textContent ?? ""}`,
  }));
const picked = (): (string | null)[] =>
  rowsOf(RUNS)
    .filter((each) => each.picked)
    .map((each) => each.key);
const runsRow = (key: string): Promise<HTMLElement> => found(`tbody tr[data-key='${key}']`, panel(RUNS));

/** The rows of the plot's own table of its values. */
async function plotRows(): Promise<(string | null)[][]> {
  if (!all(".np-views-plot-table", panel(PLOT)).some((each) => each.checkVisibility()))
    await pressed(() => found(".np-views-strip button[data-tool='table']", panel(PLOT)));
  return all(".np-views-plot-table tbody tr", panel(PLOT)).map((each) =>
    [...each.querySelectorAll("td, th")].map((cell) => cell.textContent),
  );
}
const place = (): { suite: unknown; item: unknown; tool: unknown } => {
  const { suite, selection: item, tool } = page.state();
  return { suite, item, tool };
};
const selectedRows = (): (string | undefined)[] =>
  all("[role=row][aria-selected=true] [data-tool-row]").map((each) => each.dataset.toolRow);

// -- What the server would answer ---------------------------------------------------------------------------------

interface Field {
  id: string;
  label: string;
  value: unknown;
  changed: string | null;
  refusal: string | null;
  resets: boolean;
  choices: { value: string; label: string; held: string | null }[] | null;
  kind: string;
}
interface Action {
  id: string;
  label: string;
  held: string | null;
  command?: string | null;
  args?: Record<string, unknown> | null;
}
interface Line {
  id: string;
  label: string;
  lines: string[];
  fields: Field[];
  actions: Action[];
}
interface Note {
  id: string;
  tone: string;
  title: string | null;
  lines: string[];
  actions: Action[];
  verdict: boolean;
}
interface Section {
  title: string | null;
  notes: Note[];
  fields: Field[];
  tables: { id: string; columns: string[]; rows: Line[] }[];
  actions: Action[];
}
const pane = (tool: Tool): { sections: Section[] } =>
  page.answers[`study/pane?item=${ITEM}&tool=study:${tool}`] as { sections: Section[] };
const table = (tool: Tool, id: string): Line[] =>
  pane(tool)
    .sections.flatMap((each) => each.tables)
    .find((each) => each.id === id)?.rows ?? [];
const fieldOf = (tool: Tool, id: string): Field => {
  const { sections } = pane(tool);
  const each = [
    ...sections.flatMap((one) => one.fields),
    ...sections.flatMap((one) => one.tables.flatMap((of) => of.rows.flatMap((line) => line.fields))),
  ].find((one) => one.id === id);
  if (each === undefined) throw new Error(`the recorded form ${tool} holds no ${id}`);
  return each;
};
const actionOf = (tool: Tool, id: string): Action => {
  const each = pane(tool)
    .sections.flatMap((one) => one.actions)
    .find((one) => one.id === id);
  if (each === undefined) throw new Error(`the recorded form ${tool} holds no action ${id}`);
  return each;
};
const noteOf = (tool: Tool, id: string): Note => {
  const each = pane(tool)
    .sections.flatMap((one) => one.notes)
    .find((one) => one.id === id);
  if (each === undefined) throw new Error(`the recorded form ${tool} holds no note ${id}`);
  return each;
};
const scene = <T = TableScene>(read: string): T => page.answers[`study/${read}?study=${NAME}`] as T;

interface Values {
  tool: string;
  field?: string;
  value?: unknown;
  action?: string;
  reset?: boolean;
}
const written = (name: string): Record<string, unknown>[] =>
  page.writes.filter((each) => each.name === name).map((each) => each.values);
const sent = (): unknown[] =>
  written("study/set").map(({ tool, field: path, value, action: act, reset }) =>
    act !== undefined ? [tool, act] : reset === true ? [tool, path, "reset"] : [tool, path, value],
  );

/** Answer the write `name` by `change`, which changes the answers as the server's own would, then name its topics. */
function answering<V = Values>(name: string, change: (values: V) => unknown, topics = WRITTEN): void {
  page.answers[`write/${name}`] = (values: Record<string, unknown>) => {
    const value = change(values as V) ?? true;
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value, topics })]);
  };
}

/** Set the bias in *Setup*'s form as the server gives it: the study's own, or the physics model's with null. */
function biasSet(value: number | string | null): void {
  Object.assign(fieldOf("setup", BIAS), {
    value: value ?? 0.05,
    changed: value === null ? null : "override",
    resets: value !== null,
    refusal: null,
  });
}
const history = (undo: string | null): void => {
  page.answers["frame/history"] = { undo, redo: null };
};
/** Answer an undo by `change`, naming the topics of the write it takes back. */
const undoing = (change: () => void, label: string): void =>
  answering("frame/undo", () => {
    change();
    history(null);
    return { label, item: ITEM, path: null, tool: null, values: null };
  });

/** Say in `tool`'s form that a check refuses the study, with the link to the value it names. */
function blocked(tool: Tool, said: string, link: Pick<Action, "label" | "args">): void {
  const [first] = pane(tool).sections;
  pane(tool).sections.unshift({
    ...first,
    title: null,
    fields: [],
    tables: [],
    actions: [],
    notes: [
      {
        ...noteOf("runs", "picked"),
        id: "problem",
        tone: "error",
        title: "Study blocked",
        lines: [said],
        actions: [{ id: "to-field", held: null, command: "app:show-field", ...link }],
        verdict: true,
      },
    ],
  });
}
const unblocked = (tool: Tool): void => {
  pane(tool).sections = pane(tool).sections.filter((each) => !each.notes.some((one) => one.id === "problem"));
};

// -- (b) Overview -------------------------------------------------------------------------------------------------

test("test_ver108_b_overview_names_the_models_and_each_physics_value_as_look_text_with_its_owner", async () => {
  await select("overview");
  await page.quiet();
  const line = (of: string, id: string, part: string): string | null | undefined =>
    all(form("overview", `[data-table='${of}'] [data-row='${id}'] ${part}`))[0]?.textContent;
  for (const kind of ["molecular", "continuum", "physics"]) expect(line("models", kind, ".np-TableLine")).toBe(NAME);
  const physics = table("overview", "physics");
  expect(physics.length).toBeGreaterThan(0);
  for (const { id, label, lines } of physics) {
    expect(line("physics", id, ".np-TableLabel")).toBe(label);
    expect(line("physics", id, ".np-TableLine")).toBe(lines[0]);
  }
  expect(line("physics", BIAS, ".np-TableLine")).toMatch(/^50\u202fmV, set by /);
});

test("test_ver108_b_case_lists_the_values_set_and_with_the_whole_case_every_value", async () => {
  await select("overview");
  const [view] = viewsOf("overview");
  await drawn(view);
  const heads = (): string[] => rowsOf(view).map((each) => each.head);
  const set = scene("case").rows.map((each) => each[0] as string);
  await eventually(heads).toEqual(set);
  // The whole case adds each default to the values set, each group's together.
  answering("study/set", ({ value }) => {
    fieldOf("overview", "whole").value = value;
    const { rows, groups } = scene("case");
    const at = rows.findIndex((each) => each[0] === "physics.model");
    rows.splice(at, 0, ["physics.flow", "on", "default"]);
    groups?.splice(at, 0, groups[at]);
    rows.push(["name", NAME, "default"]);
    groups?.push(null);
  });
  // Its label toggles it.
  await pressed(`${field("overview", "whole")} .np-Label`);
  await eventually(sent).toEqual([["study:overview", "whole", true]]);
  const every = scene("case").rows.map((each) => each[0] as string);
  await eventually(heads).toEqual(every);
  expect(every.length).toBeGreaterThan(set.length);
  const tops = every.filter((each) => each.includes(".")).map((each) => each.split(".")[0]);
  await eventually(() => all("tbody tr.np-views-group", panel(view)).map((each) => each.textContent)).toEqual([
    ...new Set(tops),
  ]);
  await eventually(() => rowsOf(view).map(({ group, cells }) => [group, cells[0]])).toEqual(
    every.map((path) => {
      const [top, ...rest] = path.split(".");
      return rest.length > 0 ? [top, rest.join(".")] : [null, path];
    }),
  );
});

test("test_ver108_b_a_models_row_pressed_shows_that_models_suite_with_it_selected", async () => {
  page.answers["write/study/set"] = { select: `physics/${NAME}`, tool: "physics:equations" };
  await select("overview");
  await pressed(action("overview", "open:physics"));
  await eventually(() => [place().suite, place().item]).toEqual(["physics", `physics/${NAME}`]);
  expect(sent()).toEqual([["study:overview", "open:physics"]]);
  await found(`${PROPERTIES} [data-tool='physics:equations']`);
});

// -- (c), (d), (e) Setup ------------------------------------------------------------------------------------------

test("test_ver108_c_each_value_is_a_row_under_its_label_and_name_and_one_with_no_range_says_so", async () => {
  await select("setup");
  await page.quiet();
  expect(all(form("setup", "[data-table='values']"))).toHaveLength(1);
  const values = table("setup", "values");
  const each = (id: string, part: string): HTMLElement[] =>
    all(form("setup", `[data-table='values'] [data-row='${id}'] ${part}`));
  for (const { id, label, lines } of values) {
    expect(each(id, ".np-TableLabel")[0].textContent).toBe(label);
    expect(each(id, ".np-TableLine")[0].textContent).toBe(lines[0]);
    expect(each(id, "[data-field]")).toHaveLength(1);
  }
  expect(each(BIAS, ".np-TableLine")[0].textContent).toContain("No limit set");
});

/** The box of an output, and the label drawn over it, which a click reaches: also while a read is held back. */
const output = (word: string): HTMLInputElement =>
  all<HTMLInputElement>(form("setup", `[data-field='outputs'] input[value='${word}']`))[0];
const tick = (word: string): Promise<void> => press(() => output(word).closest(".np-Checkbox") as HTMLElement);
const unticked = (): string[] =>
  (fieldOf("setup", "outputs").choices ?? [])
    .map((each) => each.value)
    .filter((each) => !(fieldOf("setup", "outputs").value as string[]).includes(each));

test("test_ver108_c_an_output_ticked_stands_in_the_studys_file_and_unticked_leaves_it", async () => {
  answering("study/set", ({ value }) => {
    fieldOf("setup", "outputs").value = value;
  });
  await select("setup");
  const [word] = unticked();
  const held = fieldOf("setup", "outputs").value as string[];
  const outputs = (): unknown[] => written("study/set").map((each) => (each.value as string[]).toSorted());
  await tick(word);
  await eventually(outputs).toEqual([[...held, word].toSorted()]);
  await page.quiet();
  await eventually(() => output(word).checked).toBe(true);
  await tick(word);
  await eventually(outputs).toEqual([[...held, word].toSorted(), held]);
  await page.quiet();
  await eventually(() => output(word).checked).toBe(false);
});

test("test_ver108_c_an_output_ticked_while_an_earlier_ones_read_is_late_stays_ticked", async () => {
  // The late read unticked the box, and the next tick sent the outputs without it, saying nothing.
  await select("setup");
  const held = fieldOf("setup", "outputs").value as string[];
  const words = unticked().slice(0, 3);
  const PANE = `study/pane?item=${ITEM}&tool=study:setup`;
  const form_ = pane("setup");
  const outputs = fieldOf("setup", "outputs");
  const gate = (): { open: () => void; until: Promise<void> } => {
    let open = (): void => undefined;
    const until = new Promise<void>((done) => {
      open = done;
    });
    return { open, until };
  };
  // The first tick's read answers while the second tick's write is still out.
  const [read, write] = [gate(), gate()];
  let late = true;
  page.answers[PANE] = async () => {
    if (!late) return form_;
    const answer = structuredClone(form_);
    for (const each of answer.sections.flatMap((one) => one.fields))
      if (each.id === "outputs") each.label = "Late read";
    await read.until;
    return answer;
  };
  answering("study/set", ({ value }) => {
    outputs.value = value;
  });
  const answered = page.answers["write/study/set"] as (values: unknown) => unknown;
  page.answers["write/study/set"] = async (values: { value: string[] }) => {
    if (values.value.includes(words[1]) && !values.value.includes(words[2])) await write.until;
    return answered(values);
  };
  const asked = (): number => page.asked.filter((each) => each === PANE).length;
  const first = asked();
  await tick(words[0]);
  await eventually(asked).toBeGreaterThan(first);
  await tick(words[1]);
  await eventually(() => written("study/set").length).toBe(2);
  read.open();
  await eventually(() => all(field("setup", "outputs"))[0]?.textContent).toContain("Late read");
  expect(output(words[1]).checked).toBe(true);
  late = false;
  write.open();
  await page.quiet();
  await tick(words[2]);
  await eventually(() => written("study/set").length).toBe(3);
  expect((written("study/set")[2].value as string[]).toSorted()).toEqual([...held, ...words].toSorted());
  await page.quiet();
});

/** Open a list by its key: a long one's popover may cover the button, where a click's release would pick an option. */
async function openChoice(path: string, tool: Tool = "setup"): Promise<void> {
  await focused(`${field(tool, path)} button.np-SelectButton`);
  await userEvent.keyboard("{Enter}");
  await found("[role='option']");
}

test("test_ver108_d_more_values_offers_the_solvers_words_and_the_one_chosen_stands_in_the_file", async () => {
  const SOLVER = "numerics.linear.solver";
  const words = ["superlu", "umfpack"];
  answering("study/set", ({ field: path, value }) => {
    if (path !== "more") return;
    const more = fieldOf("setup", "more");
    more.value = value;
    const section = pane("setup").sections.find((each) => each.fields.includes(more));
    const choices = words.map((word) => ({ value: word, label: word, held: null }));
    section?.fields.push({ ...more, id: "more-value", label: "Linear solver", value: "umfpack", choices });
  });
  await select("setup");
  await openChoice("more");
  await pressed(`[role='option'][data-key='${SOLVER}']`);
  await found(field("setup", "more-value"));
  await eventually(() => all("[role='option']").length).toBe(0);
  await openChoice("more-value");
  await eventually(() => all("[role='option']").map((each) => each.dataset.key)).toEqual(words);
  await pressed(`[role='option'][data-key='${words[0]}']`);
  await eventually(sent).toEqual([
    ["study:setup", "more", SOLVER],
    ["study:setup", "more-value", words[0]],
  ]);
});

test("test_ver108_e_a_variable_stands_with_its_unit_and_an_unknown_unit_is_refused_at_its_box", {
  tags: ["ci"],
}, async () => {
  const UNKNOWN = "furlongs_per_fortnight_squared";
  const add = actionOf("setup", "add-variable");
  const reason = add.held;
  const boxes = ["variable-name", "variable-value", "variable-unit"];
  answering("study/set", ({ field: path = "", value, action: act }) => {
    if (value === UNKNOWN) throw { refusal: `The units library does not know ${UNKNOWN}. Write a unit such as nm.` };
    if (act === undefined) {
      fieldOf("setup", path).value = value;
      add.held = boxes.slice(0, 2).every((each) => fieldOf("setup", each).value) ? null : reason;
      return;
    }
    for (const each of boxes) fieldOf("setup", each).value = null;
    add.held = reason;
    table("setup", "variables").push({ id: "variables.gap", label: "gap", lines: ["12 Å"], fields: [], actions: [] });
  });
  await select("setup");
  const typed = async (path: string, text: string): Promise<void> => {
    await userEvent.fill(await input("setup", path), text);
    await userEvent.keyboard("{Enter}");
  };
  await typed("variable-unit", UNKNOWN);
  await eventually(() => first(`${field("setup", "variable-unit")} .np-Refusal`).textContent).toContain(UNKNOWN);
  for (const [path, text] of [
    ["variable-name", "gap"],
    ["variable-value", "12"],
    ["variable-unit", "angstrom"],
  ]) {
    await typed(path, text);
    await eventually(() => fieldOf("setup", path).value).toBe(text);
    await page.quiet();
  }
  await found(`${action("setup", "add-variable")}:not([disabled])`);
  await pressed(action("setup", "add-variable"));
  const line = form("setup", "[data-table='variables'] [data-row='variables.gap'] .np-TableLine");
  await eventually(() => first(line).textContent).toBe("12 Å");
  expect(sent()).toEqual([
    ["study:setup", "variable-unit", UNKNOWN],
    ["study:setup", "variable-name", "gap"],
    ["study:setup", "variable-value", "12"],
    ["study:setup", "variable-unit", "angstrom"],
    ["study:setup", "add-variable"],
  ]);
});

// -- (f) the study's map ------------------------------------------------------------------------------------------

interface MapScene {
  cells: { id: string; tools: { title: string; tool: string }[] }[];
  before: {
    lines: [string, string][];
    own: { title: string; item: string; tool: string; field: string; state: string; word: string }[];
  } | null;
}
const [SETUP] = viewsOf("setup");
const cellOf = (stage: string): string => `[data-cell='${stage}@${NAME}']`;

test("test_ver108_f_the_studys_map_is_its_column_with_a_part_for_the_solve_and_each_output", async () => {
  await select("setup");
  await drawn(SETUP);
  const { cells } = scene<MapScene>("map");
  const stages = ["molecular", "continuum", "charge", "physics", "setup", "runs", "results"];
  expect(cells.map((each) => each.id)).toEqual(stages.map((each) => `${each}@${NAME}`));
  await eventually(() => all("[data-cell]", panel(SETUP)).map((each) => each.dataset.cell)).toEqual(
    cells.map((each) => each.id),
  );
  const parts = () => all(`${cellOf("setup")} button:not([data-main])`, panel(SETUP)).map((each) => each.textContent);
  await eventually(parts).toEqual(["Sweep", "Solve", "Current"]);
  await eventually(() => all("button[data-main]", panel(SETUP))).toHaveLength(stages.length + 1);
});

/** Walk the map by the arrows to a stage's cell, and press `key` on it. */
async function pressCell(stage: string, key: string): Promise<void> {
  await select("setup");
  await drawn(SETUP);
  await focused(() => found(".np-study-grid button[tabindex='0']", panel(SETUP)));
  const here = (): string | undefined => document.activeElement?.closest<HTMLElement>("[data-cell]")?.dataset.cell;
  for (let each = 0; each < 8 && here() !== `${stage}@${NAME}`; each += 1) await userEvent.keyboard("{ArrowDown}");
  await eventually(here).toBe(`${stage}@${NAME}`);
  await userEvent.keyboard(key);
}

test("test_ver108_f_by_keys_a_models_cell_shows_its_suite_and_charge_maps_shows_mesos_charge_map", {
  tags: ["ci"],
}, async () => {
  const item = `continuum/${NAME}`;
  page.answers["write/study/open"] = { select: item, tool: "meso:charge" };
  await pressCell("continuum", "{Enter}");
  await eventually(() => [place().suite, place().item]).toEqual(["continuum", item]);
  await page.execute("app:suite-study");
  await eventually(() => place().suite).toBe("study");
  await pressCell("charge", " ");
  await eventually(place).toEqual({ suite: "meso", item, tool: "meso:charge" });
  await eventually(selectedRows).toEqual([`${item}#meso:charge`]);
  expect(written("study/open")).toEqual([{ root: "/project", study: NAME, pair: false }]);
});

// -- (g) the sweep ------------------------------------------------------------------------------------------------

test("test_ver108_g_points_holds_a_row_a_planned_point_with_its_values_wave_and_state", async () => {
  await select("sweep");
  const [view] = viewsOf("sweep");
  await drawn(view);
  const { columns, rows } = scene("points");
  expect(rows).toHaveLength(2);
  // Each point names the one its solve starts from.
  expect(rows.map((line) => line[columns.indexOf("Start")])).toEqual(["from scratch", "from point 1"]);
  await eventually(() => rowsOf(view).map((each) => each.cells)).toEqual(
    rows.map((line) => line.map((cell) => (typeof cell === "string" ? cell : (cell as { text: string }).text))),
  );
});

test("test_ver108_g_an_axis_removed_at_once_holds_run_sweep_and_ctrl_z_restores_the_sweep", async () => {
  const [axis] = table("sweep", "axes");
  const run = actionOf("sweep", "sweep");
  answering("study/set", () => {
    table("sweep", "axes").pop();
    run.held = "Add an axis to sweep.";
    history(`Change of study ${NAME}`);
  });
  undoing(() => {
    table("sweep", "axes").push(axis);
    run.held = null;
  }, `Change of study ${NAME}`);
  await select("sweep");
  await pressed(action("sweep", "remove-axis:0"));
  await found(`${action("sweep", "sweep")}[disabled]`);
  expect(sent()).toEqual([["study:sweep", "remove-axis:0"]]);
  expect(all("[role='alertdialog']")).toHaveLength(0);
  await eventually(() => all(form("sweep", "[data-actions] [data-held]")).map((each) => each.textContent)).toContain(
    "Add an axis to sweep.",
  );
  await eventually(() => (page.state().history as { undo: string | null }).undo).not.toBeNull();
  (document.activeElement as HTMLElement | null)?.blur();
  await userEvent.keyboard("{Control>}z{/Control}");
  await found(field("sweep", "axis:0"));
  await found(`${action("sweep", "sweep")}:not([disabled])`);
  expect(written("frame/undo")).toEqual([{ root: "/project" }]);
});

/** What a field of the sweep's form reads where no answer sets it. */
const plainField = (id: string, label: string, kind: string, value: unknown, more: Partial<Field> = {}): Field => ({
  ...fieldOf("sweep", "sweep-mode"),
  ...{ help: null, terms: null },
  ...{ id, label, kind, value, choices: null },
  ...more,
});
const wordsOf = (words: Record<string, string>): Field["choices"] =>
  Object.entries(words).map(([value, label]) => ({ value, label, held: null }));
const STEPS_OF = { typed: "Typed", linear: "Linear", log: "Logarithmic", symmetric: "Symmetric" };
/** The one axis's fields and its table's columns, by how the rows are combined. */
const COMBINED: Record<string, { columns: string[]; fields: () => Field[] }> = {
  every: {
    columns: ["Axis", "Steps"],
    fields: () => [
      plainField("axis-form:0", "Steps of bias, V", "choice", "typed", { choices: wordsOf(STEPS_OF) }),
      plainField("axis:0", "Values", "text", "-0.05, 0.05"),
      plainField("axis-origin:0", "Origin", "choice", "-0.05", {
        choices: wordsOf({ "-0.05": "-0.05", "0.05": "0.05" }),
      }),
    ],
  },
  sampled: {
    columns: ["Axis", "Scale"],
    fields: () => [
      plainField("range-scale:0", "Scale", "choice", "linear", {
        choices: wordsOf({ linear: "Linear", log: "Logarithmic" }),
      }),
      plainField("range-min:0", "Minimum", "number", -0.05),
      plainField("range-max:0", "Maximum", "number", 0.05),
    ],
  },
};
/** Combine the rows as `mode` in the answers, as `study/set` does. */
function combined(mode: string): void {
  const { sections } = pane("sweep");
  fieldOf("sweep", "sweep-mode").value = mode;
  const [axes] = sections.flatMap((each) => each.tables).filter((each) => each.id === "axes");
  axes.columns = COMBINED[mode].columns;
  axes.rows[0].fields = COMBINED[mode].fields();
  // Between the axes and the new axis stands the points' own section, or the sample's.
  const at = sections.findIndex((each) => each.title === "Points from a CSV");
  const seed = { ...actionOf("sweep", "sweep"), id: "new-seed", label: "New seed", primary: false };
  const sample = {
    ...sections[at],
    title: "Sample",
    fields: [plainField("sample-count", "Points", "number", 8), plainField("sample-seed", "Seed", "number", 1)],
    actions: [seed],
    folds: false,
    folded: false,
  };
  sections.splice(at, 1, ...(mode === "sampled" ? [sample] : []));
}
/** Give *Points* a row a value of the one axis. */
function planned(values: string[]): void {
  const points = scene("points");
  const [line] = points.rows;
  points.rows = values.map((value, index) => line.with(0, String(index + 1)).with(1, value));
  points.keys = values.map((_, index) => String(index));
}
const pointsDrawn = (count: number) => eventually(() => rowsOf(viewsOf("sweep")[0]).length).toBe(count);
/** Choose `value` in a choice of Sweep's form. */
async function choose(path: string, value: string): Promise<void> {
  await openChoice(path, "sweep");
  await pressed(`[role='option'][data-key='${value}']`);
  await eventually(() => all("[role='option']").length).toBe(0);
}

test("test_ver123_m_each_way_of_combining_rows_shows_them_and_draws_points", async () => {
  const drawnBy: Record<string, string[]> = {
    every: ["-0.05", "0.05"],
    sampled: ["-0.04", "-0.03", "-0.02", "-0.01", "0.01", "0.02", "0.03", "0.04"],
  };
  const start = structuredClone(pane("sweep"));
  answering("study/set", ({ value }) => {
    pane("sweep").sections = structuredClone(start.sections);
    combined(value as string);
    planned(drawnBy[value as string]);
  });
  await select("sweep");
  // As the project's own sweep combines them: its values step together.
  const fields = (): (string | undefined)[] =>
    all(form("sweep", "[data-row='axis-0'] [data-field]")).map((each) => each.dataset.field);
  await eventually(fields).toEqual(["axis:0"]);
  await pointsDrawn(2);
  for (const mode of ["every", "sampled"]) {
    await choose("sweep-mode", mode);
    await eventually(fields).toEqual(COMBINED[mode].fields().map((each) => each.id));
    await pointsDrawn(drawnBy[mode].length);
  }
  await found(`${action("sweep", "new-seed")}:not([disabled])`);
  expect(sent()).toEqual([
    ["study:sweep", "sweep-mode", "every"],
    ["study:sweep", "sweep-mode", "sampled"],
  ]);
  expect(all(".np-ViewRefusal:not([hidden])")).toHaveLength(0);
  expect(page.errors).toEqual([]);
});

test("test_ver123_m_an_axis_of_eight_values_stands_whole_in_its_box_and_enter_sends_it_on_one_line", async () => {
  const eight = "-0.2, -0.15, -0.1, -0.05, 0.05, 0.1, 0.15, 0.2";
  answering("study/set", ({ value }) => Object.assign(fieldOf("sweep", "axis:0"), { value }));
  await select("sweep");
  const low = (await listBox("axis:0")).getBoundingClientRect().height;
  await userEvent.fill(await listBox("axis:0"), eight);
  await userEvent.keyboard("{Enter}");
  await eventually(sent).toEqual([["study:sweep", "axis:0", eight]]);
  await page.quiet();
  const box = await listBox("axis:0");
  // VER-142 (l): shown with the minus of the workbench's numbers, and sent above with the one a keyboard has. The box
  // takes the value read again a draw after the form, which may come after the page is quiet.
  await eventually(() => box.value).toBe(eight.replaceAll("-", "\u2212"));
  expect(box.getBoundingClientRect().height).toBeGreaterThan(1.5 * low);
  expect(box.scrollWidth).toBeLessThanOrEqual(box.clientWidth);
  expect(box.scrollHeight).toBeLessThanOrEqual(box.clientHeight);
  // The unit and the row's remove button stay in the pane beside it.
  const edge = first(form("sweep", "[data-table='axes']")).getBoundingClientRect().right;
  for (const part of ["[data-field='axis:0'] .np-Unit", "button[data-action='remove-axis:0']"])
    expect(first(form("sweep", part)).getBoundingClientRect().right).toBeLessThanOrEqual(edge);
  // The name, its symbol and the button stand on one line over the box.
  const [name, symbol, remove] = [".np-TableLabel", "[data-info]", "button[data-action='remove-axis:0']"].map((part) =>
    first(form("sweep", `[data-row='axis-0'] ${part}`)).getBoundingClientRect(),
  );
  const middle = (each: DOMRect): number => (each.top + each.bottom) / 2;
  expect(Math.abs(middle(symbol) - middle(name))).toBeLessThanOrEqual(4);
  expect(symbol.left - name.right).toBeLessThanOrEqual(8);
  expect(remove.bottom).toBeLessThanOrEqual(box.getBoundingClientRect().top + 1);
});

test("test_ver124_r_points_and_the_form_waiting_for_the_plan_fill_once_its_topic_is_named", async () => {
  // Heard by neither, the topic would leave the table and Run sweep waiting for good.
  combined("sampled");
  const points = scene("points");
  const builds = points.columns.indexOf("Builds");
  const filled = structuredClone({ rows: points.rows, notes: points.notes });
  const lines = structuredClone(noteOf("sweep", "plan").lines);
  const checking = "The points are being checked.";
  points.rows = points.rows.map((line) => (line as string[]).with(builds, "not known yet"));
  points.notes = [`${checking} What each builds is not known yet.`];
  noteOf("sweep", "plan").lines = [checking];
  actionOf("sweep", "sweep").held = checking;
  await select("sweep");
  const [view] = viewsOf("sweep");
  const built = (): string[] => rowsOf(view).map((each) => each.cells[builds]);
  await eventually(built).toEqual(["not known yet", "not known yet"]);
  await found(`${action("sweep", "sweep")}[disabled]`);
  // A seed being typed as the plan comes stays as it is typed.
  const seed = await input("sweep", "sample-seed");
  await userEvent.fill(seed, "12");
  Object.assign(points, filled);
  noteOf("sweep", "plan").lines = lines;
  actionOf("sweep", "sweep").held = null;
  page.changed("study:plan");
  await eventually(built).toEqual(filled.rows.map((line) => line[builds]));
  await found(`${action("sweep", "sweep")}:not([disabled])`);
  expect((await input("sweep", "sample-seed")).value).toBe("12");
  expect(document.activeElement).toBe(await input("sweep", "sample-seed"));
  expect(sent()).toEqual([]);
  expect(page.errors).toEqual([]);
});

test("test_ver123_m_symmetric_steps_set_by_their_boxes_list_their_values_and_ctrl_z_undoes_them", {
  tags: ["ci"],
}, async () => {
  combined("every");
  const steps: Record<string, string[]> = {
    "0.05, 1": ["-0.05", "0.05"],
    "0.15, 1": ["-0.15", "0.15"],
    "0.15, 3": ["-0.15", "-0.1", "-0.05", "0.05", "0.1", "0.15"],
  };
  const axis = (): Line => table("sweep", "axes")[0];
  const recipe = (max: number, count: number): void => {
    const [form_, , origin] = COMBINED.every.fields();
    const values = steps[`${max}, ${count}`];
    axis().fields = [
      { ...form_, value: "symmetric" },
      plainField("axis-max:0", "Largest", "number", max),
      plainField("axis-count:0", "Count each side", "number", count),
      plainField("axis-zero:0", "With 0", "toggle", false),
      {
        ...origin,
        value: values[values.length / 2],
        choices: wordsOf(Object.fromEntries(values.map((v) => [v, v]))),
      },
    ];
    axis().lines = [`Values: ${values.join(", ")}`];
    planned(values);
  };
  const label = `Change of study ${NAME}`;
  const steppedBack: [Line, TableScene][] = [];
  answering("study/set", ({ field: path, value }) => {
    steppedBack.push(structuredClone([axis(), scene("points")]));
    const held = (id: string): number => fieldOf("sweep", id).value as number;
    if (path === "axis-form:0") recipe(0.05, 1);
    else if (path === "axis-max:0") recipe(Number(value), held("axis-count:0"));
    else recipe(held("axis-max:0"), Number(value));
    history(label);
  });
  answering("frame/undo", () => {
    const [line, points] = steppedBack.pop() as [Line, TableScene];
    table("sweep", "axes")[0] = line;
    Object.assign(scene("points"), points);
    history(steppedBack.length > 0 ? label : null);
    return { label, item: ITEM, path: null, tool: null, values: null };
  });
  await select("sweep");
  await choose("axis-form:0", "symmetric");
  await found(field("sweep", "axis-max:0"));
  await page.quiet();
  for (const [name, text] of [
    ["max", "0.15"],
    ["count", "3"],
  ]) {
    await userEvent.fill(await input("sweep", `axis-${name}:0`), text);
    await userEvent.keyboard("{Enter}");
    await eventually(() => String(fieldOf("sweep", `axis-${name}:0`).value)).toBe(text);
    await page.quiet();
  }
  const said = (): (string | null)[] =>
    all(form("sweep", "[data-row='axis-0'] .np-TableLine")).map((each) => each.textContent);
  await eventually(said).toEqual(["Values: -0.15, -0.1, -0.05, 0.05, 0.1, 0.15"]);
  await pointsDrawn(6);
  expect(sent()).toEqual([
    ["study:sweep", "axis-form:0", "symmetric"],
    ["study:sweep", "axis-max:0", "0.15"],
    ["study:sweep", "axis-count:0", "3"],
  ]);
  (document.activeElement as HTMLElement | null)?.blur();
  for (const [lines, points] of [
    [["Values: -0.15, 0.15"], 2],
    [["Values: -0.05, 0.05"], 2],
    [[], 2],
  ] as [string[], number][]) {
    await eventually(() => (page.state().history as { undo: string | null }).undo).not.toBeNull();
    await userEvent.keyboard("{Control>}z{/Control}");
    await eventually(said).toEqual(lines);
    await page.quiet();
    await pointsDrawn(points);
  }
  await found(field("sweep", "axis:0"));
  expect(written("frame/undo")).toHaveLength(3);
});

test("test_ver123_m_sweeps_names_stand_above_their_boxes_until_the_pane_is_dragged_wide", async () => {
  // Beside its box a long name broke inside a word at the usual window's pane.
  combined("every");
  await select("sweep");
  await found(field("sweep", "axis-form:0"));
  await page.quiet();
  const host = await found(form("sweep", ".np-Form"));
  const above = (): boolean[] => {
    const over = (name: string, box: string, within: string): boolean =>
      first(name, first(within, host)).getBoundingClientRect().bottom <=
      first(box, first(within, host)).getBoundingClientRect().top + 1;
    return [
      over(".np-Label", ".np-SelectButton", "[data-field='sweep-mode'] .np-FieldHead"),
      over(".np-TableLabel", ".np-SelectButton", "[data-row='axis-0']"),
      over(".np-TableKey", ".np-FieldControl", "[data-row='axis-0'] .np-TablePart"),
    ];
  };
  await eventually(above).toEqual([true, true, true]);
  await eventually(() => host.scrollWidth <= host.clientWidth).toBe(true);
  onTestFinished(() => {
    host.style.width = "";
  });
  host.style.width = "480px";
  await eventually(above).toEqual([false, false, false]);
});

/** How long an explanation's box waits before it opens or shuts under a pointer, as `Info.tsx` sets it. */
const HOVER_MS = 200;
test("test_ver123_m_an_explanation_opens_by_its_symbol_describes_its_control_and_shuts_on_escape", async () => {
  await select("sweep");
  const mode = field("sweep", "sweep-mode");
  const symbol = (): HTMLElement => first(`${mode} [data-info] > button`);
  const box = (): HTMLElement => first(`${mode} .np-InfoBox`);
  const stands = (shown: boolean) => eventually(() => box().matches(":popover-open")).toBe(shown);
  const onSymbol = () => eventually(() => document.activeElement === symbol()).toBe(true);
  const { help } = fieldOf("sweep", "sweep-mode") as Field & { help: string };
  await eventually(() => box().textContent).toContain(help);
  await stands(false);
  await eventually(() => commands.named("button", "About Sweep type")).toBe(1);
  await eventually(() =>
    first(`${mode} button.np-SelectButton`).getAttribute("aria-describedby")?.split(" ").includes(box().id),
  ).toBe(true);
  await focused(symbol);
  await stands(true);
  // The first of its glossary's terms is the next stop, and leaves the box open.
  await userEvent.keyboard("{Tab}");
  await eventually(() => document.activeElement === first("[data-term]", box())).toBe(true);
  await stands(true);
  await userEvent.keyboard("{Escape}");
  await stands(false);
  await onSymbol();
  symbol().blur();
  // The box's delay is run past at once, the pointer's move once the page has heard it.
  vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
  onTestFinished(() => void vi.useRealTimers());
  const hover = async (over: () => HTMLElement): Promise<void> => {
    await commands.mouse([{ do: "move", ...(await aim(over)) }]);
    await eventually(() => over().matches(":hover")).toBe(true);
    vi.advanceTimersByTime(2 * HOVER_MS);
  };
  await hover(symbol);
  await stands(true);
  await hover(box);
  await stands(true);
  // A press on its text takes the focus from the symbol, and the box stays to be read.
  await press(symbol);
  await onSymbol();
  const { x, y } = await still(() => box().getBoundingClientRect());
  await commands.mouse([{ do: "click", x: x + 4, y: y + 4 }]);
  await eventually(() => document.activeElement === symbol()).toBe(false);
  vi.advanceTimersByTime(2 * HOVER_MS);
  await stands(true);
  await userEvent.keyboard("{Escape}");
  await stands(false);
  (document.activeElement as HTMLElement | null)?.blur();
  await commands.mouse([{ do: "move", x: 2, y: 2 }]);
  await eventually(() => symbol().matches(":hover")).toBe(false);
  vi.advanceTimersByTime(2 * HOVER_MS);
  await stands(false);
  vi.useRealTimers();
  // The glossary opened from its term gives the focus back to the symbol, not to the page.
  await focused(symbol);
  await stands(true);
  await userEvent.keyboard("{Tab}");
  await eventually(() => document.activeElement === first("[data-term]", box())).toBe(true);
  await userEvent.keyboard("{Enter}");
  await dialogFocused();
  await stands(false);
  await userEvent.keyboard("{Escape}");
  await eventually(() => all("[role='dialog']").length).toBe(0);
  await onSymbol();
  expect(all(form("sweep", ".np-Help"))).toHaveLength(0);
  expect(page.errors).toEqual([]);
});

// -- (h) Runs -----------------------------------------------------------------------------------------------------

test("test_ver108_h_runs_stands_right_of_convergence_and_rungs_under_it_each_value_the_records", async () => {
  await select("runs");
  for (const view of [PLOT, RUNS, RUNGS]) await drawn(view);
  const { keys, rows } = scene("runs");
  // The sweep stands after the runs, shut: one row, however many points it has.
  expect(keys?.map((each) => each?.split(":")[0])).toEqual(["record", "sweep"]);
  // The sweep's counts stand over the columns it leaves empty.
  await eventually(() => rowsOf(RUNS).map((each) => [each.key, ...each.cells])).toEqual(
    keys?.map((key, at) => [key, ...rows[at].filter((cell) => cell !== "")]),
  );
  await eventually(() => rowsOf(RUNGS).map((each) => each.cells)).toEqual(scene("rungs").rows);
  const samples = scene<PlotScene>("convergence").table.rows;
  await eventually(async () => (await plotRows()).length).toBe(samples.length);
  const [plot, runs, rungs] = await still(() => [PLOT, RUNS, RUNGS].map((view) => panel(view).getBoundingClientRect()));
  expect(runs.left).toBeGreaterThanOrEqual(plot.right - 1);
  expect(rungs.top).toBeGreaterThanOrEqual(plot.bottom - 1);
  expect(Math.abs(rungs.left - plot.left)).toBeLessThanOrEqual(1);
});

const WIDEST_NAME = "Run 12, 2026-12-22T04:55:08+01:00";
/** An out-of-date run's cells after its name, each as wide as an ordinary run's gets. */
const WIDEST_RUN = ["solved, out of date", "\u2212100\u202fmV", "\u221212.34\u202fnA", "\u2212123.4\u202fnS"];
const SWEEP_NAME = "Sweep over bias and concentration, 2026-12-22T13:40:06+01:00";
const SLACK_PX = 12;

/** A font a tenth wider than the workbench's own, which a machine without that one falls back to. */
function wideFont(): void {
  const style = document.createElement("style");
  style.textContent = ':root { --font-ui: "DejaVu Sans", Verdana, sans-serif !important; }';
  document.head.append(style);
  onTestFinished(() => style.remove());
}
/** Make *Runs*' runs as wide as ordinary ones get, and its sweep too, or leave the sweep out. */
function widest(sweep: boolean): void {
  const runs = scene("runs");
  const column = runs.columns.indexOf("State");
  const at = (runs.keys ?? []).findIndex((each) => each?.startsWith("sweep:"));
  if (sweep) runs.rows[at].splice(0, 2, SWEEP_NAME, "13 solved, 1 failed, 1 waiting");
  else
    for (const part of ["rows", "keys", "tips", "values", "outdated", "levels", "opens"] as const)
      runs[part]?.splice(at, 1);
  for (const [k, key] of (runs.keys ?? []).entries()) {
    if (key?.startsWith("sweep:")) continue;
    runs.rows[k] = [WIDEST_NAME, ...WIDEST_RUN];
    if (runs.outdated) runs.outdated[k] = column;
  }
}
const body = (view: string): HTMLElement => first(".np-views-table-body", panel(view));
const more = (view: string): HTMLElement[] =>
  all(".np-views-table-more", panel(view)).filter((each) => each.checkVisibility());

test("test_a_shut_sweep_leaves_every_column_of_runs_in_its_area_at_1440_by_900", async () => {
  // Its counts in the State column, or its whole name, pushed the conductance out of sight.
  widest(true);
  wideFont();
  await select("runs");
  await drawn(RUNS);
  const sweep = "tbody tr[data-key^='sweep:']";
  await eventually(() => all(`${sweep} td`, panel(RUNS)).map((each) => each.textContent)).toEqual([
    "13 solved, 1 failed, 1 waiting",
  ]);
  await eventually(() => first(`${sweep} th`, panel(RUNS)).title).toBe(SWEEP_NAME);
  await eventually(() => {
    const cells = all('tbody tr[data-key^="record:"] > *', body(RUNS));
    const edge = body(RUNS).getBoundingClientRect().right + 1;
    return (
      cells.length > 0 &&
      body(RUNS).scrollWidth <= body(RUNS).clientWidth &&
      cells.every((cell) => cell.scrollWidth <= cell.clientWidth && cell.getBoundingClientRect().right <= edge)
    );
  }).toBe(true);
  await eventually(() => more(RUNS)).toEqual([]);
  // The name stands whole, on up to four lines, its time the last of them: two sweeps differ by it alone.
  const name = first(`${sweep} .np-views-opens-name`, body(RUNS));
  expect(name.scrollHeight).toBeLessThanOrEqual(name.clientHeight);
});

test("test_a_run_reads_whole_at_1440_by_900_its_rungs_numbered_over_the_plot_and_columns_reached", async () => {
  // A column cut at the area's edge hides the conductance, and a point over a rung's number both.
  widest(false);
  wideFont();
  await select("runs");
  for (const view of [PLOT, RUNS, RUNGS]) await drawn(view);
  // The least width that cuts no cell: a table with a name to break takes its area's whole width.
  const least = (table: HTMLElement): number => {
    table.style.width = "min-content";
    const { width } = table.getBoundingClientRect();
    table.style.width = "";
    return width;
  };
  await eventually(() => least(first("table", body(RUNS))) + SLACK_PX <= body(RUNS).clientWidth).toBe(true);
  // The name stands on two lines at most, broken after the T of its date and time alone.
  const [date, time] = all(".np-views-time > span", body(RUNS));
  expect([date.textContent, time.textContent]).toEqual(["2026-12-22T", "04:55:08+01:00"]);
  expect([date, time].map((each) => each.getClientRects().length)).toEqual([1, 1]);
  const name = first('tbody tr[data-key^="record:"] > th', body(RUNS));
  expect(name.textContent).toBe(WIDEST_NAME);
  const line =
    Number.parseFloat(getComputedStyle(name).lineHeight) || 1.5 * Number.parseFloat(getComputedStyle(name).fontSize);
  expect(name.getBoundingClientRect().height).toBeLessThan(2.6 * line);
  // The rungs' last update stands whole; the columns past it are named, one press away.
  const whole = (name: string): boolean => {
    const head = all("thead th", body(RUNGS)).find((each) => each.textContent === name);
    return (head?.getBoundingClientRect().right ?? Number.NaN) <= body(RUNGS).getBoundingClientRect().right + 1;
  };
  await eventually(() => whole("Last update")).toBe(true);
  await eventually(() => more(RUNGS).map((each) => each.textContent)).toEqual(["More columns: Least damping, Forced"]);
  await eventually(() => more(RUNS)).toEqual([]);
  await focused(() => {
    const [button] = more(RUNGS);
    if (button === undefined) throw new Error("the rungs name no more columns");
    return button;
  });
  await userEvent.keyboard("{Enter}");
  await eventually(() => whole("Forced")).toBe(true);
  await eventually(() => more(RUNGS)).toEqual([]);
  await eventually(() => document.activeElement === body(RUNGS)).toBe(true);

  const plot = (): DOMRect => first(".nsewdrag", panel(PLOT)).getBoundingClientRect();
  // The plot draws again as its area takes its size: the panel and the numbers over it are read of one draw at rest.
  const [{ left, top, right, bottom }, labels] = await still(
    () =>
      [
        plot(),
        all(".annotation-text", panel(PLOT)).map((each) => ({
          text: each.textContent ?? "",
          box: each.getBoundingClientRect(),
        })),
      ] as const,
  );
  expect(bottom - top).toBeGreaterThanOrEqual(200);
  // The numbers' row says what they number, at its left end.
  const [head, ...others] = labels.filter((each) => each.text === "Rung");
  expect(others).toEqual([]);
  expect(head.box.right).toBeLessThanOrEqual(left);
  const numbers = labels.filter((each) => each.text !== "Rung");
  expect(numbers.length).toBeGreaterThan(5);
  expect(numbers.every((each) => /^\d+$/.test(each.text))).toBe(true);
  expect(head.box.right).toBeLessThan(numbers[0].box.left);
  for (const [at, { box }] of numbers.entries()) {
    expect(box.bottom).toBeLessThanOrEqual(top + 1);
    expect(box.left).toBeGreaterThanOrEqual(left - 8);
    expect(box.right).toBeLessThanOrEqual(right + 8);
    if (at > 0) expect(numbers[at - 1].box.right).toBeLessThan(box.left);
  }

  // The bottom panel takes its height from both areas by their shares: neither is crushed.
  await page.execute("app:toggle-bottom");
  await eventually(() => {
    const foot = body(RUNGS).getBoundingClientRect().bottom + 1;
    const shown = all("tbody tr", body(RUNGS)).filter((each) => each.getBoundingClientRect().bottom <= foot);
    return shown.length >= 4 && plot().height >= 145;
  }).toBe(true);
  await page.execute("app:toggle-bottom");
  await eventually(() => Math.abs(plot().height - (bottom - top))).toBeLessThanOrEqual(2);
});

// -- What a check refuses, and what went out of date ----------------------------------------------------------------

const FOOT = `${PROPERTIES} .np-Footer`;
const THICKNESS = "geometry.membrane.thickness_nm";
const THIN = "Membrane thickness is \u22125\u202fnm. It must be > 0\u202fnm.";
const TO_THICKNESS = { label: "Go to Membrane thickness", args: { item: `continuum/${NAME}`, path: THICKNESS } };

test("test_run_study_is_held_while_the_study_is_refused_and_its_link_shows_the_value", async () => {
  blocked("runs", THIN, TO_THICKNESS);
  actionOf("runs", "run").held = "Correct Membrane thickness first.";
  await select("runs");
  await eventually(() => all(FOOT)[0]?.textContent).toContain("Membrane thickness is");
  await eventually(() => first<HTMLButtonElement>(action("runs", "run")).disabled).toBe(true);
  await button("Go to Membrane thickness", FOOT);
  const box = `${PROPERTIES} [data-field='${THICKNESS}'] input`;
  await eventually(() => document.activeElement === first(box)).toBe(true);
});

test("test_a_studys_own_refused_value_is_reached_by_its_link_changed_undone_and_reset", { tags: ["ci"] }, async () => {
  // The link led to a table that stayed empty while the study formed no case.
  const said = "Bias: 'wide': 'wide' is not a variable of the case. The case defines none.";
  const label = `Bias of study ${NAME}`;
  const refuse = (): void => {
    for (const tool of ["setup", "runs"] as const)
      blocked(tool, said, { label: "Go to Bias", args: { item: ITEM, path: BIAS, tool: "study:setup" } });
    biasSet("wide");
    Object.assign(fieldOf("setup", BIAS), { kind: "text", refusal: said });
  };
  const accept = (value: number | null): void => {
    for (const tool of ["setup", "runs"] as const) unblocked(tool);
    biasSet(value);
    Object.assign(fieldOf("setup", BIAS), { kind: "number" });
  };
  refuse();
  answering("study/set", ({ value, reset }) => {
    accept(reset === true ? null : Number(value));
    history(label);
  });
  undoing(refuse, label);
  await select("runs");
  await button("Go to Bias", FOOT);
  await eventually(() => document.activeElement?.closest<HTMLElement>("[data-field]")?.dataset.field).toBe(BIAS);
  await eventually(async () => (await input("setup", BIAS)).value).toBe("wide");
  await eventually(() => all(action("setup", "to-field")).length).toBe(1);
  await eventually(() => first(`${field("setup", BIAS)} .np-Refusal`).textContent).toContain("wide");
  await userEvent.fill(await input("setup", BIAS), String(TYPED_BIAS_V));
  await userEvent.keyboard("{Enter}");
  await eventually(sent).toEqual([["study:setup", BIAS, String(TYPED_BIAS_V)]]);
  await eventually(() => all(action("setup", "to-field")).length).toBe(0);
  await eventually(() => (page.state().history as { undo: string | null }).undo).toBe(label);
  // The keys are left to a box typed in, whose own undo they would be: the box is left first.
  await page.quiet();
  (document.activeElement as HTMLElement | null)?.blur();
  await userEvent.keyboard("{Control>}z{/Control}");
  await eventually(async () => (await input("setup", BIAS)).value).toBe("wide");
  await eventually(() => all(action("setup", "to-field")).length).toBe(1);
  await button("Reset Bias", form("setup"));
  await eventually(() => all(action("setup", "to-field")).length).toBe(0);
  expect(sent().at(-1)).toEqual(["study:setup", BIAS, "reset"]);
  await page.quiet();
});

test("test_a_run_goes_out_of_date_as_its_model_changes_and_clears_as_it_is_set_back_with_no_reload", async () => {
  await select("runs");
  await drawn(RUNS);
  const states = page.answers["study/states"] as Record<string, Record<string, Record<string, string>>>;
  const kept = { ...states[ITEM]["study:runs"] };
  const said = `Continuum model ${NAME}: Reservoir radius was 30\u202fnm, now 32\u202fnm`;
  const solved = (): string | undefined => rowsOf(RUNS)[0]?.cells[1];
  await eventually(solved).toBe("solved");
  const stale = (of: boolean): void => {
    states[ITEM]["study:runs"] = of ? { state: "stale", word: "out of date", tip: said } : { ...kept };
    const { rows, outdated } = scene("runs");
    rows[0][1] = of ? "solved, out of date" : "solved";
    if (outdated) outdated[0] = of ? 1 : null;
    page.changed("study:stale", "continuum:model");
  };
  stale(true);
  await eventually(() => first(row("runs")).textContent).toContain("out of date");
  await eventually(() => all(`${row("runs")}[data-state='stale']`)).toHaveLength(1);
  await eventually(solved).toBe("solved, out of date");
  stale(false);
  await eventually(solved).toBe("solved");
  await eventually(() => first(row("runs")).textContent).not.toContain("out of date");
});

test("test_overviews_case_and_form_follow_a_model_changed_while_they_are_open", async () => {
  // A case left as it was when its page opened shows a value the study no longer holds.
  await select("overview");
  const [view] = viewsOf("overview");
  await drawn(view);
  const cells = (name: string): string | undefined =>
    rowsOf(view)
      .find((each) => each.head.endsWith(name))
      ?.cells.join(" ");
  const { rows, groups } = scene("case");
  const radius = rows.findIndex((each) => each[0] === "geometry.reservoir.radius_nm");
  const tell = (): void => page.changed("continuum:model", "frame:project", "frame:problems");
  rows[radius][1] = "32\u202fnm";
  tell();
  await eventually(() => cells("reservoir.radius_nm")).toContain("32\u202fnm");
  rows.splice(radius, 0, [THICKNESS, "\u22125\u202fnm", `continuum ${NAME}`]);
  groups?.splice(radius, 0, "geometry");
  blocked("overview", THIN, TO_THICKNESS);
  const [study] = (page.answers["frame/project"] as { items: Record<string, { refused: boolean }[]> }).items.study;
  study.refused = true;
  page.answers["frame/problems"] = [
    {
      item: ITEM,
      path: THICKNESS,
      message: `${THICKNESS} is -5.0. It must be > 0 nm.`,
      suite: "continuum",
      label: "Membrane thickness",
      target: `continuum/${NAME}`,
      tool: null,
    },
  ];
  tell();
  await eventually(() => all(FOOT)[0]?.textContent).toContain("\u22125\u202fnm");
  await eventually(() => cells("membrane.thickness_nm")).toContain("\u22125\u202fnm");
  await eventually(() => all(`[data-item='${ITEM}'] .np-Refused`).length).toBe(1);
  await eventually(() => commands.named("button", "1 problem")).toBe(1);
  rows.splice(radius, 1);
  groups?.splice(radius, 1);
  rows[radius][1] = "30\u202fnm";
  tell();
  await eventually(() => cells("reservoir.radius_nm")).toContain("30\u202fnm");
});

// -- (j), (k) a second run ----------------------------------------------------------------------------------------

const NEWER = "record:1a3347ad17b9";
const ENTRY = 3;
/** The project's run that was recorded, which the second one makes the older. */
let older = "";

/** What a run's or a point's pick shows: its rungs, its plot and what the form says of it. */
interface Picks {
  rungs: TableScene;
  convergence: PlotScene;
}
/** Answer a pick by its key: *Runs* marks it, and the rungs, the plot and the form are that run's. */
function picking(of: Record<string, Picks>): (key: string) => void {
  const pick = (key: string): void => {
    const runs = scene("runs");
    runs.picked = [key];
    page.answers[`study/rungs?study=${NAME}`] = of[key].rungs;
    page.answers[`study/convergence?study=${NAME}`] = of[key].convergence;
    const at = (runs.keys ?? []).indexOf(key);
    Object.assign(noteOf("runs", "picked"), {
      title: runs.rows[at][0],
      lines: ["State: solved.", `Identifier: ${key.split(":")[1]}.`],
    });
    const shows = actionOf("runs", "show-result");
    shows.args = { run: `runs/${NAME}/${key.split(":")[1]}` };
  };
  answering<{ key: string }>(
    "study/pick",
    ({ key }) => {
      pick(key);
      return key;
    },
    ["study:study"],
  );
  return pick;
}
/** Another solve's rungs and plot: this one's less its last rung and sample. */
function another({ rungs, convergence }: Picks): Picks {
  const others = structuredClone({ rungs, convergence });
  others.rungs.rows.pop();
  others.rungs.notes.pop();
  others.convergence.table.rows.pop();
  return others;
}
const shownNow = (): Picks => ({ rungs: scene("rungs"), convergence: scene<PlotScene>("convergence") });

/** A second run of the study, ended through the queue's entry 3 and picked, as the newest is. */
function secondRun(): Record<string, Picks> {
  const runs = scene("runs");
  older = runs.keys?.[0] ?? "";
  for (const part of ["rows", "keys", "tips", "values", "outdated", "levels", "opens"] as const) {
    const held = runs[part] as unknown[] | null | undefined;
    held?.unshift(structuredClone(held[0]));
  }
  runs.rows[0] = ["Run 2, 2026-12-23T07:01:44+01:00", "solved", "100\u202fmV", "3.42\u202fnA", "34.2\u202fnS"];
  if (runs.keys) runs.keys[0] = NEWER;
  const of = { [older]: shownNow(), [NEWER]: another(shownNow()) };
  const pick = picking(of);
  pick(NEWER);
  const queue = page.answers["frame/queue"] as { entries: Record<string, unknown>[]; status: string };
  queue.entries.push({
    ...queue.entries[0],
    number: ENTRY,
    label: `${NAME} run 2`,
    status: "done",
    study: NAME,
    item: ITEM,
    tool: "study:runs",
    result: `runs/${NAME}/${NEWER.split(":")[1]}`,
  });
  queue.status = "Queue: 3 done";
  // A line of the queue picks its own run, as Study is shown for it.
  answering<{ entry?: number }>(
    "study/shown",
    ({ entry }) => {
      if (entry === ENTRY) pick(NEWER);
    },
    ["study:study"],
  );
  page.changed("study:study", "frame:queue");
  return of;
}

test("test_ver108_j_a_runs_line_in_the_queue_shows_study_selects_runs_and_marks_its_row", async () => {
  secondRun();
  // Another run is picked before the line is pressed.
  scene("runs").picked = [older];
  await page.execute("app:suite-physics");
  await eventually(() => place().suite).toBe("physics");
  await page.execute("app:show-queue");
  const link = `[data-entry='${ENTRY}'] .np-Link`;
  const line = await still(() => first(link).textContent);
  await pressed(link);
  await eventually(place).toEqual({ suite: "study", item: ITEM, tool: "study:runs" });
  await eventually(selectedRows).toEqual([`${ITEM}#study:runs`]);
  await drawn(RUNS);
  await eventually(picked).toEqual([NEWER]);
  expect(written("study/shown").filter((each) => each.entry !== undefined)).toEqual([
    { root: "/project", item: ITEM, tool: "study:runs", entry: ENTRY },
  ]);
  const marked = rowsOf(RUNS)
    .find((each) => each.picked)
    ?.cells[0].split(",")[0];
  expect(line).toBe(`${marked} of ${NAME}`);
});

test("test_ver112_l_result_on_a_queue_line_and_show_result_in_runs_show_that_run_in_analysis", {
  tags: ["ci"],
}, async () => {
  // A button that showed Analysis alone would leave the shown run following the newest, which the run just solved is:
  // the second run shown is the older one, so that only its folder passes.
  secondRun();
  page.answers["write/analysis/show"] = { select: "analysis/data:shown", tool: "analysis:data" };
  const shows = (): unknown[] => written("analysis/show");
  await page.execute("app:show-queue");
  await pressed(`[data-entry='${ENTRY}'] button[data-result='${ENTRY}']`);
  await eventually(() => place().item).toBe("analysis/data:shown");
  await eventually(() => place().suite).toBe("analysis");
  const [newer, first] = [NEWER, older].map((key) => `runs/${NAME}/${key.split(":")[1]}`);
  expect(shows()).toEqual([{ root: "/project", run: newer }]);
  await page.execute("app:suite-study");
  await select("runs");
  await drawn(RUNS);
  await page.quiet();
  await pressed(() => runsRow(older));
  await eventually(() => all(form("runs", "[data-note='picked']"))[0]?.textContent).toContain(older.split(":")[1]);
  await pressed(action("runs", "show-result"));
  await eventually(() => place().suite).toBe("analysis");
  await eventually(shows).toEqual([
    { root: "/project", run: newer },
    { root: "/project", run: first },
  ]);
  await page.quiet();
});

test("test_ver108_k_the_older_record_picked_by_enter_draws_its_convergence_and_rungs", async () => {
  const of = secondRun();
  await select("runs");
  for (const view of [PLOT, RUNS, RUNGS]) await drawn(view);
  await eventually(() => rowsOf(RUNGS).length).toBe(of[NEWER].rungs.rows.length);
  await eventually(picked).toEqual([NEWER]);
  await page.quiet();
  await focused(() => runsRow(older));
  await userEvent.keyboard("{Enter}");
  await eventually(picked).toEqual([older]);
  expect(written("study/pick")).toEqual([{ root: "/project", study: NAME, key: older }]);
  await eventually(() => rowsOf(RUNGS).map((each) => each.cells)).toEqual(of[older].rungs.rows);
  await eventually(async () => (await plotRows()).length).toBe(of[older].convergence.table.rows.length);
  // The newest run's rungs differ, so that a plot left on it cannot pass for the older one's.
  expect(of[older].rungs.rows).not.toEqual(of[NEWER].rungs.rows);
});

// -- The sweeps, the manifest and the differences -----------------------------------------------------------------

const sweepKey = (): string => scene("runs").keys?.find((each) => each?.startsWith("sweep:")) ?? "";

test("test_ver121_i_a_sweeps_row_opens_by_keys_a_point_draws_its_convergence_and_the_filter_keeps_it", async () => {
  // A sweep's points listed with no way to them by the keys, or a point that drew the newest run's convergence, would
  // show another solve as this one's.
  const sweep = sweepKey();
  const newest = scene("runs").keys?.[0] ?? "";
  const points = [0, 1].map((each) => `point:${sweep.split(":")[1]}:${each}`);
  const of = { [newest]: shownNow(), [points[0]]: another(shownNow()), [points[1]]: shownNow() };
  picking(of);
  answering<{ open: boolean }>("study/fold", () => {
    const runs = scene("runs");
    const at = runs.keys?.indexOf(sweep) ?? 0;
    if (runs.opens) runs.opens[at] = true;
    const cells = [
      ["Point 1 of 2", "solved", "\u221250\u202fmV", "\u22121.709\u202fnA", "34.18\u202fnS"],
      ["Point 2 of 2", "solved", "50\u202fmV", "1.712\u202fnA", "34.23\u202fnS"],
    ];
    for (const [k, key] of points.entries()) {
      runs.rows.push(cells[k]);
      runs.keys?.push(key);
      runs.tips?.push(null);
      runs.values?.push([null, null, null, null, null]);
      runs.outdated?.push(null);
      runs.levels?.push(1);
      runs.opens?.push(null);
    }
  }, ["study:study"]);
  await select("runs");
  for (const view of [PLOT, RUNS, RUNGS]) await drawn(view);
  await page.quiet();
  const folded = (): Promise<HTMLElement> => runsRow(sweep);
  await eventually(async () => all("td", await folded()).map((each) => each.textContent)).toEqual(["2 solved"]);
  const focusedKey = (): string | undefined => (document.activeElement as HTMLElement | null)?.dataset.key;
  await focused(() => runsRow(newest));
  await userEvent.keyboard("{ArrowDown}");
  await eventually(focusedKey).toBe(sweep);
  await userEvent.keyboard("{ArrowRight}");
  await eventually(async () => all("button", await folded())[0]?.ariaExpanded).toBe("true");
  expect(written("study/fold")).toEqual([{ root: "/project", study: NAME, key: sweep, open: true }]);
  await eventually(() =>
    rowsOf(RUNS)
      .slice(2)
      .map((each) => [each.key, ...each.cells.slice(1, 3)]),
  ).toEqual([
    [points[0], "solved", "\u221250\u202fmV"],
    [points[1], "solved", "50\u202fmV"],
  ]);
  await eventually(focusedKey).toBe(sweep);
  await userEvent.keyboard("{ArrowDown}");
  await eventually(focusedKey).toBe(points[0]);
  await userEvent.keyboard("{Enter}");
  await eventually(picked).toEqual([points[0]]);
  await eventually(() => rowsOf(RUNGS).map((each) => each.cells)).toEqual(of[points[0]].rungs.rows);
  await eventually(async () => (await plotRows()).length).toBe(of[points[0]].convergence.table.rows.length);
  // The filter keeps the rows that hold its word, and the sweep's row over them.
  await userEvent.fill(await found("[data-filter]", panel(RUNS)), "\u221250");
  const visible = async (key: string): Promise<boolean> => (await runsRow(key)).checkVisibility();
  await eventually(() => visible(points[1])).toBe(false);
  await eventually(() => Promise.all([newest, points[0], sweep].map(visible))).toEqual([false, true, true]);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

const label = (tab: HTMLElement): string => all(".lm-TabBar-tabLabel", tab)[0]?.textContent ?? "";
/** The titles of the tabs of the area that holds the tab `title`, and the one in front. */
function tabsBeside(title: string): { titles: string[]; front: string[] } {
  const bar = all(".lm-DockPanel-tabBar").find((each) =>
    all(".lm-TabBar-tab", each).some((tab) => label(tab) === title),
  );
  const tabs = bar === undefined ? [] : all(".lm-TabBar-tab", bar);
  return { titles: tabs.map(label), front: tabs.filter((each) => each.matches(".lm-mod-current")).map(label) };
}

test("test_ver121_j_manifest_and_differences_stand_behind_convergence_and_diff_two_runs_shows_them", async () => {
  // A tab opened in front of the plot, or a command that opened a second view, hides the solve.
  await page.execute("workspace:reset-layout", { asked: true });
  await select("runs");
  await drawn(PLOT);
  await drawn(RUNS);
  await page.quiet();
  const { titles, front } = await still(() => tabsBeside("Convergence"));
  const start = titles.indexOf("Convergence");
  expect(titles.slice(start, start + 3)).toEqual(["Convergence", "Manifest", "Differences"]);
  expect(front).toEqual(["Convergence"]);
  await pressed(() => {
    const tab = all(".lm-TabBar-tab").find((each) => label(each) === "Manifest");
    if (tab === undefined) throw new Error("no tab is titled Manifest");
    return tab;
  });
  await drawn(MANIFEST);
  await userEvent.fill(await found("[data-filter]", panel(MANIFEST)), "Solver linear.solver");
  const manifest = scene("manifest");
  const solver = manifest.rows.findIndex(
    (each, at) => each[0] === "linear.solver" && manifest.groups?.[at] === "Solver",
  );
  const shown = (): string[][] =>
    all<HTMLTableRowElement>("tbody tr:not(.np-views-group)", panel(MANIFEST))
      .filter((each) => each.checkVisibility())
      .map((each) => [...each.children].map((cell) => cell.textContent ?? ""));
  await eventually(shown).toEqual([manifest.rows[solver]]);

  const point = `point:${sweepKey().split(":")[1]}:0`;
  answering(
    "study/set",
    ({ value }) => {
      Object.assign(fieldOf("runs", "diff-with"), { value, resets: true });
      actionOf("runs", "diff").held = null;
      Object.assign(scene("differences"), {
        columns: ["Value", "Run 1", "Point 1 of 2"],
        rows: [
          [BIAS, "50\u202fmV", "\u221250\u202fmV"],
          ["geometry_and_mesh.boundary_layer.first_layer_thickness_nm", "0.01234567", "0.01234568"],
        ],
        groups: ["Case", "Manifest"],
        notes: [],
      });
    },
    ["study:study"],
  );
  const diff = action("runs", "diff");
  await eventually(() => first<HTMLButtonElement>(diff).disabled).toBe(true);
  await userEvent.fill(await input("runs", "diff-with"), "point 1 of 2");
  await pressed(`[role='option'][data-key='${point}']`);
  await found(`${diff}:not([disabled])`);
  expect(sent()).toEqual([["study:runs", "diff-with", point]]);
  await pressed(diff);
  await eventually(() => tabsBeside("Convergence").front).toEqual(["Differences"]);
  await drawn(DIFFERENCES);
  await eventually(() => {
    const each = rowsOf(DIFFERENCES).find((one) => one.head === BIAS);
    return [each?.group, ...(each?.cells.slice(1) ?? [])];
  }).toEqual(["Case", "50\u202fmV", "\u221250\u202fmV"]);
  // Both runs stand in sight, the longest path cut, at the author's usual 1440 px.
  await eventually(() => {
    const edge = body(DIFFERENCES).getBoundingClientRect().left + body(DIFFERENCES).clientWidth;
    return all("thead th", body(DIFFERENCES)).map((head) => head.getBoundingClientRect().right <= edge);
  }).toEqual([true, true, true]);
  // The tab was there, so none was added.
  await eventually(() => tabsBeside("Convergence").titles).toEqual(titles);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

/** Open the first view of each tool in a window of 320 px, whose one bar holds a tab for each. */
async function narrow(height: number): Promise<void> {
  await window_.viewport(320, height);
  await page.execute("workspace:reset-layout", { asked: true });
  for (const tool of ["overview", "setup", "sweep", "runs"] as const) {
    await select(tool);
    // In a frame of one column a pick folds the tree, which holds the next row.
    if (all(".np-TreeHead[aria-expanded='false']").length > 0) await page.execute("app:toggle-rail");
    await drawn(viewsOf(tool)[0]);
  }
}

test("test_ver121_j_differences_brought_forward_at_320_px_stands_whole_in_its_tab_bar", async () => {
  // Four tools' tabs do not fit in 320 px, and one past the edge was neither seen nor pressed.
  await narrow(900);
  await page.execute("study:show-differences", { study: NAME });
  await eventually(() => {
    const [tab] = all(".lm-DockPanel-tabBar .lm-TabBar-tab.lm-mod-current");
    const list = tab?.parentElement;
    if (tab === undefined || list === null || list === undefined) return null;
    const [at, bar] = [tab.getBoundingClientRect(), list.getBoundingClientRect()];
    return {
      title: label(tab),
      scrolls: list.scrollWidth > list.clientWidth,
      whole: at.left >= bar.left - 1 && at.right <= Math.min(bar.right, window.innerWidth) + 1,
    };
  }).toEqual({ title: "Differences", scrolls: true, whole: true });
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver121_j_a_tab_dragged_in_a_bar_scrolled_sideways_lands_where_it_is_let_go", { tags: ["ci"] }, async () => {
  // Measured as if the bar stood unscrolled, a tab let go a few px on jumps over its neighbours.
  // As tall as the page, which would scroll under the pointer.
  await narrow(2400);
  // The active view's part stands in the form over the bar once that view is read.
  await eventually(() => first(PROPERTIES).textContent).toContain("Active view");
  await page.quiet();
  const [bar] = all(".lm-DockPanel-tabBar > .lm-TabBar-content");
  const titles = (): string[] => [...bar.children].map((tab) => label(tab as HTMLElement));
  const started = titles();
  /** Drag the last tab by a share of its neighbour's width; the tab shown first moves the bar. */
  const dragged = async (share: number): Promise<void> => {
    await page.quiet();
    bar.scrollLeft = bar.scrollWidth;
    expect(bar.scrollLeft).toBeGreaterThan(0);
    const at = await aim(() => bar.children[bar.children.length - 1]);
    const { width } = bar.children[bar.children.length - 2].getBoundingClientRect();
    await drag(at, { x: -share * width, y: 0 });
    // Lumino sets the tabs down once its transition ends.
    await eventually(() => all(".lm-TabBar.lm-mod-dragging").length).toBe(0);
  };
  // Let go a few px on, the last tab stays the last; over its neighbour, the two change places.
  await dragged(0.15);
  expect(titles()).toEqual(started);
  await dragged(1);
  await eventually(titles).toEqual([...started.slice(0, -2), ...started.slice(-2).reverse()]);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

/** Each text `line` takes from now on. */
function heard(line: HTMLElement): string[] {
  const said: string[] = [];
  const watch = new MutationObserver(() => said.push(line.textContent ?? ""));
  watch.observe(line, { childList: true, characterData: true, subtree: true });
  onTestFinished(() => watch.disconnect());
  return said;
}

test("test_ver121_k_a_pick_is_said_by_name_and_state_and_a_solve_leaves_the_status_lines_quiet", {
  tags: ["ci"],
}, async () => {
  // A screen reader that hears each Newton step, or each point's start and end, hears no more.
  const of = secondRun();
  const sweep = sweepKey();
  picking({ ...of, [sweep]: of[older] });
  await select("runs");
  await drawn(RUNS);
  // A row is focused once the table stands on the second run's read, which draws it anew.
  await eventually(picked).toEqual([NEWER]);
  await page.quiet();
  const status = await found(`${PROPERTIES} [data-said]`);
  // The line keeps what an earlier test left in it, which said again is no change: the second run is said first.
  for (const [key, title] of [
    [older, "Run 1, "],
    [NEWER, "Run 2, "],
  ]) {
    await focused(() => runsRow(key));
    await userEvent.keyboard("{Enter}");
    await eventually(() => status.textContent).toContain(title);
    await eventually(picked).toEqual([key]);
    await page.quiet();
  }
  const saidPane = heard(status);
  const saidQueue = heard(await found("[data-region='bottom'] > [role='status']"));
  const progress = (): string | undefined => all(form("runs", "[data-note='progress']"))[0]?.textContent ?? undefined;
  await focused(() => runsRow(older));
  await userEvent.keyboard("{Enter}");
  await eventually(() => saidPane.some((each) => each.includes("State: solved."))).toBe(true);
  expect(saidPane.some((each) => each.startsWith("Note: Run 1, "))).toBe(true);
  const run = saidPane.length;
  const answered = page.answers["write/study/pick"] as (values: unknown) => unknown;
  page.answers["write/study/pick"] = (values: unknown) => {
    const answer = answered(values);
    noteOf("runs", "picked").lines = [];
    noteOf("runs", "progress").lines = ["2 points: 2 solved.", "Dataset: collected."];
    return answer;
  };
  await focused(() => runsRow(sweep));
  await userEvent.keyboard("{Enter}");
  await eventually(() => saidPane.some((each) => each.includes("Sweep over bias"))).toBe(true);
  await eventually(progress).toContain("2 solved");
  const counted = saidPane.slice(run).filter((each) => each.includes("2 points") || each.includes("2 solved"));
  expect(counted).toEqual([]);

  // A solve: the queue's counts change as it starts and ends, and the form's progress at each step between.
  const queue = page.answers["frame/queue"] as { entries: Record<string, unknown>[]; status: string };
  const entry = { ...queue.entries[ENTRY - 1], number: 4, status: "running", result: "", progress: "" };
  queue.entries.push(entry);
  queue.status = "Queue: 1 running, 3 done";
  Object.assign(noteOf("runs", "picked"), { title: "Run 3, 2026-12-23T07:02:09+01:00", lines: ["State: running."] });
  page.changed("study:study", "frame:queue");
  await eventually(() => saidQueue.some((each) => each.includes("Queue running"))).toBe(true);
  for (const rung of [4, 5, 6]) {
    entry.progress = `stage 7 of 9: solve, rung ${rung} of 19`;
    noteOf("runs", "progress").lines = [`${rung} rungs, ${3 * rung} Newton steps: solving`];
    page.changed("study:run", "frame:queue");
    await eventually(progress).toContain(`${3 * rung} Newton steps`);
  }
  Object.assign(entry, { status: "done", progress: "" });
  queue.status = "Queue: 4 done";
  page.changed("study:study", "frame:queue");
  await eventually(() => saidQueue.at(-1)?.includes("Queue running")).toBe(false);
  await page.quiet();
  expect(saidPane.filter((each) => each.includes("Newton") || each.includes("rung"))).toEqual([]);
  expect(saidQueue.at(-1)).toContain("done");
  // The queue's words changed twice at most: it ran, and it had ended.
  expect(saidQueue.filter((each) => each.includes("Queue running")).length).toBeLessThanOrEqual(2);
  expect(page.errors).toEqual([]);
});

// -- (l), (m) Setup's outputs and what stands before the run --------------------------------------------------------

const BEFORE = "[data-view-kind='study:map'] .np-study-before";

test("test_ver121_l_outputs_stand_in_two_columns_and_before_the_run_links_each_own_value", async () => {
  // A summary kept from before a value's change would promise a run that builds nothing.
  // As wide as the author's second screen, where the pane is wide enough for two columns.
  await window_.viewport(2560, 1440);
  const SALT = "electrolyte.concentration_M";
  answering("study/set", ({ value }) => {
    biasSet(Number(value));
    const { before: said } = scene<MapScene>("map");
    if (said === null) throw new Error("the recorded map says nothing before the run");
    const lines = { Builds: "case, solve, quantities and report", Reuses: "region, mesh and charge map" };
    said.lines = said.lines.map(([name, words]) => [name, lines[name as keyof typeof lines] ?? words]);
    said.own = [
      [SALT, "Concentration: 2\u202fM"],
      [BIAS, "Bias: 100\u202fmV"],
    ].map(([path, title]) => ({ title, item: ITEM, tool: "study:setup", field: path, state: "none", word: "" }));
  });
  await select("setup");
  await drawn(SETUP);
  const boxes = (): HTMLElement[] => all(form("setup", "[data-field='outputs'] .np-Checkbox"));
  const choices = fieldOf("setup", "outputs").choices ?? [];
  await eventually(() => boxes().map((each) => each.textContent)).toEqual(choices.map((each) => each.label));
  const lefts = (): number[] => boxes().map((each) => each.getBoundingClientRect().left);
  await eventually(() => lefts()[0] < lefts()[1]).toBe(true);
  const columns = await still(lefts);
  expect(columns).toEqual(choices.map((_, at) => columns[at % 2]));
  await eventually(() => all(`${BEFORE} .np-study-verdict`)[0]?.textContent).toContain("Ready to run");
  /** The summary's names, each with the words beside it. */
  const lines = (): Record<string, string> =>
    Object.fromEntries(
      all(`${BEFORE} dt`).map((name) => [name.textContent ?? "", name.nextElementSibling?.textContent ?? ""]),
    );
  const start = await still(lines);
  await userEvent.fill(await input("setup", BIAS), String(TYPED_BIAS_V));
  await userEvent.keyboard("{Enter}");
  await eventually(() => [lines().Builds, lines().Reuses]).toEqual([
    "case, solve, quantities and report",
    "region, mesh and charge map",
  ]);
  expect(start.Builds).not.toBe(lines().Builds);
  const links = (): (string | undefined)[] => all(`${BEFORE} dd button`).map((each) => each.dataset.field);
  await eventually(links).toEqual([SALT, BIAS]);
  // From the map's one stop, Tab walks the links in their order.
  await focused(() => found(".np-study-grid [tabindex='0']", panel(SETUP)));
  for (const path of [SALT, BIAS]) {
    await userEvent.keyboard("{Tab}");
    await eventually(() => (document.activeElement as HTMLElement | null)?.dataset.field).toBe(path);
  }
  await userEvent.keyboard("{Enter}");
  await eventually(async () => document.activeElement === (await input("setup", BIAS))).toBe(true);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver121_l_before_the_run_stands_right_of_the_column_where_there_is_room", async () => {
  // Under a column taller than the view, its verdict is out of sight until the map is scrolled.
  await select("setup");
  await drawn(SETUP);
  const sides = (): { right: boolean; under: boolean; top: number } => {
    const said = first(`${BEFORE}:not([hidden])`);
    const [grid] = all(".np-study-grid", said.parentElement as HTMLElement).map((each) => each.getBoundingClientRect());
    const at = said.getBoundingClientRect();
    return { right: at.left >= grid.right, under: at.top >= grid.bottom, top: at.top - grid.top };
  };
  await eventually(() => sides().right).toBe(true);
  const wide = await still(sides);
  expect(wide.under).toBe(false);
  expect(Math.abs(wide.top)).toBeLessThan(1);
  await window_.viewport(600, 900);
  await eventually(() => sides().under).toBe(true);
  await eventually(() => sides().right).toBe(false);
});

test("test_ver121_l_a_value_the_study_sets_stands_whole_under_its_label_in_a_narrow_pane", async () => {
  // Beside its label, its mark, box, unit and reset ran past the pane and every row's box with it.
  biasSet(TYPED_BIAS_V);
  await select("setup");
  const own = form("setup", `.np-TableRow:has([data-field='${BIAS}'])`);
  await eventually(() => first(`${own} button.np-Quiet`).checkVisibility()).toBe(true);
  await eventually(() => {
    const line = first(own);
    const box = line.closest(".np-TableBox");
    const [name] = all(".np-TableFirst", line).map((each) => each.getBoundingClientRect());
    const [typed] = all("input", line).map((each) => each.getBoundingClientRect());
    return box !== null && box.scrollWidth <= box.clientWidth && name.bottom <= typed.top;
  }).toBe(true);
});

test("test_ver121_m_run_remaining_is_held_with_its_reason_where_every_study_has_a_run", async () => {
  const MAP = "[data-view-id='study:map']";
  await page.execute("study:project-map");
  await drawn("study:map");
  await eventually(() => all(`${MAP} .np-study-actions button`).map((each) => each.textContent)).toEqual([
    "New study",
    "Run remaining",
  ]);
  const run = `${MAP} button[data-action='run-unrun']`;
  await eventually(() => {
    const each = first(run);
    return [each.ariaDisabled, each.getAttribute("aria-description"), each.title];
  }).toEqual(["true", "Every study has a run.", "Every study has a run."]);
  await focused(run);
  await userEvent.keyboard("{Enter}");
  await page.quiet();
  expect(written("study/run-unrun")).toEqual([]);
  // What the run will do is one study's, and the map of every study says none of it.
  expect(all(`${MAP} .np-study-before`).filter((one) => one.checkVisibility())).toEqual([]);
  expect(page.errors).toEqual([]);
});
