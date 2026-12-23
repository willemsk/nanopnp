// VER-105 (d) to (h) and (j), and VER-118 (n), on the page's side: Continuum's forms, maps, chart and table over the
// recorded charged tube. What a grip, a pick, a build or a check changes of an answer is changed here as the server's
// writes change it, which test_gui_continuum_side.py holds to the library.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent } from "vitest/browser";
import type { MapHead, Marks, PlotScene, TableScene } from "../../src/scenes";
import type { Arrays } from "../../src/workbench-api";
import type { Step } from "../browser";
import { all, eventually, type Field, first, focused, focusedField, found, note, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";

const MODEL = "charged-tube";
const ITEM = `continuum/${MODEL}`;
const TOPIC = "continuum:model";
/** The topic of Mesh's probe, which its marks alone are read again on. */
const MARKS_TOPIC = "continuum:marks";
const STATES = "continuum/states";
const THICKNESS = "geometry.membrane.thickness_nm";
const CENTRE = "geometry.membrane.centre_z_nm";
const RESERVOIR = "geometry.reservoir.radius_nm";
const OFFSET = "charge.exclusion_offset_nm";
const ARC = "numerics.mesh.sizes.arc_nm";
/** The values of each domain, which its form shows first once it is picked. */
const DOMAINS: Record<string, string[]> = {
  protein: [OFFSET],
  membrane: [THICKNESS, CENTRE],
  electrolyte: [RESERVOIR],
};
type Tool = "region" | "mesh" | "exposed";
type Point = [number, number];

const pane = (tool: Tool): string => `continuum/pane?item=${ITEM}&tool=continuum:${tool}`;
const sceneOf = (name: string, tool: Tool): string => `continuum/${name}?model=${MODEL}&tool=${tool}`;

/** The id of a view of `tool`, as the page names it. */
function viewOf(kind: string, read: string, tool: Tool, title: string): string {
  const subject = { item: ITEM, model: MODEL, source: `continuum/${read}`, title: `${title}, ${MODEL}`, tool };
  return `views:${kind}?${Object.entries(subject)
    .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
    .join("&")}`;
}
const REGION = viewOf("map", "region", "region", "Region");
const MESH = viewOf("map", "mesh", "mesh", "Mesh");
const QUALITY = viewOf("plot", "quality", "mesh", "Mesh quality");
const EXPOSED = viewOf("table", "exposed", "exposed", "Exposed values");
const within = (view: string, inner: string): string => `[data-view-id='${view}'] ${inner}`;

const form = (tool: Tool, inner = ""): string => `[data-region='properties'] [data-tool='continuum:${tool}'] ${inner}`;
const field = (tool: Tool, path: string, inner = ""): string => form(tool, `[data-field='${path}'] ${inner}`);
const row = (tool: Tool): string => `[data-tool-row='${ITEM}#continuum:${tool}']`;

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("continuum/charged-tube");
});
beforeEach(async () => {
  await commands.mouse([{ do: "move", x: window.innerWidth - 1, y: window.innerHeight - 1 }]);
  await page.fresh();
  // A pointer that rests on the mesh asks for the value under it.
  page.answers["continuum/value"] = () => ({ value: null, text: "Electrolyte" });
});

// -- What the page reads and writes ---------------------------------------------------------------------------------

const answer = <T>(read: string): T => page.answers[read] as T;
const marksOf = (tool: Tool): Marks => answer<Marks>(sceneOf("marks", tool));
const drawing = (tool: "region" | "mesh"): Arrays => answer<Arrays>(sceneOf(tool, tool));
const head = (tool: "region" | "mesh"): MapHead => drawing(tool).head as unknown as MapHead;
/** The mesh's cells, as the map's layer of them. */
const cells = () => head("mesh").layers.find((each) => each.kind === "cells") as Record<string, unknown>;

interface Row {
  id: string;
  label: string;
  lines: string[];
  fields: Field[];
  pressed: boolean | null;
}
interface Section {
  title: string | null;
  notes: Record<string, unknown>[];
  fields: Field[];
  tables: { id: string; rows: Row[] }[];
  actions: { id: string; label: string }[];
}
const sections = (tool: Tool): Section[] => answer<{ sections: Section[] }>(pane(tool)).sections;
const acting = (tool: Tool): Section => sections(tool).find((each) => each.actions.length > 0) as Section;
const rowsOf = (tool: Tool, id: string): Row[] =>
  (sections(tool).flatMap((each) => each.tables.filter((table) => table.id === id))[0] as { rows: Row[] }).rows;
const fieldOf = (tool: Tool, id: string): Field =>
  sections(tool)
    .flatMap((each) => [...each.fields, ...each.tables.flatMap((table) => table.rows.flatMap((one) => one.fields))])
    .find((each) => each.id === id) as Field;
/** Set what the project's tree says of `tool`. */
const stateOf = (tool: Tool, state: string, word = state): void => {
  answer<Record<string, Record<string, unknown>>>(STATES)[ITEM][`continuum:${tool}`] = { state, word };
};

