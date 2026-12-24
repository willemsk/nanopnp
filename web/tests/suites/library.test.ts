// VER-120 (k) and (l), on the page's side: the Library over the recorded project of three studies, its lists, its
// matrix, the tidy of unused models, and the chooser that puts a model into a study.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent, page as window_ } from "vitest/browser";
import type { TableScene } from "../../src/scenes";
import { middle, press } from "../browser";
import { all, dialogFocused, eventually, first, focused, found, named, nameOf, pressed, settled } from "../frame/frame";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";

const TUBE = "charged-tube";
const NODES = {
  "library/sources:all": "All models",
  "library/sources:project": "This project",
  "library/sources:user": "My library",
  "library/sources:presets": "Shipped",
  "library/use:in-use": "In use",
  "library/use:unused": "Unused",
  "library/use:updates": "Updates",
} as const;
type Node = keyof typeof NODES;
const RAIL = "[data-region='rail']";
const PANE = "[data-region='properties']";
const TABLE = ".np-View[data-view-kind='views:table']";
const MATRIX = ".np-View[data-view-kind='library:matrix']";
const CHOOSER = "[data-view-kind='library:chooser']";
/** The topics a write that changes a study's model names. */
const USED = [
  "physics:model",
  "study:study",
  "frame:project",
  "frame:changes",
  "frame:problems",
  "library:shown",
  "frame:log",
  "frame:history",
];

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("library/shared");
});
beforeEach(async () => {
  await page.fresh();
  // The table is of the node shown, which the server keeps.
  answering<{ item: Node }>(
    "library/show",
    ({ item }) => {
      page.answers["library/models"] = listed(item);
      Object.assign(page.answers["library/tree"] as object, { shown: item });
    },
    ["library:shown"],
  );
  await commands.mouse([{ do: "move", x: 0, y: 0 }]);
});

// -- What the page shows ------------------------------------------------------------------------------------------

async function library(): Promise<void> {
  await userEvent.keyboard("{Control>}{Alt>}0{/Alt}{/Control}");
  await found(`${RAIL} [data-suite-tree='library']`);
}
async function show(node: Node): Promise<void> {
  await pressed(`${RAIL} [data-node='${node}']`);
  await eventually(() => all(`${PANE} .np-HeadItem`)[0]?.textContent).toContain(NODES[node]);
}
const texts = (selector: string): (string | null)[] => all(selector).map((each) => each.textContent);
const keys = (): (string | undefined)[] => all(`${TABLE} tbody tr[data-key]`).map((row) => row.dataset.key);
const row = (id: string): string => `${CHOOSER} [data-key='${id}']`;
/** Press the button named `name` of the dialog on top. */
const answer = (name: string): Promise<void> =>
  pressed(() => named("[role='dialog'] button, [role='alertdialog'] button", name));
const dialog = (): string => all("[role='dialog'], [role='alertdialog']").at(-1)?.textContent ?? "";
const pressedIn = (within: string, name: string): Promise<void> => pressed(() => named(`${within} button`, name));
const chooserLeaves = (): Promise<void> => eventually(() => all(CHOOSER)).toHaveLength(0) as unknown as Promise<void>;
const chooserStands = (): Promise<void> =>
  eventually(() => all(`${CHOOSER} .np-library-source`)).toHaveLength(4) as unknown as Promise<void>;

/** Open the chooser for a study's physics model. */
async function choose(study = "second"): Promise<void> {
  await page.execute("library:choose", { study, kind: "physics" });
  await chooserStands();
}
/** The values the chooser compares: each path with its two texts. */
const compared = (): [string | undefined, (string | null)[]][] =>
  all(`${CHOOSER} .np-library-values tbody tr`).map((line) => [
    line.dataset.path,
    [...line.querySelectorAll("td")].map((cell) => cell.textContent),
  ]);

// -- What the server would answer ---------------------------------------------------------------------------------

