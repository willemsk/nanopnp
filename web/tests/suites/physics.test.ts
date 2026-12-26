// VER-104, VER-118 (o) and VER-129 (f), on the page's side: Physics over the recorded charged tube's project, its five tools' forms
// and views, what they write, and what they draw of a chosen model, a correction, a pick, an exposed value and a clone.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent } from "vitest/browser";
import type { EquationsScene, MapHead, PlotScene, TableScene } from "../../src/scenes";
import type { Arrays } from "../../src/workbench-api";
import { all, eventually, first, focused, focusedField, found, pressed, settled } from "../frame/frame";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";

const NAME = "charged-tube";
const ITEM = `physics/${NAME}`;
const MODEL = "physics.model";
const DIFFUSIVITY = "electrolyte.corrections.diffusivity.model";
const TEMPERATURE = "electrolyte.temperature_K";
const LOG = "numerics.log_variables";
const FLOW = "physics.flow";
const SHIPPED = "willems2020_nacl";
/** The topics a write of the model's file names, and those of a change to what the form shows. */
const WRITTEN = ["physics:model", "frame:project", "frame:changes", "frame:problems", "frame:history"];
const SHOWN = ["physics:model"];

let page: OpenPage;
/** Each view's draws at the test's start: the page counts them over its life. */
let before: Record<string, number>;
beforeAll(async () => {
  page = await openPage("physics/charged-tube", (answers) => {
    // The chart is the gallery's own, which follows no topic: a model's is read again as each of its views is.
    const [chart, equations] = ["electrolyte", "equations"].map((read) => answers[`physics/${read}?model=${NAME}`]);
    Object.assign(chart as object, { topics: (equations as EquationsScene).topics });
  });
});
beforeEach(async () => {
  await page.fresh();
  await commands.mouse([{ do: "move", x: 0, y: 0 }]);
  before = { ...(page.state().revs as Record<string, number>) };
});

// -- What the page shows ------------------------------------------------------------------------------------------

/** The view each tool opens: the kind, the read and the title. */
const TOOLS = {
  equations: ["views:equations", "equations", "Equations"],
  electrolyte: ["views:plot", "electrolyte", "Electrolyte"],
  conditions: ["views:map", "conditions", "Conditions"],
  names: ["views:table", "names", "Variable names"],
  exposed: ["views:table", "exposed", "Exposed values"],
} as const;
type Tool = keyof typeof TOOLS;
const NAMES = Object.keys(TOOLS) as Tool[];
const viewOf = (tool: Tool): string => {
  const [kind, read, title] = TOOLS[tool];
  const subject = { item: ITEM, model: NAME, source: `physics/${read}`, title: `${title}, ${NAME}` };
  return `${kind}?${Object.entries(subject)
    .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
    .join("&")}`;
};

const form = (tool: Tool, inner = ""): string =>
  `[data-region='properties'] [data-tool='physics:${tool}'] ${inner}`.trim();
const field = (tool: Tool, path: string): string => form(tool, `[data-field='${path}']`);
const panel = (view: string): HTMLElement => {
  const each = all("[data-view-id]").find((one) => one.dataset.viewId === view);
  if (each === undefined) throw new Error(`no view ${view} stands`);
  return each;
};
const revision = (view: string): number => (page.state().revs as Record<string, number>)[view] ?? 0;

/** Select a tool's row under the model, and wait for its form. */
async function select(tool: Tool): Promise<void> {
  if (page.state().suite !== "physics") await page.execute("app:suite-physics");
  await pressed(`[data-tool-row='${ITEM}#physics:${tool}']`);
  await found(field(tool, "shown-in"));
}
/** Select a tool, and wait until its view is drawn, which it gives. */
async function opened(tool: Tool): Promise<string> {
  await select(tool);
  const view = viewOf(tool);
  await eventually(() => revision(view)).toBeGreaterThan(before[view] ?? 0);
  return view;
}
/** Open the choice of a field and pick its option. */
async function choose(tool: Tool, path: string, key: string): Promise<void> {
  await pressed(`${field(tool, path)} button.np-SelectButton`);
  await pressed(`[role='option'][data-key='${key}']`);
}

// -- What the server would answer ---------------------------------------------------------------------------------