/** What each write of Continuum named `name` sent, less the project and the model, which each must name. */
function sent(name: string): Record<string, unknown>[] {
  return page.writes
    .filter((each) => each.name === `continuum/${name}`)
    .map(({ values: { root, model, item, ...values } }) => {
      expect(root).toBe("/project");
      expect(item ?? `continuum/${model}`).toBe(ITEM);
      return values;
    });
}
const set = (tool: Tool, values: Record<string, unknown>) => ({ tool: `continuum:${tool}`, ...values });

/** Answer the write `name` as the server does: the answers changed by `change`, then the topics named. */
function answering<V>(name: string, change: (values: V) => unknown, topics = [TOPIC]): void {
  page.answers[`write/continuum/${name}`] = (values: Record<string, unknown>) => {
    const value = change(values as V) ?? null;
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value, topics })]);
  };
}

// -- What a tool shows ----------------------------------------------------------------------------------------------

interface Probe {
  layers: string[];
  picked: string[];
  outlined: number;
  edged: string[];
  places: { label: string; window_nm: number[] }[];
  probes: { r_nm: number; z_nm: number; value: number; text: string }[];
  handles: { id: string; axis: "r" | "z"; at_nm: number; span_nm: Point }[];
  chosen: { kind: string; id: string } | null;
  readout: string;
  camera: { centre: Point; scale: number };
  plot: { left: number; top: number; width: number; height: number };
}
const map = (view: string): Probe => page.probe(view) as unknown as Probe;
/** The map once its camera and its plot stand still: a pointer aims by it. */
async function settledMap(view: string): Promise<Probe> {
  await still(() => [map(view).camera, map(view).plot]);
  return map(view);
}
/** The window's pixel of the point (r, z), in nm. */
function pixel({ camera, plot }: Probe, r: number, z: number): { x: number; y: number } {
  return {
    x: plot.left + plot.width / 2 + (r - camera.centre[0]) * camera.scale,
    y: plot.top + plot.height / 2 - (z - camera.centre[1]) * camera.scale,
  };
}

const boxOf = (view: string): DOMRect =>
  all(`[data-view-id='${view}']`)[0]?.getBoundingClientRect() ?? new DOMRect(Number.NaN, Number.NaN);

/** Show `tool` of the charged tube, its views drawn. */
async function show(tool: Tool): Promise<void> {
  await page.execute("app:show-tool", { item: ITEM, tool: `continuum:${tool}` });
  await found(field(tool, "built-over"));
  if (tool === "exposed") await found(within(EXPOSED, "tbody tr"));
  else {
    const view = tool === "region" ? REGION : MESH;
    await eventually(() => map(view)?.layers ?? []).toEqual(head(tool).layers.map((each) => each.id));
    await eventually(() => map(view).camera?.scale ?? 0).toBeGreaterThan(0);
    // The chart opens under the mesh, whose map then fits its smaller frame.
    if (tool === "mesh") await eventually(() => boxOf(QUALITY).top - boxOf(MESH).bottom).toBeGreaterThanOrEqual(-1);
  }
  await page.quiet();
}

const keys = (text: string): Promise<void> => userEvent.keyboard(text);
async function typed(box: string, text: string): Promise<void> {
  await userEvent.fill(await found<HTMLInputElement>(box), text);
  await keys("{Enter}");
}
async function chosen(box: string, key: string): Promise<void> {
  await pressed(`${box} button.np-SelectButton`);
  await pressed(`[role='option'][data-key='${key}']`);
}
const focusMap = (view: string): Promise<void> => focused(within(view, ".np-map"));
const numberIn = (tool: Tool, path: string): number =>
  Number((all<HTMLInputElement>(field(tool, path, "input"))[0]?.value ?? "").replace("−", "-"));
const selectedRows = (): (string | undefined)[] =>
  all("[role='row'][aria-selected='true'] [data-tool-row]").map((each) => each.dataset.toolRow);

/** Choose the grip `id` by keys. */
async function chooseGrip(id: string): Promise<void> {
  await focusMap(REGION);
  for (let each = 0; each < 12; each += 1) {
    await keys("]");
    if (map(REGION).chosen?.id === id) return;
  }
  throw new Error(`] never chose the grip ${id}`);
}

const domains = (): string[] => map(REGION).layers.filter((each) => each.startsWith("domain-"));