interface Candidate {
  key: string;
  source: string;
  name: string;
  what: string;
  users: string;
  state: string;
  from: string;
  current: boolean;
}
interface Choices {
  current: { name: string; key: string } | null;
  sources: { id: string; count: number }[];
  models: Candidate[];
}
interface Differences {
  rows: { path: string; values: string[] }[];
  ladder_off: string | null;
}
interface Matrix {
  named: Record<string, Record<string, string>>;
  groups: { kind: string; models: { name: string; item: string; used: string[] }[] }[];
}
interface Field {
  id: string;
  label: string;
  value: unknown;
}
interface Line {
  id: string;
  label: string;
  lines: string[];
  fields: Field[];
}
interface Section {
  fields: Field[];
  notes: Record<string, unknown>[];
  tables: { id: string; rows: Line[] }[];
  actions: { id: string; confirm: string | null }[];
}
interface Cell {
  id: string;
  stage: string;
  first: number;
  span: number;
  title: string;
}
const read = <T>(key: string): T => page.answers[key] as T;
const choices = (study = "second"): Choices => read(`library/choices?kind=physics&study=${study}`);
const differences = (name: string, source: string): Differences =>
  read(`library/differences?kind=physics&name=${name}&source=${source}&study=second`);
const listed = (node: Node): TableScene => read(`library/models?item=${node}`);
const setup = (): Section[] => read<{ sections: Section[] }>("study/pane?item=study/second&tool=study:setup").sections;
const cellOf = (map: string, id: string): Cell => {
  const each = read<{ cells: Cell[] }>(`study/map?study=${map}`).cells.find((one) => one.id === id);
  if (each === undefined) throw new Error(`the recorded map holds no ${id}`);
  return each;
};
const history = (undo: string | null): void => {
  page.answers["frame/history"] = { undo, redo: null };
};

/** Answer the write `name` by `change`, which changes the answers as the server's own would, then name its topics. */
function answering<V = Record<string, unknown>>(name: string, change: (values: V) => unknown, topics = USED): void {
  page.answers[`write/${name}`] = (values: Record<string, unknown>) => {
    const value = change(values as V) ?? null;
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value, topics })]);
  };
}
const written = (name: string): Record<string, unknown>[] =>
  page.writes.filter((each) => each.name === name).map((each) => each.values);
/** The writes that change a file: none of what is shown, opened or picked. */
const changes = (): string[] =>
  page.writes
    .map((each) => each.name)
    .filter((name) => !["library/show", "library/pick", "frame/open-item", "study/shown"].includes(name));

/** Name the study's model in the choices, in *Setup* and in the study's own map. */
function names(name: string): void {
  const { models } = choices();
  for (const each of models) each.current = each.key === `project/physics/${name}`;
  choices().current = { name, key: `project/physics/${name}` };
  const line = setup()
    .flatMap((each) => each.tables)
    .find((each) => each.id === "models")
    ?.rows.find((each) => each.id === "models.physics");
  if (line !== undefined) line.lines = [name];
  cellOf("second", "physics@second").title = name;
}
/** Hold the shipped model `name` in the project too, as the copy the study takes. */
function copied(name: string): void {
  const { models, sources } = choices();
  const shipped = models.find((each) => each.key === `presets/physics/${name}`);
  if (shipped === undefined || models.some((each) => each.key === `project/physics/${name}`)) return;
  models.splice(3, 0, { ...shipped, key: `project/physics/${name}`, source: "project", users: "second" });
  for (const each of sources.filter(({ id }) => id === "all" || id === "project")) each.count += 1;
}
interface Use {
  study: string;
  kind: string;
  source: string;
  name: string;
}

// -- (l) The lists, the tidy and the matrix -----------------------------------------------------------------------