interface Field {
  id: string;
  label: string;
  value: unknown;
  changed: string | null;
  held: string | null;
  resets: boolean;
  kind: string;
  choices: { value: string; label: string }[] | null;
}
interface Note {
  id: string;
  tone: string;
  title: string | null;
  lines: string[];
  list?: string[] | null;
  actions: { id: string; label: string }[];
}
interface Line {
  id: string;
  label: string;
  lines: string[];
  fields: Field[];
  pressed: boolean | null;
}
interface Section {
  title: string | null;
  notes: Note[];
  fields: Field[];
  tables: { id: string; rows: Line[] }[];
}
const sections = (tool: Tool): Section[] =>
  (page.answers[`physics/pane?item=${ITEM}&tool=physics:${tool}`] as { sections: Section[] }).sections;
const table = (tool: Tool, id: string): Line[] =>
  sections(tool)
    .flatMap((each) => each.tables)
    .find((each) => each.id === id)?.rows ?? [];
const fieldOf = (tool: Tool, id: string): Field => {
  const each = sections(tool)
    .flatMap((one) => [...one.fields, ...one.tables.flatMap((of) => of.rows.flatMap((line) => line.fields))])
    .find((one) => one.id === id);
  if (each === undefined) throw new Error(`the recorded form ${tool} holds no ${id}`);
  return each;
};
/** What an action of a note holds beside its id and label. */
const ACTION = { held: null, command: null, args: null };
/** A note as the served form gives it, on a recorded one's shape. */
const note = (id: string, title: string | null, lines: string[], actions: Note["actions"] = []): Note => {
  const [recorded] = sections("equations").flatMap((each) => each.notes);
  return { ...recorded, id, tone: "info", title, lines, actions };
};
const scene = <T>(read: string): T => page.answers[`physics/${read}?model=${NAME}`] as T;

interface Values {
  tool: string;
  field?: string;
  value?: unknown;
  action?: string;
}
/** Answer the write `name` by `change`, which changes the answers as the server's own would, then name its topics. */
function answering<V = Values>(name: string, change: (values: V) => unknown, topics = WRITTEN): void {
  page.answers[`write/physics/${name}`] = (values: Record<string, unknown>) => {
    const value = change(values as V) ?? true;
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value, topics })]);
  };
}
const written = (name: string): Record<string, unknown>[] =>
  page.writes.filter((each) => each.name === `physics/${name}`).map((each) => each.values);
const sent = (): unknown[] =>
  written("set").map(({ tool, field: path, value, action }) =>
    action === undefined ? [tool, path, value] : [tool, action],
  );

// -- (c), (d) Equations -------------------------------------------------------------------------------------------

test("test_ver104_c_another_model_changes_the_file_as_choose_physics_and_undo_restores_it", async () => {
  await select("equations");
  const model = sections("equations").find((each) => each.title === "Model") as Section;
  answering("set", ({ value, action }) => {
    fieldOf("equations", MODEL).value = action === "undo" ? "pnp-ns" : value;
    fieldOf("equations", LOG).value = action !== "undo";
    model.notes =
      action === "undo"
        ? []
        : [
            {
              ...note("chosen", "Model set to pnp", ["These values changed."]),
              list: ["Log concentrations: off → on"],
              actions: [
                { ...ACTION, id: "undo", label: "Undo" },
                { ...ACTION, id: "dismiss", label: "Dismiss" },
              ],
            },
          ];
  });
  const chosen = (): string | undefined =>
    all(`${field("equations", MODEL)} button.np-SelectButton`)[0]?.textContent?.trim();
  const log = (): boolean => first<HTMLInputElement>(`${field("equations", LOG)} input`).checked;
  const recorded = await still(chosen);
  await choose("equations", MODEL, "pnp");
  const said = (): string | null => first(form("equations", "[data-note='chosen']")).textContent;
  await eventually(said).toContain("Model set to pnp");
  expect(sent()).toEqual([["physics:equations", MODEL, "pnp"]]);
  await eventually(said).toContain("Log concentrations: off → on");
  await eventually(chosen).not.toBe(recorded);
  await eventually(log).toBe(true);
  await pressed(form("equations", "[data-note='chosen'] [data-action='undo']"));
  await eventually(() => all(form("equations", "[data-note='chosen']"))).toHaveLength(0);
  expect(sent().slice(1)).toEqual([["physics:equations", "undo"]]);
  await eventually(chosen).toBe(recorded);
  await eventually(log).toBe(false);
  expect(page.errors).toEqual([]);
});