/** Answer each grip's move as the server does: its value written, and the region unbuilt until `rebuilt` builds it. */
function gripping(): { rebuilt: () => void } {
  const built = structuredClone(head("region").layers);
  answering("handle", ({ id, at_nm }: { id: string; at_nm: number }) => {
    const { handles } = marksOf("region") as unknown as { handles: { id: string; at_nm: number }[] };
    const place = (of: string, at: number): void => {
      Object.assign(handles.find((each) => each.id === of) ?? {}, { at_nm: at });
    };
    const hundredth = (value: number): number => Math.round(value * 100) / 100;
    if (id === "reservoir") {
      place("reservoir", at_nm);
      fieldOf("region", RESERVOIR).value = hundredth(at_nm);
    } else if (id === "centre") {
      // The centre's grip stays at z = 0: the membrane is drawn about its own centre.
      const centre = fieldOf("region", CENTRE);
      centre.value = hundredth(Number(centre.value) + at_nm);
    } else {
      place("thickness:cis", Math.abs(at_nm));
      place("thickness:trans", -Math.abs(at_nm));
      fieldOf("region", THICKNESS).value = hundredth(2 * Math.abs(at_nm));
    }
    head("region").layers = built.filter((each) => !each.id.startsWith("domain-") && each.id !== "names");
    stateOf("region", "empty", "not built");
    stateOf("mesh", "empty", "not built");
  });
  return {
    rebuilt() {
      head("region").layers = structuredClone(built);
      stateOf("region", "built");
      page.changed(TOPIC);
    },
  };
}

/** Wait for the map and the row once a grip's move unbuilt the region, then once it is built again. */
async function rebuild(grips: { rebuilt: () => void }): Promise<void> {
  await found(`${row("region")}[data-state='empty']`);
  await eventually(domains).toEqual([]);
  await page.quiet();
  grips.rebuilt();
  await found(`${row("region")}[data-state='built']`);
  await eventually(domains).toEqual(["domain-protein", "domain-membrane", "domain-electrolyte"]);
}

// -- The region -----------------------------------------------------------------------------------------------------

test("test_ver105_d_a_grip_stepped_by_keys_and_one_dragged_write_their_values_and_rebuild_the_region", {
  tags: ["ci"],
}, async () => {
  const grips = gripping();
  await show("region");
  await chooseGrip("thickness:cis");
  await keys("{Shift>}{ArrowUp}{/Shift}{ArrowUp}");
  await eventually(() => sent("handle").at(-1)).toEqual({ tool: "region", id: "thickness:cis", at_nm: 1.51 });
  await eventually(() => numberIn("region", THICKNESS)).toBe(3.02);
  await rebuild(grips);

  // The first view frames the pore: choosing the reservoir's grip brings it in, Escape leaves it.
  await chooseGrip("reservoir");
  await keys("{Escape}");
  const drawn = await settledMap(REGION);
  const grip = drawn.handles.find((each) => each.id === "reservoir") as Probe["handles"][number];
  // Pressed off z = 0, where the membrane centre's grip ends on the reservoir's edge.
  const along = grip.span_nm[0] + 0.75 * (grip.span_nm[1] - grip.span_nm[0]);
  const from = pixel(drawn, grip.at_nm, along);
  expect(from.x).toBeGreaterThan(drawn.plot.left);
  expect(from.x).toBeLessThan(drawn.plot.left + drawn.plot.width);
  const before = sent("handle").length;
  const steps: Step[] = [
    { do: "move", ...from },
    { do: "down" },
    { do: "move", ...pixel(drawn, grip.at_nm - 2.5, along), steps: 8 },
    { do: "up" },
  ];
  await commands.mouse(steps);
  await eventually(() => sent("handle").length).toBe(before + 1);
  const { id, at_nm: dragged } = sent("handle").at(-1) as { id: string; at_nm: number };
  expect(id).toBe("reservoir");
  // The place sent is in hundredths, within two pixels of the pointer's.
  expect(Math.abs(dragged * 100 - Math.round(dragged * 100))).toBeLessThan(1e-9);
  expect(Math.abs(dragged - (grip.at_nm - 2.5))).toBeLessThanOrEqual(2 / drawn.camera.scale);
  await eventually(() => numberIn("region", RESERVOIR)).toBe(dragged);
  await rebuild(grips);
  expect(page.errors).toEqual([]);
});

/** Answer a domain's pick as the server does: again, it is unpicked. */
function picking(): void {
  const [every] = structuredClone(sections("region").filter((each) => each.fields.some(({ id }) => id === "domain")));
  const at = sections("region").findIndex((each) => each.fields.some(({ id }) => id === "domain"));
  let held = 1;
  let now: string | null = null;
  answering("pick", ({ id }: { id: string | null }) => {
    now = id === null || id === now ? null : id;
    for (const layer of head("region").layers)
      if (layer.kind === "regions") Object.assign(layer, { role: layer.pick === now ? "picked" : "domain" });
    const [domain, ...values] = structuredClone(every.fields);
    const parts = [{ ...every, fields: [{ ...domain, value: now ?? "all" }, ...(now === null ? values : [])] }];
    if (now !== null) {
      const own = DOMAINS[now];
      const title = `${now[0].toUpperCase()}${now.slice(1)}`;
      const first = own.map((path) => values.find((each) => each.id === path) as Field);
      parts.push({ ...every, title, fields: first });
      parts.push({ ...every, title: "Other values", fields: values.filter((each) => !own.includes(each.id)) });
    }
    sections("region").splice(at, held, ...parts);
    held = parts.length;
    return now ?? "";
  });
}
/** The case paths of the region's form, in its order. */
const pathsShown = (): (string | undefined)[] =>
  all(form("region", "[data-field]"))
    .map((each) => each.dataset.field)
    .filter((each) => each !== "built-over" && each !== "domain");