test("test_ver120_l_each_source_and_filter_keeps_exactly_the_rows_it_counts", { tags: ["ci"] }, async () => {
  await library();
  for (const node of Object.keys(NODES) as Node[]) {
    await show(node);
    const wanted = listed(node).keys ?? [];
    await eventually(keys).toEqual(wanted);
    await eventually(() => texts(`${RAIL} [data-node='${node}'] .np-Count`)).toEqual([String(wanted.length)]);
  }
  // Ctrl+Alt+1 still shows the first suite that builds a model.
  await userEvent.keyboard("{Control>}{Alt>}1{/Alt}{/Control}");
  await eventually(() => first("[data-suite='molecular']").getAttribute("aria-current")).toBe("page");
  await eventually(() => first(".np-SuitesToolbar [data-suite]").dataset.suite).toBe("library");
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver120_l_tidy_asks_once_and_deletes_the_ticked_models_alone", { tags: ["ci"] }, async () => {
  // The project holds a second unused model, `kept`.
  const { rows, keys: held, groups, tips } = listed("library/use:unused");
  rows.push(["kept", ...rows[0].slice(1)]);
  held?.push("project/physics/kept");
  groups?.push(groups[0]);
  tips?.push(null);
  const [section] = read<{ sections: Section[] }>(
    "library/form?item=library/use:unused&tool=library:models",
  ).sections.filter((each) => each.tables.some(({ id }) => id === "unused"));
  const [{ rows: lines }] = section.tables;
  lines.push(JSON.parse(JSON.stringify(lines[0]).replaceAll("spare", "kept")) as Line);
  const [tidy] = section.actions;
  const asks = (names: string[]): void => {
    tidy.id = `tidy|${names.map((name) => `physics/${name}`).join(",")}`;
    const models = names.length === 1 ? "1 model" : `${names.length} models`;
    tidy.confirm = `Delete ${models} no study uses: ${names.join(", ")}? Past runs keep their own values.`;
  };
  asks(["spare", "kept"]);

  await library();
  await show("library/use:unused");
  await eventually(keys).toEqual(["project/physics/spare", "project/physics/kept"]);
  const whole = structuredClone({ rows, held, lines });
  const put = (from: typeof whole, only?: string): void => {
    const at = from.held?.flatMap((key, k) => (only === undefined || key?.endsWith(`/${only}`) ? [k] : [])) ?? [];
    rows.splice(0, rows.length, ...at.map((k) => from.rows[k]));
    held?.splice(0, held.length, ...at.map((k) => from.held?.[k] ?? ""));
    lines.splice(0, lines.length, ...at.map((k) => from.lines[k]));
  };
  answering<{ field?: string; value?: unknown; action?: string }>("library/act", ({ field, value, action }) => {
    if (action !== undefined) {
      put(whole, "kept");
      history("Tidy unused");
      return;
    }
    for (const each of lines.flatMap((line) => line.fields)) if (each.id === field) each.value = value;
    asks(["spare"]);
  });
  answering("frame/undo", () => {
    put(whole);
    history(null);
    return { label: "Tidy unused", item: null, path: null, tool: null, values: null };
  });

  const field = `${PANE} [data-field='tick|physics/kept']`;
  await pressed(`${field} .np-Switch`);
  await eventually(() => first<HTMLInputElement>(`${field} input`).checked).toBe(false);
  await page.quiet();
  await pressedIn(PANE, "Tidy unused");
  await eventually(dialog).toContain("Delete 1 model no study uses: spare?");
  await answer("Cancel");
  await eventually(dialog).toBe("");
  expect(written("library/act").map(({ field: of, action }) => action ?? of)).toEqual(["tick|physics/kept"]);
  await pressedIn(PANE, "Tidy unused");
  await answer("Tidy unused");
  await eventually(keys).toEqual(["project/physics/kept"]);
  expect(written("library/act").map(({ field: of, action }) => action ?? of)).toEqual([
    "tick|physics/kept",
    "tidy|physics/spare",
  ]);
  await page.execute("app:undo");
  await eventually(keys).toEqual(["project/physics/spare", "project/physics/kept"]);
  expect(page.errors).toEqual([]);
});