test("test_ver104_d_a_refused_pair_of_switches_is_a_problem_whose_link_focuses_its_field", async () => {
  const PAIR = [LOG, "physics.dielectric_gradient_forces"];
  const view = await opened("equations");
  Object.assign(fieldOf("equations", LOG), { value: true, changed: "value" });
  page.answers["frame/problems"] = [
    {
      item: `study/${NAME}`,
      path: PAIR[0],
      message: `${PAIR[0]} is true, and so is ${PAIR[1]}.`,
      suite: "physics",
      label: "Log concentrations",
      target: ITEM,
      tool: null,
    },
  ];
  page.changed(...WRITTEN);
  await page.execute("app:suite-study");
  await page.execute("app:show-problems");
  await eventually(() => all(".np-Problems li .np-Link").map((each) => each.textContent)).toEqual([
    "Log concentrations",
  ]);
  await pressed(".np-Problems li .np-Link");
  await eventually(() => [page.state().suite, focusedField()]).toEqual(["physics", PAIR[0]]);
  await eventually(() =>
    all("[role=row][aria-selected=true] [data-tool-row]").map((each) => each.dataset.toolRow),
  ).toEqual([`${ITEM}#physics:equations`]);
  await eventually(() => first<HTMLInputElement>(`${field("equations", LOG)} input`).checked).toBe(true);
  // The other switch is no field of the form: its link focuses its chip at the momentum's equation.
  await page.execute("app:suite-study");
  await page.execute("app:show-field", { item: ITEM, path: PAIR[1] });
  await eventually(() => {
    const at = document.activeElement?.closest<HTMLElement>("[data-control]");
    return [page.state().suite, at?.dataset.control, at?.closest<HTMLElement>("[data-block]")?.dataset.block];
  }).toEqual(["physics", PAIR[1], "Momentum"]);
  expect(panel(view).contains(document.activeElement)).toBe(true);
});

// -- (e) Electrolyte ----------------------------------------------------------------------------------------------

test("test_ver104_e_the_electrolyte_plots_table_holds_the_librarys_chart_in_the_servers_text", {
  tags: ["ci"],
}, async () => {
  // The first 120 of the chart's thousand points are enough to tell a row.
  scene<PlotScene>("electrolyte").table.rows.splice(120);
  // The recorded model reads no correction, so its choice is held until another model is chosen.
  answering("set", ({ field: path = "", value }) => {
    if (path === MODEL) {
      fieldOf("equations", MODEL).value = value;
      fieldOf("electrolyte", DIFFUSIVITY).held = null;
      const read = sections("electrolyte").find((each) => each.title === "Corrections") as Section;
      Object.assign(read, { folds: false, folded: false, notes: [] });
      return;
    }
    fieldOf("electrolyte", path).value = value;
    const { rows } = scene<PlotScene>("electrolyte").table;
    rows.splice(40);
    for (const row of rows) {
      const y = 2 * (row[2].value ?? 0);
      row[2] = { value: y, text: y.toPrecision(3) };
    }
  });
  await select("equations");
  await choose("equations", MODEL, "epnp-ns");
  await eventually(sent).toHaveLength(1);
  const view = await opened("electrolyte");
  await found(`${field("electrolyte", DIFFUSIVITY)}:not([data-held])`);
  await pressed(() => found(".np-views-strip button[data-tool='table']", panel(view)));
  const cells = (): { value: number | null; text: string | null }[][] =>
    all(".np-views-plot-table tbody tr", panel(view)).map((row) =>
      [...row.querySelectorAll("td")].map((cell) => ({
        value: cell.dataset.value === undefined ? null : Number(cell.dataset.value),
        text: cell.textContent,
      })),
    );
  const expected = (): ReturnType<typeof cells> =>
    scene<PlotScene>("electrolyte").table.rows.map((row) => row.map(({ value, text }) => ({ value, text })));
  // The table opens on the plot drawn, and follows the correction once the view has read again.
  const recorded = expected();
  await eventually(cells).toEqual(recorded);
  await choose("electrolyte", DIFFUSIVITY, SHIPPED);
  await eventually(cells).toHaveLength(40);
  expect(sent()).toEqual([
    ["physics:equations", MODEL, "epnp-ns"],
    ["physics:electrolyte", DIFFUSIVITY, SHIPPED],
  ]);
  await eventually(cells).toEqual(expected());
  expect(recorded).toHaveLength(120);
});