/** How far from a grip a click lands, in pixels: twice the reach of one. */
const CLEAR_PX = 12;

test("test_ver105_e_a_domain_picked_by_keys_and_by_a_click_is_drawn_picked_its_values_first", {
  tags: ["ci"],
}, async () => {
  picking();
  await show("region");
  await focusMap(REGION);
  for (let each = 0; each < 12 && map(REGION).chosen?.kind !== "pick"; each += 1) await keys("]");
  const byKeys = map(REGION).chosen;
  expect(byKeys).toMatchObject({ kind: "pick", id: "protein" });
  await keys("{Enter}");
  await eventually(() => map(REGION).picked).toEqual(["domain-protein"]);
  await eventually(pathsShown).toEqual([OFFSET, THICKNESS, CENTRE, RESERVOIR]);
  await keys("{Escape}");

  // A point well inside the membrane, between its centre's grip and its cis face's: a click within reach of either
  // moves it, so the wheel zooms in on the point first.
  const quarter = Number(fieldOf("region", THICKNESS).value) / 4;
  let drawn = await settledMap(REGION);
  await commands.mouse([{ do: "move", ...pixel(drawn, 5, quarter) }]);
  while (quarter * drawn.camera.scale < CLEAR_PX) {
    const { scale } = drawn.camera;
    await commands.mouse([{ do: "wheel", dy: -200 }]);
    await eventually(() => map(REGION).camera.scale).toBeGreaterThan(scale);
    drawn = await settledMap(REGION);
  }
  await commands.mouse([{ do: "click", ...pixel(drawn, 5, quarter) }]);
  await eventually(() => map(REGION).picked).toEqual(["domain-membrane"]);
  await eventually(pathsShown).toEqual([THICKNESS, CENTRE, RESERVOIR, OFFSET]);
  await eventually(() => all(field("region", "domain", "button.np-SelectButton"))[0]?.textContent).toContain(
    "Membrane",
  );
  expect(sent("pick")).toEqual([
    { tool: "region", id: "protein" },
    { tool: "region", id: "membrane" },
  ]);
  expect(sent("handle")).toEqual([]);
  expect(page.errors).toEqual([]);
});

test("test_ver118_n_the_membrane_centre_grip_stepped_twice_by_keys_writes_the_centre_plus_both_steps", async () => {
  // The grip stands at z = 0 whatever the centre: a step sent from the step before, not from the grip's place, adds
  // the first step twice.
  const grips = gripping();
  await show("region");
  await chooseGrip("centre");
  await keys("{ArrowUp}");
  await keys("{ArrowUp}");
  await eventually(() => numberIn("region", CENTRE)).toBe(0.02);
  expect(sent("handle")).toEqual(Array(2).fill({ tool: "region", id: "centre", at_nm: 0.01 }));
  await rebuild(grips);
  await eventually(() => numberIn("region", CENTRE)).toBe(0.02);
  expect(page.errors).toEqual([]);
});

test("test_ver105_j_a_blocked_builds_link_shows_its_field_and_the_full_message_unfolds", { tags: ["ci"] }, async () => {
  const title = "The pore reaches outside the reservoir";
  const detail =
    "Stage 5 junction gate, profile inside the reservoir: a vertex 6.7082 nm from the origin, at (r, z) = " +
    "(6.0000, 3.0000) nm. The gate asks for a distance below the reservoir radius 6 nm.";
  const like = acting("region").actions[0];
  const link = { ...like, id: "show", label: "Reservoir radius", primary: false, field: RESERVOIR };
  const refusal = note("refusal", title, ["The reservoir radius is 6 nm."], {
    tone: "error",
    verdict: true,
    detail: [detail],
    actions: [link, { ...like, id: "dismiss", label: "Dismiss", primary: false }],
  });
  answering("set", ({ action, value }: { action?: string; value?: string }) => {
    if (action === "build") {
      for (const tool of ["region", "mesh"] as const) {
        acting(tool).notes.push(structuredClone(refusal));
        stateOf(tool, "blocked");
      }
    } else if (action === "dismiss") {
      for (const tool of ["region", "mesh"] as const) {
        acting(tool).notes = acting(tool).notes.filter((each) => each.id !== "refusal");
        stateOf(tool, "empty", "not built");
      }
    } else fieldOf("region", RESERVOIR).value = Number(value);
  });
  await show("region");
  await typed(field("region", RESERVOIR, "input"), "6");
  await eventually(() => sent("set")).toEqual([set("region", { field: RESERVOIR, value: "6" })]);
  await pressed("[data-region='properties'] .np-Footer[data-tool='continuum:region'] button[data-action='build']");
  await found(`${row("region")}[data-state='blocked']`);
  await show("mesh");
  await pressed(form("mesh", `[data-note='refusal'] [data-field-link='${RESERVOIR}']`));
  await eventually(focusedField).toBe(RESERVOIR);
  await eventually(selectedRows).toEqual([`${ITEM}#continuum:region`]);
  const shown = form("region", "[data-note='refusal']");
  await eventually(() => first(`${shown} .np-FormNoteTitle`).textContent).toBe(`Error: ${title}`);
  const message = (): HTMLElement => first(`${shown} details p`);
  await eventually(() => message().checkVisibility()).toBe(false);
  await pressed(`${shown} details summary`);
  await eventually(() => message().checkVisibility()).toBe(true);
  await eventually(() => message().textContent).toBe(detail);
  await pressed(`${shown} [data-action='dismiss']`);
  await eventually(() => all(shown).length).toBe(0);
  expect(sent("set").slice(1)).toEqual([set("region", { action: "build" }), set("region", { action: "dismiss" })]);
  expect(page.errors).toEqual([]);
});