test("test_ver120_l_a_dot_of_the_matrix_asks_first", async () => {
  answering<{ study: string; item: string }>("library/assign", ({ study, item }) => {
    const matrix = read<Matrix>("library/matrix");
    const [kind, name] = item.split("/");
    matrix.named[study][kind] = name;
    for (const each of matrix.groups.find((group) => group.kind === kind)?.models ?? [])
      each.used = each.used.filter((one) => one !== study).concat(each.name === name ? [study] : []);
    return { name };
  });
  await library();
  await show("library/sources:project");
  await pressed(async () => {
    const label = await named(".lm-TabBar-tabLabel", "Matrix");
    return label.closest("[role='tab']") ?? label;
  });
  const dots = (): HTMLElement[] => all(`${MATRIX} button[aria-pressed='true']`);
  await eventually(dots).toHaveLength(9);
  const place = (): Promise<HTMLElement> => named(`${MATRIX} button`, "nacl-fork in second");
  await pressed(place);
  await eventually(dialog).toContain(`Use nacl-fork in second instead of ${TUBE}?`);
  await answer("Cancel");
  await eventually(dialog).toBe("");
  expect(changes()).toEqual([]);
  // The arrows reach the place, and Enter asks the same.
  await focused(() => {
    const above = all(`${MATRIX} button`)
      .filter((each) => nameOf(each) === `${TUBE} in second`)
      .at(-1);
    if (above === undefined) throw new Error(`the matrix holds no ${TUBE} in second`);
    return above;
  });
  await userEvent.keyboard("{ArrowDown}");
  await eventually(async () => document.activeElement === (await place())).toBe(true);
  await userEvent.keyboard("{Enter}");
  await eventually(dialog).toContain(`Use nacl-fork in second instead of ${TUBE}?`);
  await answer("Change the model");
  await eventually(async () => (await place()).getAttribute("aria-pressed")).toBe("true");
  await eventually(dots).toHaveLength(9);
  expect(written("library/assign")).toEqual([{ root: "/project", study: "second", item: "physics/nacl-fork" }]);
  expect(page.errors).toEqual([]);
});

// -- (k) The chooser ----------------------------------------------------------------------------------------------

test("test_ver120_k_the_choosers_sources_count_their_models_and_a_pick_lists_what_differs", async () => {
  await choose();
  const { models, sources } = choices();
  const of = (source: string): number => models.filter((each) => each.source === source).length;
  const [own, shipped] = [of("project"), of("presets")];
  expect(Object.fromEntries(sources.map(({ id, count }) => [id, count]))).toEqual({
    all: own + shipped,
    project: own,
    user: 0,
    presets: shipped,
  });
  const drawn = (): HTMLElement[] => all(`${CHOOSER} .np-library-source`);
  await eventually(() => drawn().map((each) => [each.dataset.source, each.lastChild?.textContent])).toEqual(
    sources.map(({ id, count }) => [id, String(count)]),
  );
  // An icon stands beside each source's name and the title, and a lock on what is read alone.
  const marked = () => drawn().filter((each) => each.querySelector("svg[aria-hidden='true']") !== null);
  await eventually(() => marked().map((each) => each.dataset.source)).toEqual(["project", "user", "presets"]);
  await eventually(() => all("#np-view-title [data-icon='physics'] svg")).toHaveLength(1);
  await eventually(() => all(`${CHOOSER} .np-library-candidate svg`)).toHaveLength(shipped);
  await eventually(() => all(`${CHOOSER} [data-key^='presets/'] svg`)).toHaveLength(shipped);
  const candidates = (): HTMLElement[] => all(`${CHOOSER} .np-library-candidate`);
  await eventually(candidates).toHaveLength(own + shipped);
  await eventually(() => first<HTMLInputElement>(`${row(`project/physics/${TUBE}`)} input`).disabled).toBe(true);
  await pressed(`${CHOOSER} [data-source='presets']`);
  await eventually(candidates).toHaveLength(shipped);

  await pressed(row("presets/physics/epnp-ns-nacl"));
  const wanted = differences("epnp-ns-nacl", "presets").rows;
  await eventually(compared).toEqual(wanted.map(({ path, values }) => [path, values]));
  const salt = compared().find(([path]) => path === "electrolyte.concentration_M");
  expect(salt?.[1].map((value) => value?.replace("\u202f", " "))).toEqual(["1 M", "150 mM"]);
  const held = async (name: string) => (await named<HTMLButtonElement>(`${CHOOSER} button`, name)).disabled;
  await eventually(() => held("Copy in and use")).toBe(false);

  await pressed(`${CHOOSER} [data-source='all']`);
  await userEvent.fill(await found(`${CHOOSER} input[aria-label='Find a model']`), "fork");
  await eventually(candidates).toHaveLength(1);
  await pressed(row("project/physics/nacl-fork"));
  await eventually(compared).toHaveLength(1);
  await eventually(() => held("Use")).toBe(false);
  await eventually(() => first(".np-AskView").getBoundingClientRect().width).toBeCloseTo(900, 0);
  expect(page.errors).toEqual([]);
});