// -- (f), (g) Conditions ------------------------------------------------------------------------------------------

type Point = [number, number];

interface ConditionsProbe {
  camera: { centre: Point; scale: number };
  plot: { left: number; top: number; width: number; height: number };
  chosen: { kind: string; id?: string } | null;
  picked: string[];
  triangles: number;
}
const probeOf = (view: string): ConditionsProbe => page.probe(view) as unknown as ConditionsProbe;
/** The window's pixel at which a map draws a point. */
function pixel(view: string, [r, z]: Point): { x: number; y: number } {
  const { camera, plot } = probeOf(view);
  return {
    x: plot.left + plot.width / 2 + (r - camera.centre[0]) * camera.scale,
    y: plot.top + plot.height / 2 - (z - camera.centre[1]) * camera.scale,
  };
}
/** Wait until the map's camera and its plot stand still: a pointer aims by them. */
const settledMap = (view: string): Promise<unknown> => still(() => [probeOf(view).camera, probeOf(view).plot]);
interface Drawn {
  id: string;
  role?: string;
  colour?: string | null;
  points: string;
}

test("test_ver104_f_a_boundary_picked_by_keys_and_by_a_click_is_drawn_picked_and_the_mesh_whole", {
  tags: ["ci"],
}, async () => {
  const view = await opened("conditions");
  const probe = (): ConditionsProbe => probeOf(view);
  const map = (): Arrays => scene<Arrays>("conditions");
  const layers = (): Drawn[] => (map().head as unknown as MapHead).layers as unknown as Drawn[];
  const colours = new Map(layers().map((each) => [each.id, each.colour]));
  const roles = layers()
    .filter((each) => each.id.startsWith("role-"))
    .map((each) => each.id.slice("role-".length));
  answering<{ id: string | null }>(
    "pick",
    ({ id }) => {
      for (const each of layers().filter((one) => one.id.startsWith("role-"))) {
        const here = each.id === `role-${id}`;
        Object.assign(each, { role: here ? "picked" : "boundary", colour: here ? null : colours.get(each.id) });
      }
      for (const row of table("conditions", "roles")) row.pressed = row.id === id;
      return { item: ITEM, field: "boundary_conditions.ground" };
    },
    SHOWN,
  );
  const standsPicked = async (role: string): Promise<void> => {
    await eventually(() => probe().picked).toEqual([`role-${role}`]);
    await found(form("conditions", `[data-table='roles'] [data-row='${role}'] [aria-pressed='true']`));
    await eventually(() => all(form("conditions", "[aria-pressed='true']"))).toHaveLength(1);
  };

  await focused(() => found(".np-map", panel(view)));
  // The keys reach the solids' domains too: the first boundary is chosen.
  let byKeys: string | undefined;
  for (let presses = 0; presses < 12 && byKeys === undefined; presses += 1) {
    await userEvent.keyboard("]]");
    const { chosen } = probe();
    if (chosen?.kind === "pick" && roles.includes(chosen.id ?? "")) byKeys = chosen.id;
  }
  if (byKeys === undefined) throw new Error("no key reaches a boundary");
  await userEvent.keyboard("{Enter}");
  await standsPicked(byKeys);
  await page.quiet();

  // The middle of the longest segment of another boundary.
  const other = roles.find((each) => each !== byKeys) ?? "";
  const points = map().arrays[layers().find((each) => each.id === `role-${other}`)?.points ?? ""].values;
  let [longest, middle]: [number, Point] = [0, [0, 0]];
  for (let k = 0; k + 3 < points.length; k += 4) {
    const [r0, z0, r1, z1] = [...points.slice(k, k + 4)].map(Number);
    const length = Math.hypot(r1 - r0, z1 - z0);
    if (length > longest) [longest, middle] = [length, [(r0 + r1) / 2, (z0 + z1) / 2]];
  }
  await settledMap(view);
  await commands.mouse([{ do: "click", ...pixel(view, middle) }]);
  await standsPicked(other);
  expect(written("pick").map((each) => each.id)).toEqual([byKeys, other]);

  // The mesh takes the regions' place: here a row of cells between two lines of nodes.
  const CELLS = 40;
  answering(
    "set",
    ({ value }) => {
      fieldOf("conditions", "mesh").value = value;
      const { head, arrays } = map();
      const nodes = Array.from({ length: CELLS + 2 }, (_, k) => [Math.floor(k / 2), k % 2]);
      const cells = Array.from({ length: CELLS }, (_, k) => [k, k + 1, k + 2]);
      const kept = layers().filter((each) => !each.id.startsWith("domain-"));
      const mesh = {
        id: "mesh",
        title: "Mesh",
        shown: true,
        kind: "cells",
        points: "mesh.points",
        triangles: "mesh.triangles",
        values: "mesh.values",
        bar: null,
        palette: ["#d9925b"],
        legend: ["Protein"],
        focus: null,
        outlined: null,
        edges: true,
      };
      page.answers[`physics/conditions?model=${NAME}`] = {
        head: { ...head, layers: [mesh, ...kept] },
        arrays: {
          ...arrays,
          "mesh.points": {
            name: "mesh.points",
            dtype: "float32",
            shape: [nodes.length, 2],
            values: new Float32Array(nodes.flat()),
          },
          "mesh.triangles": {
            name: "mesh.triangles",
            dtype: "uint32",
            shape: [CELLS, 3],
            values: new Uint32Array(cells.flat()),
          },
          "mesh.values": {
            name: "mesh.values",
            dtype: "float32",
            shape: [CELLS],
            values: new Float32Array(CELLS),
          },
        },
      };
    },
    SHOWN,
  );
  expect(probe().triangles).toBe(0);
  await pressed(`${field("conditions", "mesh")} .np-Label`);
  await eventually(() => probe().triangles).toBe(CELLS);
  expect(sent()).toEqual([["physics:conditions", "mesh", true]]);
});