// -- The mesh -------------------------------------------------------------------------------------------------------

/** The elements whose SICN the map draws from `low` up to `high`, the last bar with its end: the mesh's own corners. */
function inBand(low: number, high: number): number[] {
  const { arrays } = drawing("mesh");
  const points = arrays[cells().points as string].values as ArrayLike<number>;
  const corners = arrays[cells().triangles as string].values as ArrayLike<number>;
  const at = (k: number): Point => [points[2 * corners[k]], points[2 * corners[k] + 1]];
  const inside: number[] = [];
  for (let k = 0; k < corners.length / 3; k += 1) {
    const [a, b, c] = [at(3 * k), at(3 * k + 1), at(3 * k + 2)];
    const area = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2;
    const squares = [
      [a, b],
      [b, c],
      [c, a],
    ].reduce((sum, [p, q]) => sum + (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2, 0);
    const sicn = (4 * Math.sqrt(3) * area) / squares;
    if (sicn >= low && (sicn < high || high === 1)) inside.push(k);
  }
  return inside;
}

/** Outline the elements of the bar `key`, `sicn:<low>,<high>`, and press its row, as the server does. */
function band(key: string): number {
  const [low, high] = key.replace("sicn:", "").split(",").map(Number);
  const values = new Uint32Array(inBand(low, high));
  const name = "mesh.outlined";
  drawing("mesh").arrays[name] = { name, key: name, dtype: "uint32", shape: [values.length], values };
  Object.assign(cells(), { outlined: name });
  for (const each of rowsOf("mesh", "bands")) each.pressed = each.id === key;
  return values.length;
}

test("test_ver105_f_a_part_drawn_and_sized_in_its_row_a_band_outlined_and_the_histogram_tabled", {
  tags: ["ci"],
}, async () => {
  let outlined = 0;
  answering("set", ({ action, field: id, value }: { action?: string; field?: string; value?: unknown }) => {
    if (action === "pick:arc") {
      const line = head("mesh").layers.find((each) => each.id === "reservoir");
      head("mesh").layers.push({ ...line, id: "part", title: "Outer boundary", role: "picked" } as never);
      const [arc] = rowsOf("mesh", "parts").filter((each) => each.id === "arc");
      arc.pressed = true;
    } else if (action?.startsWith("band:")) outlined = band(action.replace("band:", ""));
    else if (id !== undefined) fieldOf("mesh", id).value = id === ARC ? Number(value) : value;
  });
  await show("mesh");
  const arc = form("mesh", "[data-table='parts'] [data-row='arc']");
  await pressed(`${arc} [aria-pressed]`);
  await found(`${arc} [aria-pressed='true']`);
  await eventually(() => map(MESH).picked).toEqual(["part"]);
  await typed(`${arc} [data-field='${ARC}'] input`, "20");
  await eventually(() => sent("set").at(-1)).toEqual(set("mesh", { field: ARC, value: "20" }));
  await chosen(field("mesh", "colour"), "sicn");
  await eventually(() => sent("set").at(-1)).toEqual(set("mesh", { field: "colour", value: "sicn" }));

  const counts = rowsOf("mesh", "bands").map((each) => Number.parseInt(each.lines[0], 10));
  const most = rowsOf("mesh", "bands")[counts.indexOf(Math.max(...counts))];
  expect(most.id).toMatch(/^sicn:/);
  await pressed(form("mesh", `[data-table='bands'] [data-row='${most.id}'] [aria-pressed]`));
  await eventually(() => sent("set").at(-1)).toEqual(set("mesh", { action: `band:${most.id}` }));
  await eventually(() => outlined).toBe(Math.max(...counts));
  await eventually(() => map(MESH).outlined).toBe(outlined);

  await pressed(`[role='tab'][title='Mesh quality, ${MODEL}']`);
  await pressed(within(QUALITY, ".np-views-strip button[data-tool='table']"));
  // SICN's and gamma's steps and bars stand at their own x: each point is a row, named by its series, and SICN's bars
  // hold the counts.
  const plot = answer<PlotScene>(sceneOf("quality", "mesh"));
  const rows = (): HTMLElement[] => all(within(QUALITY, ".np-views-plot-table tbody tr"));
  await eventually(() => rows().length).toBe(plot.table?.rows.length);
  const bars = plot.series.find((each) => each.id === "bars-sicn")?.label;
  const tabled = (): number[] =>
    rows()
      .map((each) => all<HTMLTableCellElement>("td", each))
      .filter(([series]) => series.textContent === bars)
      .map((each) => Number(each[2].dataset.value));
  await eventually(tabled).toEqual(counts);
  expect(page.errors).toEqual([]);
});

test("test_ver105_g_a_probe_placed_by_keys_says_its_elements_sicn_and_gamma_as_the_stored_mesh", async () => {
  // The element and its two qualities are the server's: the page places the probe where its cross stands, says the
  // answer's words, and draws the value of the quality the elements are coloured by.
  const said = "Element 123: SICN 0.988, gamma 0.987";
  const value = { sicn: 0.988240572219931, gamma: 0.9870110223 };
  answering(
    "probe",
    ({ r_nm, z_nm }: { r_nm: number; z_nm: number }) => {
      marksOf("mesh").probes = [{ r_nm, z_nm, value: value.sicn, text: said }];
    },
    [MARKS_TOPIC],
  );
  answering("set", ({ value: colour }: { value: "sicn" | "gamma" }) => {
    fieldOf("mesh", "colour").value = colour;
    for (const probe of marksOf("mesh").probes) probe.value = value[colour];
  });
  await show("mesh");
  // The focused map's readout takes a line more, and the map fits the frame that is left.
  await focusMap(MESH);
  const { centre } = (await settledMap(MESH)).camera;
  await keys("p");
  for (let each = 0; each < 3; each += 1) await keys("{Shift>}{ArrowRight}{/Shift}");
  await keys("{ArrowUp}");
  await keys("{Enter}");
  await eventually(() => map(MESH).probes.length).toBe(1);
  await page.quiet();
  const [placed] = map(MESH).probes;
  expect(placed.text).toBe(said);
  expect(placed.value).toBe(value.sicn);
  // Three coarse steps right and one fine step up from the map's middle, in hundredths.
  expect(Math.abs(placed.r_nm - centre[0] - 0.3)).toBeLessThanOrEqual(0.005 + 1e-9);
  expect(Math.abs(placed.z_nm - centre[1] - 0.01)).toBeLessThanOrEqual(0.005 + 1e-9);
  expect(sent("probe")).toEqual([{ tool: "mesh", r_nm: placed.r_nm, z_nm: placed.z_nm }]);
  await eventually(() => map(MESH).readout).toContain(said);
  await chosen(field("mesh", "colour"), "gamma");
  await eventually(() => map(MESH).probes[0]?.value).toBe(value.gamma);
  await eventually(() => map(MESH).probes[0]?.text).toBe(said);
  expect(page.errors).toEqual([]);
});

test("test_ver124_c_a_probe_reads_the_marks_alone_again_and_a_change_of_the_scene_no_array_the_map_holds", async () => {
  answering(
    "probe",
    ({ r_nm, z_nm }: { r_nm: number; z_nm: number }) => {
      marksOf("mesh").probes = [{ r_nm, z_nm, value: 0.9, text: "Element 7" }];
    },
    [MARKS_TOPIC],
  );
  await show("mesh");
  await focusMap(MESH);
  await settledMap(MESH);
  await page.quiet();
  page.asked.length = 0;
  await keys("p{Enter}");
  await eventually(() => map(MESH).probes.length).toBe(1);
  await page.quiet();
  expect(page.asked.filter((each) => !each.startsWith("continuum/value?"))).toEqual([
    `continuum/marks?model=${MODEL}&tool=mesh`,
  ]);
  // The element outlined is a new array, and the scene's one: the mesh's own stay with the map.
  const scene = sceneOf("mesh", "mesh");
  const held = Object.keys(drawing("mesh").arrays).sort();
  const outlined = band("sicn:0.9,1.0");
  expect(outlined).toBeGreaterThan(0);
  page.changed(TOPIC);
  await eventually(() => map(MESH).outlined).toBe(outlined);
  expect(held).toContain("mesh.triangles");
  expect(page.leftOut.get(scene)?.sort()).toEqual(held);
  expect(page.errors).toEqual([]);
});

test("test_ver118_n_mesh_quality_opens_under_mesh_and_its_last_sicn_bar_entered_outlines_its_elements", async () => {
  // A plot opened as a tab hides the map it outlines on; a bar's key of the wrong measure or ends outlines elements of
  // another bar, which the map would still draw as plausible.
  let outlined = 0;
  answering("band", ({ key }: { key: string }) => {
    outlined = band(key);
    return true;
  });
  await show("mesh");
  await eventually(() => boxOf(QUALITY).top - boxOf(MESH).bottom).toBeGreaterThanOrEqual(-1);
  await eventually(() => boxOf(QUALITY).left - boxOf(MESH).right).toBeLessThan(0);
  const plot = answer<PlotScene>(sceneOf("quality", "mesh"));
  expect(plot.series[1].id).toBe("bars-sicn");
  await focused(within(QUALITY, "[role='application']"));
  // From no point, down reaches the second series, SICN's bars, and End its last bar.
  await keys("{ArrowDown}{End}{Enter}");
  const key = "sicn:0.9,1.0";
  await eventually(() => sent("band")).toEqual([{ tool: "mesh", key }]);
  await eventually(() => map(MESH).outlined).toBe(outlined);
  expect(outlined).toBeGreaterThan(0);
  await found(form("mesh", `[data-table='bands'] [data-row='${key}'] [aria-pressed='true']`));
  expect(page.errors).toEqual([]);
});

test("test_ver118_n_the_edges_check_pressed_by_keys_hides_and_shows_the_cells_edges", { tags: ["ci"] }, async () => {
  // A check that writes but leaves the cells' edges drawn, or one that cannot draw them again.
  answering("edges", () => {
    const edges = !cells().edges;
    Object.assign(cells(), { edges });
    const [check] = head("mesh").choosers as unknown as { checked: string[] }[];
    check.checked = edges ? ["edges"] : [];
    return true;
  });
  await show("mesh");
  const check = within(MESH, "[data-chooser='edges:edges']");
  const edged = (): string[] => map(MESH).edged;
  await eventually(edged).toEqual(["mesh"]);
  for (const [drawn, on] of [
    [[], "false"],
    [["mesh"], "true"],
  ] as const) {
    await focused(check);
    await keys("{Enter}");
    await eventually(edged).toEqual(drawn);
    await eventually(() => first(check).getAttribute("aria-pressed")).toBe(on);
  }
  expect(sent("edges")).toEqual(Array(2).fill({ key: "edges" }));
  expect(page.errors).toEqual([]);
});

/** Zoom to the place `label` by the map's own list; return the map once it stands still, and the place's window. */
async function zoomTo(view: string, label: string): Promise<[Probe, number[]]> {
  await eventually(() => map(view).places.map((each) => each.label)).toContain(label);
  const place = map(view).places.find((each) => each.label === label);
  const list = await found<HTMLSelectElement>(within(view, "select[data-places]"));
  await userEvent.selectOptions(list, label);
  await eventually(() => map(view).readout).toBe(`Zoomed to ${label}.`);
  return [await settledMap(view), place?.window_nm ?? []];
}
/** Hold the camera to the window as a map frames one: a window right of the axis is drawn from its left edge. */
function expectFit({ camera, plot }: Probe, [r0, r1, z0, z1]: number[]): void {
  const scale = Math.min(plot.width / (r1 - r0), plot.height / (z1 - z0));
  const centre = r0 >= 0 ? r0 + plot.width / (2 * camera.scale) : (r0 + r1) / 2;
  const pixels = 0.5 / camera.scale;
  expect(Math.abs(camera.scale / scale - 1)).toBeLessThanOrEqual(1e-3);
  expect(Math.abs(camera.centre[0] - centre)).toBeLessThanOrEqual(pixels);
  expect(Math.abs(camera.centre[1] - (z0 + z1) / 2)).toBeLessThanOrEqual(pixels);
}

test("test_ver118_n_zoom_to_the_worst_element_and_the_whole_region_fit_the_servers_windows", async () => {
  // A place fitted by the page's own window, or the worst element of another ranking, frames elements the user did not
  // ask for.
  await show("mesh");
  const [worst] = rowsOf("mesh", "worst");
  const [onMesh, worstWindow] = await zoomTo(MESH, `Worst element 1: ${worst.id.replace("element-", "")}`);
  expect(worstWindow).toEqual(head("mesh").places?.[0].window_nm);
  expectFit(onMesh, worstWindow);
  await show("region");
  const [onRegion, whole] = await zoomTo(REGION, "Whole region");
  const radius = Number(fieldOf("region", RESERVOIR).value);
  expect(whole).toEqual([0, radius, -radius, radius]);
  expectFit(onRegion, whole);
  expect(page.errors).toEqual([]);
});

async function namesStay(tool: Tool, view: string): Promise<void> {
  // A name kept at its own point runs out over the key as the map zooms in, its leader across the elements past the
  // map's edge.
  await show(tool);
  const names = (): HTMLElement[] => all(within(view, ".np-map-label"));
  await eventually(() => names().length).toBe(3);
  await focusMap(view);
  // Zoomed about the map's middle, past the protein: the membrane and the electrolyte are left.
  await keys("+++");
  // A step short of the reservoir's edge at the map's left one the panning ends: past it no domain is in view.
  const edge = Number(fieldOf("region", RESERVOIR).value) - 2;
  let steps = 0;
  for (let atEdge = false; steps < 14 && !atEdge; steps += 1) {
    await keys("{ArrowRight}");
    const { camera, plot } = await settledMap(view);
    // How far a name or a leader runs out over the frame: they are drawn a frame after the camera moves.
    await eventually(() => {
      const frame = first(within(view, ".np-map-frame")).getBoundingClientRect();
      if (names().length === 0) throw new Error("the map draws no name");
      return Math.max(
        ...[...names(), ...document.querySelectorAll(within(view, ".np-map-leader"))]
          .map((each) => each.getBoundingClientRect())
          .flatMap((box) => [
            frame.left - box.left,
            box.right - frame.right,
            frame.top - box.top,
            box.bottom - frame.bottom,
          ]),
      );
    }).toBeLessThanOrEqual(1);
    // A step pans a tenth of the map.
    atEdge = camera.centre[0] - (0.4 * plot.width) / camera.scale >= edge;
  }
  expect(steps).toBeGreaterThan(5);
  const said = (domain: string) => names().filter((each) => each.textContent?.includes(domain));
  await eventually(() => [said("Protein").length, said("Membrane").length]).toEqual([0, 1]);
  expect(page.errors).toEqual([]);
}
test("test_a_zoomed_maps_names_stay_in_its_frame_on_the_domains_in_view", { tags: ["ci"] }, () =>
  namesStay("region", REGION),
);
test("test_a_zoomed_maps_names_stay_in_its_frame_on_the_domains_in_view_mesh", { tags: ["ci"] }, () =>
  namesStay("mesh", MESH),
);

test("test_ver118_n_mesh_parts_is_one_table_whose_groups_fold_and_unfold_by_keys", async () => {
  // Three tables, or a group header that folds another group's rows.
  await show("mesh");
  const table = form("mesh", "[data-table='parts']");
  const groups = () =>
    all(`${table} [data-group]`).map((group) => ({
      group: group.dataset.group,
      expanded: all("[data-fold]", group)[0].getAttribute("aria-expanded"),
      rows: all("[data-row]", group).filter((each) => each.offsetParent !== null).length,
    }));
  const opened = await still(groups);
  expect(all(form("mesh", "[data-table^='parts']")).length).toBe(1);
  expect(opened.map((each) => each.group)).toEqual(["Domains", "Boundaries", "Global"]);
  for (const each of opened) {
    expect(each.expanded).toBe("true");
    expect(each.rows).toBeGreaterThan(0);
  }
  await focused(`${table} [data-group='Boundaries'] [data-fold]`);
  await keys("{Enter}");
  await eventually(groups).toEqual(
    opened.map((each) => (each.group === "Boundaries" ? { ...each, expanded: "false", rows: 0 } : each)),
  );
  await keys("{Enter}");
  await eventually(groups).toEqual(opened);
  expect(page.errors).toEqual([]);
});

// -- The exposed values ---------------------------------------------------------------------------------------------

test("test_ver105_h_a_value_exposed_stands_under_its_leaf_and_is_listed_under_its_label", async () => {
  const label = "Membrane thickness";
  const leaf = "thickness_nm";
  answering("set", ({ value: path }: { value: string }) => {
    const rows = rowsOf("exposed", "exposed");
    const text = JSON.stringify(rows[0])
      .replaceAll("numerics.mesh.size_scale", path)
      .replaceAll("size_scale", leaf)
      .replaceAll("Size scale", label);
    rows.push(JSON.parse(text) as Row);
    answer<TableScene>(sceneOf("exposed", "exposed")).rows.push([label, leaf, "2.8", "nm", "from 0"]);
  });
  await show("exposed");
  await chosen(field("exposed", "expose"), THICKNESS);
  await eventually(() => sent("set")).toEqual([set("exposed", { field: "expose", value: THICKNESS })]);
  const exposed = form("exposed", `[data-table='exposed'] [data-row='${THICKNESS}']`);
  await eventually(() => first(`${exposed} .np-TableLabel`).textContent).toMatch(new RegExp(`^${label}`));
  const name = `${exposed} [data-field='exposed:${THICKNESS}:name'] input`;
  await eventually(() => first<HTMLInputElement>(name).value).toBe(leaf);
  const listed = (): (string | null)[][] =>
    all(within(EXPOSED, "tbody tr")).map((each) => [...each.children].map((cell) => cell.textContent));
  await eventually(() => listed().filter(([first]) => first === label)).toEqual([[label, leaf, "2.8", "nm", "from 0"]]);
  expect(page.errors).toEqual([]);
});