test("test_ver120_k_the_choosers_parts_stand_one_under_the_other_on_a_page_of_320_by_256_px", async () => {
  await window_.viewport(320, 256);
  await choose();
  const box = (name: string): DOMRect => first(`${CHOOSER} .np-library-${name}`).getBoundingClientRect();
  expect(box("candidates").top).toBeGreaterThanOrEqual(box("sources").bottom);
  expect(box("differences").top).toBeGreaterThanOrEqual(box("candidates").bottom);
  await userEvent.keyboard("{Escape}");
  await chooserLeaves();
  // React Aria takes the smaller page for a touch keyboard, and would hide the next dialog for up to 0.6 s.
  await window_.viewport(1440, 900);
  for (const _ of [1, 2, 3]) {
    await choose();
    const chosen = first(row("presets/physics/pnp-nacl"));
    const { x, y } = middle(chosen);
    expect(chosen.contains(document.elementFromPoint(x, y))).toBe(true);
    await userEvent.keyboard("{Escape}");
    await chooserLeaves();
  }
});

async function leftUnwritten(leave: () => Promise<unknown>): Promise<void> {
  await choose();
  await pressed(row("presets/physics/pnp-nacl"));
  await found(`${CHOOSER} .np-library-values`);
  await leave();
  await chooserLeaves();
  await settled(page);
  expect(changes()).toEqual([]);
  expect(page.errors).toEqual([]);
}
test("test_ver120_k_leaving_the_chooser_writes_nothing", () => leftUnwritten(() => userEvent.keyboard("{Escape}")));
test("test_ver120_k_leaving_the_chooser_writes_nothing_by_cancel", () =>
  leftUnwritten(() => pressedIn(CHOOSER, "Cancel")));

const LADDER_OFF = "Continuation stays off for this study.";

test("test_ver120_k_copy_in_and_use_names_the_copy_and_the_ladder_is_said_to_stay_off", async () => {
  // The model taken admits no ladder, so the study keeps continuation off, which the next choice says.
  answering<Use>("library/use", ({ name }) => {
    copied(name);
    names(name);
    differences("epnp-ns-nacl", "presets").ladder_off = LADDER_OFF;
    history(`Use ${name} in second`);
    return { name };
  });
  answering("frame/undo", () => {
    names(TUBE);
    history(null);
    return { label: "Use pnp-nacl in second", item: null, path: null, tool: null, values: null };
  });
  const note = (): (string | null)[] => texts(`${CHOOSER} [data-note='ladder-off']`);
  await choose();
  await pressed(row("presets/physics/pnp-nacl"));
  await found(`${CHOOSER} .np-library-values`);
  expect(note()).toEqual([]);
  await pressedIn(CHOOSER, "Copy in and use");
  await chooserLeaves();
  expect(written("library/use")).toEqual([
    { root: "/project", study: "second", kind: "physics", source: "presets", name: "pnp-nacl" },
  ]);

  await choose();
  await eventually(() => all<HTMLInputElement>(`${row("project/physics/pnp-nacl")} input`)[0]?.disabled).toBe(true);
  await pressed(row("presets/physics/epnp-ns-nacl"));
  await eventually(note).toEqual([LADDER_OFF]);
  await userEvent.keyboard("{Escape}");
  await chooserLeaves();
  await page.execute("app:undo");
  await eventually(() => written("frame/undo")).toHaveLength(1);
  await choose();
  await eventually(() => all<HTMLInputElement>(`${row(`project/physics/${TUBE}`)} input`)[0]?.disabled).toBe(true);
  expect(page.errors).toEqual([]);
});