test("test_ver104_g_each_written_block_and_each_boundary_condition_is_drawn_with_mathml", async () => {
  const view = await opened("equations");
  const { blocks } = scene<EquationsScene>("equations");
  expect(blocks.length).toBeGreaterThan(0);
  await eventually(() =>
    all(".np-views-equation", panel(view)).map((block) => ({
      id: block.dataset.block,
      mathml: block.querySelectorAll(":scope > .np-views-equation-math math").length,
      errors: block.querySelectorAll(".katex-error, [data-error]").length,
    })),
  ).toEqual(blocks.map(({ id, latex }) => ({ id, mathml: latex === "" ? 0 : 1, errors: 0 })));
  await select("conditions");
  const lines = table("conditions", "roles").flatMap((each) => each.lines);
  const formulas = lines.reduce((sum, line) => sum + Math.floor((line.split("$").length - 1) / 2), 0);
  expect(formulas).toBeGreaterThan(0);
  await eventually(() =>
    all(form("conditions", "[data-table='roles'] .np-Formula")).map((each) => each.querySelectorAll("math").length),
  ).toEqual(Array(formulas).fill(1));
});

test("test_ver129_f_a_terms_chip_writes_the_models_list_and_the_block_is_drawn_without_it", async () => {
  const view = await opened("equations");
  const recorded = scene<EquationsScene>("equations");
  const block = recorded.blocks.find((each) => (each.terms ?? []).some(({ name }) => name === "Advection"));
  const advection = block?.terms?.find(({ name }) => name === "Advection");
  if (block === undefined || advection === undefined) throw new Error("the recorded equations hold no Advection");
  expect(advection.write?.field).toBe("physics.terms");
  answering(
    "set",
    () => {
      const now = structuredClone(recorded);
      for (const each of now.blocks) each.terms = each.terms?.filter(({ name }) => name !== "Advection");
      const out = { ...advection, state: "off" as const, mark: null, why: "Not among this model's terms." };
      now.offers = [{ term: out, latex: "x", goes: "Goes to Nernst–Planck.", package: "nanopnp" }];
      page.answers[`physics/equations?model=${NAME}`] = now;
    },
    WRITTEN,
  );
  await pressed(`[data-view-id='${CSS.escape(view)}'] [data-chip='Advection']`);
  await eventually(() => all("[data-offer]", panel(view)).map((each) => each.dataset.offer)).toEqual(["Advection"]);
  expect(written("set")).toEqual([{ ...recorded.context, ...advection.write }]);
  // A link to the list, as a refusal's, finds a chip that sets it: the list has no field.
  await page.execute("app:suite-study");
  await page.execute("app:show-field", { item: ITEM, path: "physics.terms" });
  await eventually(() => document.activeElement?.closest<HTMLElement>("[data-control]")?.dataset.control).toBe(
    "physics.terms",
  );
});

test("test_ver129_f_a_switchs_reset_sends_its_path_and_leaves_with_the_change", async () => {
  // A reset that sent the switch's other value would leave the default written in the file.
  const recorded = scene<EquationsScene>("equations");
  const changed = (now: EquationsScene, on: boolean): EquationsScene => {
    const flow = now.blocks.flatMap((each) => each.switches ?? []).find((each) => each.switch?.field === FLOW);
    if (!flow?.switch) throw new Error("the recorded equations hold no switch of the flow");
    Object.assign(flow, { state: on ? "on" : "off", write: { field: FLOW, value: !on } });
    Object.assign(flow.switch, on ? { on, changed: null, resets: false } : { on, changed: "value", resets: true });
    return now;
  };
  page.answers[`physics/equations?model=${NAME}`] = changed(structuredClone(recorded), false);
  const view = await opened("equations");
  answering(
    "set",
    () => {
      page.answers[`physics/equations?model=${NAME}`] = changed(structuredClone(recorded), true);
    },
    WRITTEN,
  );
  const at = `[data-view-id='${CSS.escape(view)}'] [data-control='${FLOW}']`;
  await pressed(`${at} [data-reset]`);
  await eventually(() => first(`${at} [data-chip]`).getAttribute("aria-pressed")).toBe("true");
  expect(written("set")).toEqual([{ ...recorded.context, field: FLOW, reset: true }]);
  await eventually(() => all(`${at} [data-reset]`)).toHaveLength(0);
  // The button pressed is gone, so the focus is on the switch it stood beside.
  expect(document.activeElement).toBe(first(`${at} [data-chip]`));
});

// -- (h), (i) Another study, and Exposed --------------------------------------------------------------------------

test("test_ver104_i_a_value_exposed_stands_under_its_leaf_and_is_listed_under_its_label", async () => {
  const LEAF = "temperature_K";
  const LABEL = "Temperature";
  const view = await opened("exposed");
  answering("set", ({ value }) => {
    const rows = table("exposed", "exposed");
    const [first] = rows;
    rows.push(
      JSON.parse(JSON.stringify(first).replaceAll(first.id, String(value)).replaceAll(first.label, LABEL)) as Line,
    );
    fieldOf("exposed", `exposed:${TEMPERATURE}:name`).value = LEAF;
    const choice = fieldOf("exposed", "expose");
    choice.choices = choice.choices?.filter((each) => each.value !== value) ?? null;
    scene<TableScene>("exposed").rows.push([LABEL, LEAF, "298.1", "K", "no limit set"]);
  });
  const listed = (): (string | null)[][] =>
    all("tbody tr", panel(view)).map((row) => [...row.children].map((cell) => cell.textContent));
  const recorded = scene<TableScene>("exposed").rows.length;
  await eventually(listed).toHaveLength(recorded);
  await choose("exposed", "expose", TEMPERATURE);
  const row = form("exposed", `[data-table='exposed'] [data-row='${TEMPERATURE}']`);
  await found(row);
  expect(sent()).toEqual([["physics:exposed", "expose", TEMPERATURE]]);
  await eventually(() => first(`${row} .np-TableLabel`).textContent).toMatch(new RegExp(`^${LABEL}`));
  const name = `${row} [data-field='exposed:${TEMPERATURE}:name'] input`;
  await eventually(() => first<HTMLInputElement>(name).value).toBe(LEAF);
  await eventually(listed).toHaveLength(recorded + 1);
  await eventually(() => listed().find(([label]) => label === LABEL)?.[1]).toBe(LEAF);
});