test("test_ver120_k_change_opens_the_chooser_from_the_models_row_and_from_its_cell", { tags: ["ci"] }, async () => {
  answering<Use>("library/use", ({ name }) => {
    names(name);
    // The second and the third study now share one cell of the project's map.
    const map = read<{ cells: Cell[] }>("study/map?study=");
    const [tube, fork] = [cellOf("", `physics@${TUBE}`), cellOf("", "physics@third")];
    tube.span = 1;
    map.cells.splice(map.cells.indexOf(fork), 1, { ...fork, id: "physics@second", first: 1, span: 2 });
    return { name };
  });
  const tree = `${RAIL} [data-project-tree]`;
  await pressed(`${tree} [data-item='study/second'] .np-Chevron`);
  await settled(page);
  await press(() => found(`${tree} [data-item='continuum/cylinder-2nm']`), "click", "right");
  await pressed(() => named("[role='menuitem']", "Change…"));
  await chooserStands();
  await eventually(() => all<HTMLInputElement>(`${row("project/continuum/cylinder-2nm")} input`)[0]?.disabled).toBe(
    true,
  );
  await dialogFocused();
  await userEvent.keyboard("{Escape}");
  await chooserLeaves();

  await page.execute("app:show-tool", { item: "study/second", tool: "study:setup" });
  const own = ".np-View[data-view-kind='study:map'][data-view-id*='second']";
  await pressed(`${own} [data-cell='physics@second'] [data-action='change']`);
  await chooserStands();
  await pressed(row("project/physics/nacl-fork"));
  await pressedIn(CHOOSER, "Use");
  await chooserLeaves();
  expect(written("library/use")).toEqual([
    { root: "/project", study: "second", kind: "physics", source: "project", name: "nacl-fork" },
  ]);
  // The study's map and its setup both name the model chosen.
  await eventually(() => texts(`${own} [data-cell='physics@second'] .np-study-celltitle`)).toEqual(["nacl-fork"]);
  const line = `${PANE} [data-tool='study:setup'] [data-row='models.physics']`;
  await eventually(() => texts(`${line} .np-TableLine`)).toEqual(["nacl-fork"]);
  // Shared by two studies, the cell of the project's map offers each.
  await pressed(`${tree} [data-root] .np-RowLabel`);
  const offered = (): HTMLElement[] =>
    all("[data-cell='physics@second']")
      .filter((cell) => cell.querySelector("[data-action='change'][data-study='third']") !== null)
      .flatMap((cell) => all("[data-action='change']", cell));
  await eventually(() => offered().map((each) => each.textContent)).toEqual(["Change in second…", "Change in third…"]);
  await pressed(async () => offered()[1]);
  await eventually(dialog).toContain("third");
  await dialogFocused();
  await userEvent.keyboard("{Escape}");
  await chooserLeaves();
  await pressed(`${tree} [data-item='study/second'] .np-StudyName`);
  await page.execute("app:show-tool", { item: "study/second", tool: "study:setup" });
  await pressed(`${line} button`);
  await eventually(() => all<HTMLInputElement>(`${row("project/physics/nacl-fork")} input`)[0]?.disabled).toBe(true);
  await dialogFocused();
  await userEvent.keyboard("{Escape}");
  await chooserLeaves();
  expect(page.errors).toEqual([]);
});