test("test_ver104_h_another_study_shown_in_changes_the_note_and_each_open_view_reads_again", {
  tags: ["ci"],
}, async () => {
  const other = { ...fieldOf("equations", "shown-in").choices?.[0], value: "other", label: "other" };
  for (const tool of NAMES) fieldOf(tool, "shown-in").choices?.push(other);
  for (const tool of NAMES) await opened(tool);
  await select("equations");
  await page.quiet();
  const status = form("equations", "[data-note='status']");
  // The model's own study says nothing; another study shown in says it is a preview.
  expect(all(status)).toHaveLength(0);
  answering(
    "set",
    ({ value }) => {
      for (const tool of NAMES) {
        fieldOf(tool, "shown-in").value = value;
        sections(tool)[1].notes.push(note("status", null, ["A preview. The study does not change."]));
      }
    },
    SHOWN,
  );
  const revs = NAMES.map((tool) => revision(viewOf(tool)));
  await choose("equations", "shown-in", "other");
  await eventually(() => first(status).textContent).toContain("preview");
  expect(sent()).toEqual([["physics:equations", "shown-in", "other"]]);
  for (const [index, tool] of NAMES.entries())
    await eventually(() => revision(viewOf(tool))).toBeGreaterThan(revs[index]);
});

// -- VER-118 (o) --------------------------------------------------------------------------------------------------

test("test_ver118_o_a_clone_then_its_text_edited_and_left_stand_in_the_copys_own_file", async () => {
  // A clone left naming the shipped set, or a text sent only in part or not at all as the box is left, would each
  // leave the page showing the text typed.
  const COPY = `../../inputs/${SHIPPED}-copy.yaml`;
  const TEXT = `# The set of NaCl.\nname: ${SHIPPED}-copy\nspecies:\n  Na+:\n    z: +1\n`;
  await select("electrolyte");
  const set = sections("electrolyte").find((each) => each.title === "Parameter set") as Section;
  answering("set", ({ action, field: path, value }) => {
    if (action === "clone") {
      const parameters = fieldOf("electrolyte", "electrolyte.parameters");
      parameters.choices?.push({ ...parameters.choices[0], value: COPY, label: `${SHIPPED}-copy` });
      Object.assign(parameters, { value: COPY, changed: "value", resets: true });
      const text = { id: "parameters-text", label: "Text", kind: "code", value: TEXT, lines: 24, accepts: null };
      set.fields.push({ ...fieldOf("electrolyte", "parameters-file"), ...text });
      return;
    }
    fieldOf("electrolyte", path ?? "").value = value;
  });
  await focused(form("electrolyte", "[data-action='clone']"));
  await userEvent.keyboard("{Enter}");
  const box = `${field("electrolyte", "parameters-text")} textarea`;
  await eventually(() => first<HTMLTextAreaElement>(box).value).toBe(TEXT);
  const chosen = `${field("electrolyte", "electrolyte.parameters")} button.np-SelectButton`;
  await eventually(() => first(chosen).textContent).toContain(`${SHIPPED}-copy`);
  const edited = `${TEXT}# Edited in the workbench.\n`;
  await userEvent.fill(await found(box), edited);
  await userEvent.tab();
  await eventually(sent).toEqual([
    ["physics:electrolyte", "clone"],
    ["physics:electrolyte", "parameters-text", edited],
  ]);
  await settled(page);
  await eventually(() => first<HTMLTextAreaElement>(box).value).toBe(edited);
  expect(page.errors).toEqual([]);
});

test("test_ver118_o_a_section_pnp_ns_reads_none_of_shows_its_sentence_folded_and_unfolds_by_a_click", async () => {
  // A section open with its controls on, or folded with no word of why, is the audit's finding.
  await select("electrolyte");
  const section = form("electrolyte", "section[data-folds][aria-label='Corrections']");
  const [said] = sections("electrolyte").find((each) => each.title === "Corrections")?.notes ?? [];
  const sentence = said.lines.join(" ");
  const shown = (): boolean => first(`${section} .np-SectionBody`).checkVisibility();
  await eventually(() => first(section).dataset.folded).toBe("true");
  await eventually(shown).toBe(false);
  await eventually(() => first(section).textContent).toContain(sentence);
  await pressed(`${section} [data-fold]`);
  await eventually(() => first(`${section} [data-fold]`).getAttribute("aria-expanded")).toBe("true");
  await eventually(shown).toBe(true);
  await eventually(() => first(`${section} [data-field='${DIFFUSIVITY}'][data-held]`).checkVisibility()).toBe(true);
  expect(sentence).toBe("pnp-ns reads none of these values. Choose another model in Equations.");
  expect(page.errors).toEqual([]);
});