test("test_ver120_k_study_setup_says_continuation_is_off_and_turns_the_ladder_on_in_one_step", {
  tags: ["ci"],
}, async () => {
  const CONTINUATION = "numerics.continuation";
  const section = setup().find((each) => each.fields.some(({ id }) => id === CONTINUATION)) as Section;
  const field = section.fields.find(({ id }) => id === CONTINUATION) as Field;
  const [recorded] = setup().flatMap((each) => each.actions);
  /** Hold continuation off for the study, or leave it its default; said where the model admits a ladder. */
  const ladder = (off: boolean, said: boolean): void => {
    Object.assign(field, { value: off ? "none" : "default_ladder", changed: off ? "value" : null, resets: off });
    section.notes = said
      ? [
          {
            id: "ladder-off",
            tone: "warning",
            title: null,
            lines: ["Continuation is off for this study."],
            list: null,
            terms: null,
            detail: null,
            verdict: false,
            quiet: false,
            actions: [{ ...recorded, id: "ladder-on", label: "Turn the ladder on", confirm: null, held: null }],
          },
        ]
      : [];
  };
  answering<Use>("library/use", ({ name }) => {
    copied(name);
    names(name);
    ladder(true, name === TUBE);
    differences(TUBE, "project").ladder_off = LADDER_OFF;
    return { name };
  });
  const EDITED = ["study:study", "frame:project", "frame:changes", "frame:problems", "frame:history"];
  answering(
    "study/set",
    () => {
      ladder(false, false);
      history("Change of study second");
      return true;
    },
    EDITED,
  );
  answering(
    "frame/undo",
    () => {
      ladder(true, true);
      history(null);
      return { label: "Change of study second", item: "study/second", path: null, tool: null, values: null };
    },
    EDITED,
  );

  const note = (): (string | null)[] => texts(`${PANE} [data-note='ladder-off']`);
  const line = (): (string | null)[] => texts(`${PANE} [data-row='models.physics'] .np-TableLine`);
  const shown = (): string | undefined => all(`${PANE} [data-field='${CONTINUATION}']`)[0]?.textContent ?? undefined;
  await page.execute("app:show-tool", { item: "study/second", tool: "study:setup" });
  await found(`${PANE} [data-field='${CONTINUATION}']`);
  const on = await still(shown);
  expect(note()).toEqual([]);

  // A model that admits no ladder turns continuation off for the study, and the note is silent.
  await choose();
  await pressed(row("presets/physics/pnp-nacl"));
  await pressedIn(CHOOSER, "Copy in and use");
  await chooserLeaves();
  await eventually(line).toEqual(["pnp-nacl"]);
  await eventually(shown).not.toBe(on);
  await page.quiet();
  expect(note()).toEqual([]);

  // Given the first model again, the study keeps it off, and says so.
  await choose();
  await pressed(row(`project/physics/${TUBE}`));
  await eventually(() => texts(`${CHOOSER} [data-note='ladder-off']`)).toEqual([LADDER_OFF]);
  await pressedIn(CHOOSER, "Use");
  await eventually(line).toEqual([TUBE]);
  await eventually(() => note().join()).toContain("Continuation is off for this study.");
  await chooserLeaves();
  await pressed(`${PANE} [data-note='ladder-off'] button[data-action='ladder-on']`);
  await eventually(note).toEqual([]);
  expect(written("study/set").map(({ item, tool, action }) => [item, tool, action])).toEqual([
    ["study/second", "study:setup", "ladder-on"],
  ]);
  await eventually(shown).toBe(on);
  await page.execute("app:undo");
  await eventually(note).toHaveLength(1);
  await eventually(shown).not.toBe(on);
  expect(written("library/use").map(({ source, name }) => [source, name])).toEqual([
    ["presets", "pnp-nacl"],
    ["project", TUBE],
  ]);
  expect(page.errors).toEqual([]);
});