/** The point inside a ring farthest from its edges, and that distance: a click there lands on no boundary's line. */
function inside(ring: Point[]): { at: Point; depth: number } {
  const edges = ring.map((from, k): [Point, Point] => [from, ring[(k + 1) % ring.length]]);
  const holds = ([r, z]: Point): boolean =>
    edges.filter(([[r0, z0], [r1, z1]]) => z0 > z !== z1 > z && r < r0 + ((z - z0) * (r1 - r0)) / (z1 - z0)).length %
      2 ===
    1;
  const away = ([r, z]: Point): number =>
    Math.min(
      ...edges.map(([[r0, z0], [r1, z1]]) => {
        const length = (r1 - r0) ** 2 + (z1 - z0) ** 2;
        const along = length === 0 ? 0 : ((r - r0) * (r1 - r0) + (z - z0) * (z1 - z0)) / length;
        const t = Math.min(1, Math.max(0, along));
        return Math.hypot(r - r0 - t * (r1 - r0), z - z0 - t * (z1 - z0));
      }),
    );
  const [rs, zs] = [ring.map(([r]) => r), ring.map(([, z]) => z)];
  const between = (of: number[], k: number): number => Math.min(...of) + ((Math.max(...of) - Math.min(...of)) * k) / 40;
  const steps = Array.from({ length: 39 }, (_, k) => k + 1);
  const grid = steps.flatMap((i) => steps.map((j): Point => [between(rs, i), between(zs, j)])).filter(holds);
  const depths = grid.map(away);
  const depth = Math.max(...depths);
  return { at: grid[depths.indexOf(depth)], depth };
}

/** How far inside the protein a click lands, in pixels: twice the reach of a line's pick. */
const CLEAR_OF_LINES_PX = 12;

test("test_ver118_o_a_click_inside_the_protein_shows_its_permittivity_focused_and_its_row_pressed", {
  tags: ["ci"],
}, async () => {
  // A click inside a solid read as the boundary of its name, or one that picks with no field shown, would draw a
  // plausible pick.
  const PROTEIN = "physics.solid_permittivities.protein";
  const view = await opened("conditions");
  answering<{ id: string | null }>(
    "pick",
    ({ id }) => {
      for (const row of table("conditions", "solids")) row.pressed = `solid:${row.id}` === id;
      return id === "solid:protein" ? { item: ITEM, field: PROTEIN } : null;
    },
    SHOWN,
  );
  const { values } = scene<Arrays>("conditions").arrays["domain-protein.ring.0"];
  const ring = Array.from(
    { length: values.length / 2 },
    (_, k): Point => [Number(values[2 * k]), Number(values[2 * k + 1])],
  );
  const { at, depth } = inside(ring);
  // The protein is a thin strip beside the pore: the wheel zooms in on it until a click there is clear of its lines.
  await settledMap(view);
  for (let turns = 0; turns < 20 && depth * probeOf(view).camera.scale < CLEAR_OF_LINES_PX; turns += 1) {
    const { scale } = probeOf(view).camera;
    await commands.mouse([
      { do: "move", ...pixel(view, at) },
      { do: "wheel", dy: -200 },
    ]);
    await eventually(() => probeOf(view).camera.scale).toBeGreaterThan(scale);
    await settledMap(view);
  }
  expect(depth * probeOf(view).camera.scale).toBeGreaterThanOrEqual(CLEAR_OF_LINES_PX);
  await commands.mouse([{ do: "click", ...pixel(view, at) }]);
  await found(form("conditions", "[data-table='solids'] [data-row='protein'][data-pressed]"));
  await eventually(focusedField).toBe(PROTEIN);
  await eventually(() => all(form("conditions", "[data-pressed]"))).toHaveLength(1);
  expect(written("pick").map((each) => each.id)).toEqual(["solid:protein"]);
  expect(page.errors).toEqual([]);
});
