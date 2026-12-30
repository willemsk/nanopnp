// VER-107 (b) to (l), VER-116 (r) and VER-117 (k) to (o), on the page's side: Meso's forms, its molecule, map and
// tables over the recorded pore. The recorded server shows *Density*; what another tool, a pick or a held edit changes
// of an answer is changed here as the server's writes change it, which test_gui_meso_side.py holds to the library.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent } from "vitest/browser";
import type { MapHead, Marks, MoleculeScene, TableScene } from "../../src/scenes";
import type { Arrays } from "../../src/workbench-api";
import { clipboard, type Step } from "../browser";
import {
  all,
  eventually,
  type Field,
  first,
  focused,
  focusedField,
  found,
  nameOf,
  note,
  pressed,
} from "../frame/frame";
import { type OpenPage, openPage } from "../page";
import { csvRows, shot, still } from "../views/helpers";

const MODEL = "pore";
const ITEM = `continuum/${MODEL}`;
const TOOLS = ["density", "outline", "charge"] as const;
type Tool = (typeof TOOLS)[number];
type Point = [number, number];

const SCENE = `meso/scene?model=${MODEL}`;
const MAP = `meso/map?model=${MODEL}`;
const MARKS = `meso/marks?model=${MODEL}`;
const RESIDUES = `meso/residues?model=${MODEL}`;
const VERTICES = `meso/vertices?model=${MODEL}`;
const STATES = "meso/states";
const pane = (tool: Tool): string => `meso/pane?item=${ITEM}&tool=meso:${tool}`;

/** The topics Meso's server names: a model's file, what is shown, the vertex chosen, and the layers Molecular sets. */
const FILE = "continuum:model";
const LOOK = "meso:look";
const CHOSEN = "meso:chosen";
const LAYERS = "molecular:layers";

/** The id of a view every Meso tool opens, as the page names it. */
function viewOf(kind: string, read: string, title: string): string {
  const subject = { item: ITEM, model: MODEL, source: `meso/${read}`, title: `${title}, ${MODEL}` };
  return `views:${kind}?${Object.entries(subject)
    .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
    .join("&")}`;
}
const STRUCTURE_VIEW = viewOf("molecule", "scene", "Structure");
const MAP_VIEW = viewOf("map", "map", "Map");
const RESIDUES_VIEW = viewOf("table", "residues", "Residues");
const VERTICES_VIEW = viewOf("table", "vertices", "Vertices");
const within = (view: string, inner: string): string => `[data-view-id='${view}'] ${inner}`;

const form = (tool: Tool, inner = ""): string => `[data-region='properties'] [data-tool='meso:${tool}'] ${inner}`;
const field = (tool: Tool, path: string, inner = ""): string => form(tool, `[data-field='${path}'] ${inner}`);
const action = (tool: Tool, id: string): string => form(tool, `button[data-action='${id}']`);
const row = (tool: Tool): string => `[data-tool-row='${ITEM}#meso:${tool}']`;

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("meso/pore");
});
beforeEach(async () => {
  await commands.mouse([{ do: "move", x: window.innerWidth - 1, y: window.innerHeight - 1 }]);
  await page.fresh();
  // A pointer that rests on the map asks for the value under it.
  page.answers["meso/value"] = () => ({ value: null, text: "No value here." });
});

// -- What the page reads and writes ---------------------------------------------------------------------------------

const answer = <T>(read: string): T => page.answers[read] as T;
const marks = (): Marks => answer<Marks>(MARKS);
const residues = (): TableScene => answer<TableScene>(RESIDUES);
const scene = (): MoleculeScene => answer<MoleculeScene>(SCENE);
const head = (): MapHead => answer<Arrays>(MAP).head as unknown as MapHead;

interface Section {
  title: string | null;
  notes: Record<string, unknown>[];
  fields: Field[];
  tables: { id: string; rows: { id: string; label: string; lines: string[]; fields: Field[] }[] }[];
  actions: { id: string; label: string; held: string | null }[];
}
const sections = (tool: Tool): Section[] => answer<{ sections: Section[] }>(pane(tool)).sections;
/** The outline's section for an edit, the last before *Record*. */
const editSection = (): Section => sections("outline").at(-2) as Section;
/** The section of a tool's form that holds the action `id`, and that of a field. */
const acting = (tool: Tool, id: string): Section =>
  sections(tool).find((each) => each.actions.some((one) => one.id === id)) as Section;
const fieldOf = (tool: Tool, id: string): Field =>
  sections(tool)
    .flatMap((each) => [...each.fields, ...each.tables.flatMap((table) => table.rows.flatMap((one) => one.fields))])
    .find((each) => each.id === id) as Field;

/** What each write of Meso named `name` sent, less the project and the model, which each must name. */
function sent(name: string): Record<string, unknown>[] {
  return page.writes
    .filter((each) => each.name === `meso/${name}`)
    .map(({ values: { root, model, item, ...values } }) => {
      expect(root).toBe("/project");
      expect(item ?? `continuum/${model}`).toBe(ITEM);
      return values;
    });
}
/** The values and the actions sent from the forms. */
const set = (tool: Tool, values: Record<string, unknown>) => ({ tool: `meso:${tool}`, ...values });

/** Answer the write `name` as the server does: the answers changed by `change`, then the topics named. */
function answering(
  name: string,
  change: (values: Record<string, never>) => unknown,
  topics: string[] | ((values: Record<string, never>) => string[]) = [LOOK],
): void {
  page.answers[`write/${name}`] = (values: Record<string, unknown>) => {
    const value = change(values as Record<string, never>) ?? null;
    const named = typeof topics === "function" ? topics(values as Record<string, never>) : topics;
    queueMicrotask(() => page.changed(...named));
    return new Blob([JSON.stringify({ value, topics: named })]);
  };
}

// -- What each tool shows -------------------------------------------------------------------------------------------

/** Add a line to the map's scene through `points`, as the server names and places one. */
function line(id: string, title: string, points: Point[], role = id): void {
  const { arrays } = answer<Arrays>(MAP);
  const name = `${id}.points`;
  arrays[name] = {
    name,
    key: name,
    dtype: "float32",
    shape: [points.length, 2],
    values: new Float32Array(points.flat()),
  };
  const [like] = head().layers.filter((each) => each.kind === "lines");
  head().layers.push({ ...like, id, title, points: name, role, pick: null } as typeof like);
}
/** Name the map's picture as `id`, the picture another tool draws. */
function pictured(id: string): void {
  const picture = head().layers.find((each) => each.kind === "grid");
  Object.assign(picture ?? {}, { id });
}

/** An outline of twelve vertices about the pore's wall, in nm, as an edit of it holds one. */
const LOOP: Point[] = [
  [3.64, -2.25],
  [2.94, -1.95],
  [2.81, -1.77],
  [2.99, -1.52],
  [3.12, 0.1],
  [3.26, 0.84],
  [3.7, 1.45],
  [4.04, 1.97],
  [4.57, 1.56],
  [5.02, 1],
  [4.28, 0.47],
  [3.86, -0.87],
];

/** The pore's charged residues, a copy's charge each, as *Charge map* lists them. */
const CHARGED: [string, string, string][] = [
  ["A:100", "LEU", "1 e"],
  ["A:102", "ASP", "−1 e"],
  ["A:103", "GLU", "−1 e"],
  ["A:106", "GLU", "−1 e"],
  ["A:107", "LYS", "1 e"],
  ["A:108", "LYS", "1 e"],
  ["A:113", "LYS", "1 e"],
  ["A:114", "ASP", "−1 e"],
  ["A:118", "LYS", "1 e"],
  ["A:121", "ASP", "−1 e"],
  ["A:122", "ASP", "−1 e"],
  ["A:126", "LYS", "1 e"],
  ["A:129", "GLU", "−1 e"],
  ["A:130", "ALA", "−1 e"],
];
function listed(title: string, columns: string[], rows: [string | null, string[]][]): void {
  const values = rows.map(([, cells]) => cells.map(() => null));
  const keys = rows.map(([key]) => key);
  Object.assign(residues(), {
    title,
    columns,
    rows: rows.map(([, cells]) => cells),
    keys,
    values,
    notes: [],
    picked: [],
  });
}

/** What the map's key calls a built outline. */
const OUTLINED = "Outline, isolevel 0.25";

/** Change what the views draw to what the server answers once `tool` is shown. */
function showing(tool: string): void {
  if (tool === "outline") {
    pictured("mean");
    line("contour", OUTLINED, [...LOOP, LOOP[0]]);
    marks().writes = {};
    listed(`Residues, ${MODEL}`, ["Residue", "Moved", "Copies", "Atoms", "Charge per copy"], []);
  } else if (tool === "charge") {
    pictured("lattice");
    listed(
      `Residues, ${MODEL}`,
      ["Residue", "Charge per copy", "Copies"],
      CHARGED.map(([key, name, charge]) => [key, [`${key} ${name}`, charge, "12"]]),
    );
  }
}

/** Draw no molecule, whose load most of these tests would wait for and none of them reads. */
function noMolecule(): void {
  const document = { metadata: { version: "1.4" }, root: { kind: "root", children: [] } };
  Object.assign(scene(), { document, files: {}, empty: "No atoms are drawn." });
}

/** Show `tool` of the pore in Meso, its views drawn, with the molecule where the test reads it. */
async function show(tool: Tool, molecule = false): Promise<void> {
  if (!molecule) noMolecule();
  answering("meso/shown", ({ tool: shown }) => {
    showing(String(shown).replace("meso:", ""));
    return true;
  });
  await page.execute("app:show-tool", { item: ITEM, tool: `meso:${tool}` });
  await found(field(tool, "built-over"));
  if (tool !== "density") await eventually(() => sent("shown").at(-1)).toEqual({ tool: `meso:${tool}` });
  const title = { density: "density", outline: "mean", charge: "lattice" }[tool];
  await eventually(layers).toContain(title);
  await page.quiet();
  if (molecule) await rested();
}

// -- The views' own state -------------------------------------------------------------------------------------------

interface Camera {
  centre: Point;
  scale: number;
}
interface MapProbe {
  layers: string[];
  shown: string[];
  range: Point[];
  vertices: Point[] | null;
  selected: number[];
  vertexHalf: number | null;
  readout: string;
  /** The box that a Shift-drag draws, its first corner and the pointer in pixels of the plot. */
  box: [number, number, number, number] | null;
  camera: Camera;
  plot: { left: number; top: number; width: number; height: number };
  canvasCreated: number;
  hovered: { text: string } | null;
}
interface MoleculeProbe {
  camera: { position: number[]; target: number[]; up: number[] };
  busy: boolean;
  builds: number;
  loads: number;
  draws: number;
  representations: number;
  picked: string[];
  switches: { id: string; on: boolean }[];
  cut: boolean;
  clicks: number;
  clicked: string | null;
}
const map = (): MapProbe => page.probe(MAP_VIEW) as unknown as MapProbe;
const molecule = (): MoleculeProbe => page.probe(STRUCTURE_VIEW) as unknown as MoleculeProbe;
const layers = (): string[] => map()?.layers ?? [];

/** Wait until the molecule is loaded and its camera has stopped. */
async function rested(): Promise<void> {
  await eventually(() => molecule()?.loads ?? 0).toBeGreaterThan(0);
  await eventually(() => molecule().busy).toBe(false);
  await still(() => [molecule().draws, molecule().camera], 20);
}
/** The map once its camera, its plot and its vertices stand still: a pointer aims by it. */
async function settledMap(): Promise<MapProbe> {
  await eventually(() => map()?.camera ?? null).not.toBeNull();
  await still(() => [map().camera, map().plot, map().vertices]);
  return map();
}

const tableRows = (view: string): HTMLElement[] => all(within(view, "tbody tr"));
const cells = (view: string) => tableRows(view).map((each) => [...each.children].map((cell) => cell.textContent));
const keysOf = (view: string) => tableRows(view).map((each) => each.dataset.key ?? null);
const picked = (view: string) =>
  tableRows(view)
    .filter((each) => each.dataset.picked !== undefined)
    .map((each) => each.dataset.key);

const focusMap = (): Promise<void> => focused(within(MAP_VIEW, ".np-map"));
const keys = (text: string): Promise<void> => userEvent.keyboard(text);
async function typed(box: string, text: string): Promise<void> {
  await userEvent.fill(await found<HTMLInputElement>(box), text);
  await keys("{Enter}");
}
/** Focus a button and press it by Enter. */
async function entered(selector: string): Promise<void> {
  await focused(selector);
  await keys("{Enter}");
}
async function chosen(box: string, key: string): Promise<void> {
  await pressed(`${box} button.np-SelectButton`);
  await pressed(`[role='option'][data-key='${key}']`);
}
const lines = (tool: Tool, id: string): (string | null)[] =>
  all(form(tool, `[data-note='${id}'] .np-FormNoteLine`)).map((each) => each.textContent);

// -- (b) to (d): the molecule ---------------------------------------------------------------------------------------

test("test_ver107_b_structure_builds_its_viewer_once_and_map_its_canvas_once_each_drawing_its_tool", {
  tags: ["ci"],
}, async () => {
  const columns = (): number => (page.probe(RESIDUES_VIEW) as { columns: number }).columns;
  const seen: string[][] = [];
  for (const tool of TOOLS) {
    await show(tool, true);
    await eventually(layers).toEqual(head().layers.map((each) => each.id));
    await eventually(columns).toBe(residues().columns.length);
    seen.push(layers());
  }
  expect(new Set(seen.map(String)).size).toBe(TOOLS.length);
  expect(molecule().builds).toBe(1);
  expect(map().canvasCreated).toBe(1);
  expect(page.errors).toEqual([]);
});

test("test_ver107_c_structure_opens_side_on_and_cut_with_no_atom_in_front_of_the_cut", { tags: ["ci"] }, async () => {
  await show("density", true);
  expect(molecule().cut).toBe(true);
  const front = page.measure(STRUCTURE_VIEW, "front") as { ahead: number; picks: number };
  expect(front.ahead).toBe(0);
  expect(front.picks).toBeGreaterThanOrEqual(1);
  expect(page.errors).toEqual([]);
});

const SWITCH = within(STRUCTURE_VIEW, "[data-switches] button[data-tool='subunit']");

test("test_ver107_d_one_subunit_draws_the_first_chain_and_cuts_the_overlay_to_its_wedge", {
  tags: ["ci"],
}, async () => {
  // The planes the server cuts the overlay by are test_gui_meso_side.py's; here the switch, the overlay's button and
  // the wedge's note.
  await show("charge", true);
  answering("meso/switch", ({ on }) => {
    for (const each of scene().switches ?? []) each.on = on;
    return on;
  });
  const WEDGE = "The overlay shows the charge in this subunit's wedge, a neighbour's share included.";
  answering("meso/set", ({ action: done }) => {
    if (done !== "overlay:full") return;
    sections("charge").push({
      ...structuredClone(acting("charge", "unlink")),
      title: null,
      notes: [note("wedge", "", [WEDGE], { title: null })],
      actions: [],
    });
  });
  const turned = async (on: boolean): Promise<void> => {
    await pressed(SWITCH);
    await eventually(() => molecule().switches).toEqual([{ id: "subunit", on }]);
    await eventually(async () => (await found(SWITCH)).getAttribute("aria-pressed")).toBe(String(on));
  };
  await turned(true);
  await pressed(form("charge", "[data-table='volumes'] [data-row='full'] button.np-TableToggle"));
  await eventually(() => lines("charge", "wedge")).toEqual([WEDGE]);
  await turned(false);
  expect(sent("switch")).toEqual([
    { id: "subunit", on: true },
    { id: "subunit", on: false },
  ]);
  expect(sent("set")).toEqual([set("charge", { action: "overlay:full" })]);
  await rested();
  expect(page.errors).toEqual([]);
});

/** The keys of a residue's twelve copies, one a chain. */
const copies = (key: string): string[] => [..."ABCDEFGHIJKL"].map((chain) => `${chain}:${key.split(":")[1]}`);
/** Hold the residue `key` picked, as the server's views then draw it: none where null. */
function hold(key: string | null): void {
  scene().picked = key === null ? [] : copies(key);
  residues().picked = key === null ? [] : [key];
  head().layers = head().layers.filter((each) => each.id !== "residue");
  if (key !== null) line("residue", `Residue ${key}`, [[3.2, 0.4]], "picked");
}
const probed = (r_nm: number, z_nm: number, text: string): void => {
  marks().probes = [{ r_nm, z_nm, value: null, text }];
};
const PROBE_TEXT = within(MAP_VIEW, ".np-map-probe text");

/** A number to hundredths, as the map rounds a place. */
const hundredths = (value: number): number => Math.round(value * 100) / 100;

test("test_ver107_e_a_point_probed_by_keys_lists_its_five_nearest_and_enter_picks_a_row", {
  tags: ["ci"],
}, async () => {
  await show("density");
  const near: [string, string[]][] = ["114 ASP", "113 LYS", "117 ILE", "110 SER", "111 ALA"].map((each, at) => {
    const key = `A:${each.split(" ")[0]}`;
    return [key, [`A:${each}`, `${at + 1}.5`]];
  });
  answering("meso/probe", ({ r_nm, z_nm }) => {
    probed(r_nm, z_nm, "the residues nearest it are listed in Residues");
    listed(`Residues, ${MODEL}`, residues().columns, near);
    hold("A:114");
    return "A:114";
  });
  answering("meso/pick", ({ key }) => {
    hold(key);
    return key;
  });
  const [r, z] = (await settledMap()).camera.centre;
  await focusMap();
  await keys("p");
  for (let each = 0; each < 25; each += 1) await keys("{Shift>}{ArrowRight}{/Shift}");
  await keys("{Enter}");
  await eventually(() => sent("probe")).toHaveLength(1);
  const [at] = sent("probe") as { r_nm: number; z_nm: number }[];
  expect(at.r_nm).toBeCloseTo(hundredths(r) + 2.5, 9);
  expect(at.z_nm).toBeCloseTo(hundredths(z), 9);
  await eventually(() => keysOf(RESIDUES_VIEW)).toEqual(near.map(([key]) => key));
  await eventually(() => cells(RESIDUES_VIEW)).toEqual(near.map(([, each]) => each));
  // The probe's words stand whole inside the map's frame.
  await eventually(() => {
    const words = all(PROBE_TEXT)[0]?.getBoundingClientRect();
    const frame = all(within(MAP_VIEW, ".np-map-frame"))[0]?.getBoundingClientRect();
    if (!words?.width || !frame) return null;
    return [words.left >= frame.left, words.right <= frame.right, words.top >= frame.top, words.bottom <= frame.bottom];
  }).toEqual([true, true, true, true]);

  await focused(within(RESIDUES_VIEW, ".np-views-table-body"));
  await keys("{ArrowDown}{ArrowDown}{Enter}");
  await eventually(() => sent("pick")).toEqual([{ key: "A:113" }]);
  await eventually(() => picked(RESIDUES_VIEW)).toEqual(["A:113"]);
  await eventually(layers).toContain("residue");
  expect(page.errors).toEqual([]);
});

/** The window's points inside what the molecule's canvas draws, the nearest its middle first. */
async function drawnPoints(count: number): Promise<{ x: number; y: number }[]> {
  const canvas = await found<HTMLCanvasElement>(within(STRUCTURE_VIEW, "canvas"));
  const { data, width, height } = await shot(canvas);
  const colour = (at: number): number => (data[4 * at] << 16) | (data[4 * at + 1] << 8) | data[4 * at + 2];
  const counts = new Map<number, number>();
  for (let at = 0; at < width * height; at += 1) counts.set(colour(at), (counts.get(colour(at)) ?? 0) + 1);
  // The background is the canvas's commonest colour, and a pixel this far from it, its channels summed, is drawn.
  const [back] = [...counts].reduce((most, each) => (each[1] > most[1] ? each : most));
  const inked = (x: number, y: number): boolean => {
    if (x < 0 || y < 0 || x >= width || y >= height) return false;
    const seen = colour(y * width + x);
    return [16, 8, 0].reduce((sum, by) => sum + Math.abs(((seen >> by) & 255) - ((back >> by) & 255)), 0) > 60;
  };
  // A ribbon seen from its side is three pixels wide.
  const span = [-1, 0, 1];
  const deep: Point[] = [];
  for (let y = 0; y < height; y += 1)
    for (let x = 0; x < width; x += 1)
      if (inked(x, y) && span.every((dy) => span.every((dx) => inked(x + dx, y + dy)))) deep.push([x, y]);
  const [mx, my] = [0, 1].map((axis) => deep.reduce((sum, each) => sum + each[axis], 0) / deep.length);
  deep.sort((a, b) => Math.hypot(a[0] - mx, a[1] - my) - Math.hypot(b[0] - mx, b[1] - my));
  const box = canvas.getBoundingClientRect();
  const scale = width / box.width;
  const points: { x: number; y: number }[] = [];
  for (const [x, y] of deep) {
    const point = { x: box.x + (x + 0.5) / scale, y: box.y + (y + 0.5) / scale };
    if (points.every((kept) => Math.hypot(kept.x - point.x, kept.y - point.y) >= 8)) points.push(point);
    if (points.length === count) break;
  }
  return points;
}
const mouse = (...steps: Step[]): Promise<void> => commands.mouse(steps);
async function clickMolecule(at: { x: number; y: number }): Promise<string | null> {
  const { clicks } = molecule();
  await mouse({ do: "click", ...at });
  await eventually(() => molecule().clicks).toBeGreaterThan(clicks);
  return molecule().clicked;
}

/** Place the map's probe by its keys, `tenths` of a nm from the camera's centre, and return where it must lie. */
async function probeByKeys(tenths: Point): Promise<{ r_nm: number; z_nm: number }> {
  const [r, z] = (await settledMap()).camera.centre;
  await focusMap();
  await keys("p");
  for (const [at, [plus, minus]] of [
    ["{ArrowRight}", "{ArrowLeft}"],
    ["{ArrowUp}", "{ArrowDown}"],
  ].entries())
    for (let each = 0; each < Math.abs(tenths[at]); each += 1)
      await keys(`{Shift>}${tenths[at] > 0 ? plus : minus}{/Shift}`);
  await keys("{Enter}");
  return { r_nm: hundredths(r) + tenths[0] / 10, z_nm: hundredths(z) + tenths[1] / 10 };
}
/** Check the last probe written, to a last bit of the page's own rounding. */
async function probeSent(count: number, at: { r_nm: number; z_nm: number }): Promise<void> {
  await eventually(() => sent("probe")).toHaveLength(count);
  const last = sent("probe").at(-1) as { r_nm: number; z_nm: number };
  expect(last.r_nm).toBeCloseTo(at.r_nm, 9);
  expect(last.z_nm).toBeCloseTo(at.z_nm, 9);
}

const AT_PROBE: [string | null, string[]][] = [
  ["A:114", ["A:114 ASP", "−1.302 e nm⁻³", "71.78 %"]],
  ["A:113", ["A:113 LYS", "0.5102 e nm⁻³", "28.14 %"]],
  [null, ["Others", "−1.064 × 10⁻⁶ e nm⁻³", "5.869 × 10⁻⁵ %"]],
];
const DENSITY = "ρ = −0.7927 e nm⁻³";
/** Answer *Charge map*'s probe: its density, the residues there, and the first of them picked where linked. */
function probing(linked = (): boolean => true): void {
  answering("meso/probe", ({ r_nm, z_nm }) => {
    probed(r_nm, z_nm, DENSITY);
    if (!linked()) return null;
    listed(`Residues at the probe, ${MODEL}`, ["Residue", "Density", "Share"], AT_PROBE);
    hold("A:114");
    return "A:114";
  });
}

test("test_ver107_f_charge_maps_residues_are_the_charges_and_picks_follow_until_unlinked", {
  tags: ["ci"],
  // Seven draws of the twelve chains with no graphics card: 12 s alone, and 47 s in CI beside other files.
  timeout: 120_000,
}, async () => {
  await show("charge", true);
  await eventually(() => keysOf(RESIDUES_VIEW)).toEqual(CHARGED.map(([key]) => key));
  await eventually(() => cells(RESIDUES_VIEW)).toEqual(residues().rows);
  let linked = true;
  answering("meso/pick", ({ key }) => {
    const group = `A:${String(key).split(":")[1]}`;
    const now = residues().picked?.[0] === group ? null : group;
    hold(now);
    return now;
  });
  probing(() => linked);
  answering("meso/set", ({ action: done }) => {
    linked = done === "link";
    scene().writes = { ...scene().writes, pick: linked ? "meso/pick" : null } as never;
    for (const each of acting("charge", linked ? "link" : "unlink").actions)
      if (each.id === "link" || each.id === "unlink")
        Object.assign(each, linked ? { id: "unlink", label: "Unlink" } : { id: "link", label: "Link" });
  });
  // A residue with no charge picks too, but has no row to follow: the first point that draws a charged one is taken.
  const charged = (key: string | null): boolean => CHARGED.some(([each]) => each === key);
  let at: { x: number; y: number } | undefined;
  for (const point of await drawnPoints(64)) {
    if (charged(await clickMolecule(point))) {
      at = point;
      break;
    }
    // A click turns the camera to its residue, and one made while it turns finds none.
    await page.quiet();
    await rested();
  }
  if (at === undefined) throw new Error("no click on the molecule picked a charged residue");
  const { clicked } = molecule();
  expect(`A:${String(sent("pick").at(-1)?.key).split(":")[1]}`).toBe(clicked);
  await eventually(() => molecule().picked).toEqual(copies(String(clicked)));
  await eventually(() => picked(RESIDUES_VIEW)).toEqual([clicked]);
  await eventually(layers).toContain("residue");

  await probeSent(1, await probeByKeys([-3, 2]));
  await eventually(() => picked(RESIDUES_VIEW)).toEqual(["A:114"]);
  await eventually(() => molecule().picked).toEqual(copies("A:114"));

  await pressed(action("charge", "unlink"));
  await found(action("charge", "link"));
  await page.quiet();
  await rested();
  const picks = sent("pick").length;
  // Unlinked, the molecule takes no pick; the map keeps its probe, which then picks nothing.
  expect(await clickMolecule(at)).toBeNull();
  expect(sent("pick")).toHaveLength(picks);
  await probeSent(2, await probeByKeys([4, -2]));
  await page.quiet();
  expect(molecule().picked).toEqual(copies("A:114"));
  expect(picked(RESIDUES_VIEW)).toEqual(["A:114"]);
  expect(page.errors).toEqual([]);
});

// -- (n): the charge map's probe ------------------------------------------------------------------------------------

test("test_ver117_n_a_charge_probe_shows_its_density_and_residues_at_the_probe", { tags: ["ci"] }, async () => {
  await show("charge");
  probing();
  await probeSent(1, await probeByKeys([-2, 1]));
  await eventually(() => keysOf(RESIDUES_VIEW)).toEqual(AT_PROBE.map(([key]) => key));
  await eventually(() => all(PROBE_TEXT)[0]?.textContent).toBe(DENSITY);
  await eventually(() => all(within(RESIDUES_VIEW, "caption"))[0]?.textContent).toBe(`Residues at the probe, ${MODEL}`);
  await eventually(() => cells(RESIDUES_VIEW)).toEqual(AT_PROBE.map(([, each]) => each));
  expect(page.errors).toEqual([]);
});

test("test_ver117_n_focus_picked_moves_the_molecules_camera_onto_the_residue_the_probe_picked", {
  tags: ["ci"],
}, async () => {
  // The atoms of the residue 130, at an end of the pore, as the recorded structure places them, in Å: every copy lies within their z and
  // within their largest r of the axis, and so does the sphere about the copies that Mol* frames.
  const [read] = Object.keys(page.answers).filter((each) => each.includes("what=structure"));
  const atoms = (await answer<Blob>(read).text())
    .split("\n")
    .filter((each) => each.startsWith("ATOM") && Number(each.slice(22, 26)) === 130)
    .map((each) => [30, 38, 46].map((from) => Number(each.slice(from, from + 8))));
  expect(atoms.length).toBeGreaterThan(0);
  const heights = atoms.map((each) => each[2]);
  const radius = Math.max(...atoms.map(([x, y]) => Math.hypot(x, y)));
  const inRing = ([x, y, z]: number[]): boolean =>
    z >= Math.min(...heights) && z <= Math.max(...heights) && Math.hypot(x, y) <= radius;

  await show("charge", true);
  answering("meso/probe", ({ r_nm, z_nm }) => {
    probed(r_nm, z_nm, DENSITY);
    hold("A:130");
    return "A:130";
  });
  await probeByKeys([-2, 1]);
  await eventually(() => molecule().picked).toEqual(copies("A:130"));
  await rested();
  const before = molecule().camera.target;
  expect(inRing(before)).toBe(false);
  await entered(within(STRUCTURE_VIEW, "button[data-tool='focus']"));
  await eventually(() => molecule().camera.target).not.toEqual(before);
  await rested();
  expect(inRing(molecule().camera.target)).toBe(true);
  expect(page.errors).toEqual([]);
});

// -- (g), (h) and (o): *Charge map*'s form --------------------------------------------------------------------------

test("test_ver107_g_conservation_leads_the_form_with_each_leg_and_figure_as_its_text", async () => {
  await show("charge");
  const drawnSections = await still(() =>
    all(form("charge", "section.np-FormSection")).map((each) => ({
      title: each.querySelector("h3.np-SubHead")?.textContent ?? null,
      build: each.querySelector("button[data-action='build']") !== null,
    })),
  );
  const tableOf = (id: string): [string | null | undefined, (string | null)[]][] =>
    all(form("charge", `[data-table='${id}'] li.np-TableRow`)).map((each) => [
      each.querySelector(".np-TableLabel")?.textContent,
      all(".np-TableLine", each).map((one) => one.textContent),
    ]);
  const { tables } = sections("charge").find((each) => each.title === "Conservation") as Section;
  const given = (id: string) =>
    tables.find((each) => each.id === id)?.rows.map((each) => [each.label, each.lines]) ?? [];
  // The build stands in the pane's foot, so the checks come first.
  expect(
    all("[data-region='properties'] .np-Footer[data-tool='meso:charge'] button[data-action='build']"),
  ).toHaveLength(1);
  expect(drawnSections.some((each) => each.build)).toBe(false);
  expect(drawnSections[0].title).toBe("Conservation");
  expect(given("legs").length).toBeGreaterThan(0);
  expect(given("figures").length).toBeGreaterThan(0);
  await eventually(() => tableOf("legs")).toEqual(given("legs"));
  await eventually(() => tableOf("figures")).toEqual(given("figures"));
  expect(page.errors).toEqual([]);
});

const DRAWN = "The deployed charge is drawn.";

test("test_ver107_h_the_scale_opens_on_the_percentile_a_typed_range_sets_it_and_deployed_draws", {
  tags: ["ci"],
}, async () => {
  await show("charge");
  const [bar] = Object.values(head().bars);
  await eventually(() => map().range).toEqual([[bar.low, bar.high]]);
  answering("meso/set", ({ field: path, value }) => {
    if (path === "map.range") {
      const [shown] = Object.values(head().bars);
      Object.assign(shown, { low: -Number(value), high: Number(value), span: [-Number(value), Number(value)] });
      Object.assign(fieldOf("charge", path), { value: Number(value), changed: "value" });
      return;
    }
    Object.assign(fieldOf("charge", path), { value });
    pictured("deployed");
    drawing().push(note("drawing", "", ["Drawing the deployed charge…"], { title: null }));
  });
  await typed(field("charge", "map.range", "input"), "5");
  await eventually(() => map().range).toEqual([[-5, 5]]);
  await chosen(field("charge", "look.layer"), "deployed");
  await eventually(layers).toContain("deployed");
  expect(layers()).not.toContain("lattice");
  await eventually(() => lines("charge", "drawing")).toEqual(["Drawing the deployed charge…"]);
  // The drawing runs off the queue: its end is said by the pane's status, as a note that changed.
  Object.assign(drawing().find((each) => each.id === "drawing") ?? {}, { lines: [DRAWN] });
  page.changed(FILE, LOOK);
  await eventually(() => all("[data-region='properties'] [data-said='notes']")[0]?.textContent).toContain(DRAWN);
  expect(sent("set")).toEqual([
    set("charge", { field: "map.range", value: "5" }),
    set("charge", { field: "look.layer", value: "deployed" }),
  ]);
  expect(map().canvasCreated).toBe(1);
  expect(page.errors).toEqual([]);
});
/** The notes of the section that holds the map's layer, in which its drawing is said. */
const layered = (): Section =>
  sections("charge").find((each) => each.fields.some((one) => one.id === "look.layer")) as Section;
const drawing = (): Record<string, unknown>[] => layered().notes;

const LEVEL = field("charge", "overlay.full");
const resets = (box: string): HTMLElement[] => all(`${box} button`).filter((each) => nameOf(each).startsWith("Reset "));

test("test_ver117_o_reset_shows_on_a_typed_overlay_level_and_resets_it", { tags: ["ci"] }, async () => {
  await show("charge");
  const opened = 0.357;
  answering("meso/set", ({ action: done, value, reset }) => {
    const volume = layeredRow("full");
    if (done === "overlay:full") {
      volume.fields.push({
        ...structuredClone(fieldOf("charge", "map.range")),
        id: "overlay.full",
        label: "Level, charge in 3D",
        value: opened,
        changed: null,
        resets: true,
      } as Field);
      return;
    }
    const level = reset ? opened : Number(value);
    Object.assign(volume.fields[0], { value: level, changed: level === opened ? null : "value" });
  });
  await entered(form("charge", "[data-table='volumes'] [data-row='full'] button.np-TableToggle"));
  await found(`${LEVEL} input`);
  expect(resets(LEVEL)).toEqual([]);
  await typed(`${LEVEL} input`, String(2 * opened));
  await eventually(() => resets(LEVEL)).toHaveLength(1);
  await focused(() => {
    const [reset] = resets(LEVEL);
    if (reset === undefined) throw new Error("the level offers no reset");
    return reset;
  });
  await keys("{Enter}");
  await eventually(() => resets(LEVEL)).toEqual([]);
  await eventually(() => all<HTMLInputElement>(`${LEVEL} input`)[0]?.value).toBe(String(opened));
  expect(sent("set")).toEqual([
    set("charge", { action: "overlay:full" }),
    set("charge", { field: "overlay.full", value: String(2 * opened) }),
    set("charge", { field: "overlay.full", reset: true }),
  ]);
  expect(page.errors).toEqual([]);
});
const layeredRow = (id: string) =>
  sections("charge")
    .flatMap((each) => each.tables)
    .flatMap((each) => each.rows)
    .find((each) => each.id === id) as Section["tables"][number]["rows"][number];

test("test_ver117_o_cancel_drawing_stops_the_deployed_drawing_and_returns_to_the_lattice", {
  tags: ["ci"],
}, async () => {
  await show("charge");
  const step = "Drawing the deployed charge: step 4 of 4, writing the drawing…";
  answering("meso/set", ({ action: done, value }) => {
    if (done !== undefined) {
      Object.assign(layered(), { notes: [], actions: [] });
      Object.assign(fieldOf("charge", "look.layer"), { value: "lattice" });
      return pictured("lattice");
    }
    Object.assign(fieldOf("charge", "look.layer"), { value });
    pictured("deployed");
    drawing().push(note("drawing", "", [step], { title: null }));
    const [like] = acting("charge", "unlink").actions;
    layered().actions.push({ ...structuredClone(like), id: "cancel-drawing", label: "Cancel drawing" });
  });
  await chosen(field("charge", "look.layer"), "deployed");
  await eventually(() => lines("charge", "drawing")).toEqual([step]);
  await entered(action("charge", "cancel-drawing"));
  await eventually(() => all(action("charge", "cancel-drawing"))).toEqual([]);
  await eventually(layers).toContain("lattice");
  await eventually(() => all(form("charge", "[data-note='drawing']"))).toEqual([]);
  await eventually(() => first(field("charge", "look.layer", "button.np-SelectButton")).textContent).toContain(
    "Lattice map",
  );
  expect(sent("set").at(-1)).toEqual(set("charge", { action: "cancel-drawing" }));
  expect(page.errors).toEqual([]);
});

// -- (i) to (m): *Outline* ------------------------------------------------------------------------------------------

const ISOLEVEL = "geometry.contour.isolevel";

test("test_ver117_o_a_typed_isolevel_draws_its_line_in_its_own_colour", { tags: ["ci"] }, async () => {
  await show("outline");
  answering(
    "meso/set",
    ({ value }) => {
      Object.assign(fieldOf("outline", ISOLEVEL), { value: Number(value), changed: "value" });
      line("isolevel", `Isolevel ${value}`, LOOP);
    },
    [FILE],
  );
  await typed(field("outline", ISOLEVEL, "input"), "0.3");
  await eventually(layers).toContain("isolevel");
  const key = (name: string): HTMLElement | undefined =>
    all(within(MAP_VIEW, ".np-map-key li")).find((each) => each.textContent?.trim() === name);
  await eventually(() => key("Isolevel 0.3") !== undefined).toBe(true);
  const colour = (name: string): string =>
    getComputedStyle(key(name)?.querySelector(".np-map-key-line") as Element).borderTopColor;
  expect(colour("Isolevel 0.3")).not.toBe(colour(OUTLINED));
  await eventually(() => map().shown).toContain("isolevel");
  expect(sent("set")).toEqual([set("outline", { field: ISOLEVEL, value: "0.3" })]);
  expect(page.errors).toEqual([]);
});

/** The outline's edit the server holds: its loop, the vertex chosen and those selected. */
interface Edit {
  loop: Point[];
  chosen: number | null;
  selected: number[];
}
let edit: Edit;
let undone: Edit[];
let kept: Edit[];
const TOOL_NAMES = ["insert", "delete", "select-all", "smooth", "snap", "align-r", "align-z", "paste", "undo", "redo"];
const stripTool = (id: string): string => within(MAP_VIEW, `.np-views-strip button[data-tool='marks:${id}']`);

/** Answer the reads by the edit held: the map's marks, *Vertices* and *Outline*'s form. */
function held(): void {
  const { loop, chosen: at, selected } = edit;
  const write = (each: string): [string, string] => [each, `meso/${each}`];
  Object.assign(marks(), {
    vertices: { points: loop, closed: true, layer: "contour", chosen: at, selected },
    tools: TOOL_NAMES.map((id) => ({
      id,
      label: id,
      icon: id === "paste" ? "paste" : "undo",
      held: null,
      clipboard: id === "paste",
    })),
    writes: Object.fromEntries(["vertex", "choose", "insert", "remove", "select", "shift", "tool", "paste"].map(write)),
    topics: [FILE, LOOK, CHOSEN, "frame:history"],
  });
  Object.assign(answer<TableScene>(VERTICES), {
    notes: [],
    rows: loop.map(([r, z], k) => [String(k + 1), r.toFixed(6), z.toFixed(6)]),
    keys: loop.map((_, k) => String(k)),
    picked: selected.map(String),
    values: loop.map(([r, z], k) => [k + 1, r, z]),
    edits: loop.map(() => [null, "r", "z"]),
    writes: { pick: "meso/pick-vertex", edit: "meso/edit-vertex", paste: "meso/paste" },
    context: { root: "/project", model: MODEL },
    topics: [FILE, LOOK, CHOSEN],
  });
  const label = "Outline of continuum model pore";
  page.answers["frame/history"] = { undo: kept.length > 0 ? label : null, redo: undone.length > 0 ? label : null };
  const editing = editSection();
  const number = fieldOf("outline", ISOLEVEL);
  editing.fields =
    at === null
      ? []
      : loop[at].map((value, axis) => ({
          ...structuredClone(number),
          id: `vertex.${"rz"[axis]}`,
          label: `Vertex ${at + 1} of ${loop.length}, ${"rz"[axis]}`,
          value: Math.round(value * 1e4) / 1e4,
          unit: "nm",
          step: 0.01,
        }));
  editing.notes = [
    note("state", "", [`Editing the built outline: ${loop.length} vertices, edited, not saved.`], { title: null }),
  ];
  const [like] = editing.actions;
  editing.actions = [
    ["measure", "Measure"],
    ["discard", "Discard edit"],
  ].map(([id, label]) => ({ ...like, id, label, held: null }));
}
/** Take a step of the edit, which the project's history then holds. */
function step(change: Partial<Edit>): boolean {
  kept.push(edit);
  undone = [];
  edit = { ...edit, ...change };
  held();
  return true;
}
function back(from: Edit[], to: Edit[]): boolean {
  to.push(edit);
  const found = from.pop() as Edit;
  // An edit of another count of vertices leaves none chosen; one of the same count keeps the selection.
  const same = found.loop.length === edit.loop.length;
  edit = { loop: found.loop, chosen: same ? edit.chosen : null, selected: same ? edit.selected : [] };
  held();
  return true;
}
const replaced = (loop: Point[], at: number, point: Point): Point[] => loop.map((each, k) => (k === at ? point : each));

/** Open an edit of the outline in *Outline*, each of its writes answered, and each strip tool by `tools`. */
async function editing(tools: Record<string, () => Partial<Edit>> = {}): Promise<void> {
  await show("outline");
  [kept, undone] = [[], []];
  answering(
    "meso/set",
    ({ action: done, field: path, value }) => {
      if (done === "edit") {
        edit = { loop: LOOP, chosen: null, selected: [] };
        held();
      } else if (edit.chosen !== null) {
        const [r, z] = edit.loop[edit.chosen];
        const to: Point = path === "vertex.r" ? [Number(value), z] : [r, Number(value)];
        step({ loop: replaced(edit.loop, edit.chosen, to) });
      }
    },
    [FILE, LOOK, "frame:history"],
  );
  const chose = (change: Partial<Edit>): boolean => {
    edit = { ...edit, ...change };
    held();
    return true;
  };
  answering("meso/choose", ({ index }) => chose({ chosen: index, selected: index === null ? [] : [index] }), [CHOSEN]);
  answering(
    "meso/select",
    ({ index, extend, box_nm }) => {
      const { loop, chosen: at, selected } = edit;
      const every = loop.map((_, k) => k);
      if (box_nm !== undefined) {
        const [r0, r1, z0, z1] = box_nm as number[];
        const boxed = every.filter((k) => loop[k][0] >= r0 && loop[k][0] <= r1 && loop[k][1] >= z0 && loop[k][1] <= z1);
        return chose({ chosen: boxed[0], selected: boxed });
      }
      if (extend !== undefined) return chose({ selected: every.slice(0, selected.length + 1) });
      return chose({ selected: every.slice(at ?? 0, Number(index) + 1) });
    },
    [CHOSEN],
  );
  const STEP = [LOOK, "frame:history"];
  const moves = ({ index, r_nm, z_nm }: Record<string, never>): boolean =>
    step({ loop: replaced(edit.loop, index, [r_nm, z_nm]), chosen: index, selected: [index] });
  answering("meso/vertex", moves, STEP);
  answering(
    "meso/edit-vertex",
    ({ key, field: axis, value }) => {
      const [r, z] = edit.loop[key];
      return moves({
        index: Number(key),
        r_nm: axis === "r" ? Number(value) : r,
        z_nm: axis === "z" ? Number(value) : z,
      } as never);
    },
    STEP,
  );
  const inserted = (at: number): Partial<Edit> => ({
    loop: [...edit.loop.slice(0, at + 1), between(edit.loop[at], edit.loop[at + 1]), ...edit.loop.slice(at + 1)],
    chosen: at + 1,
    selected: [at + 1],
  });
  answering("meso/insert", ({ edge }) => step(inserted(edge)), STEP);
  answering(
    "meso/tool",
    ({ id }) => {
      if (id === "undo") return back(kept, undone);
      if (id === "redo") return back(undone, kept);
      if (id === "select-all") return chose({ chosen: 0, selected: edit.loop.map((_, k) => k) });
      if (id === "insert") return step(inserted(edit.chosen ?? 0));
      if (id === "delete")
        return step({ loop: edit.loop.filter((_, k) => !edit.selected.includes(k)), chosen: null, selected: [] });
      return step(tools[id]());
    },
    STEP,
  );
  page.answers["write/frame/undo"] = () => {
    back(kept, undone);
    queueMicrotask(() => page.changed(...STEP));
    return { label: "Outline of continuum model pore", item: ITEM, path: null, tool: "meso:outline", values: null };
  };
  page.answers["write/frame/redo"] = () => {
    back(undone, kept);
    queueMicrotask(() => page.changed(...STEP));
    return { label: "Outline of continuum model pore", item: ITEM, path: null, tool: "meso:outline", values: null };
  };
  await pressed(action("outline", "edit"));
  await loopDrawn(LOOP);
  expect(sent("set")).toEqual([set("outline", { action: "edit" })]);
}
const between = (a: Point, b: Point): Point => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
const loopDrawn = (loop: Point[]) => eventually(() => map().vertices).toEqual(loop);
const selected = (wanted: number[]) => eventually(() => map().selected).toEqual(wanted);

/** Wait until the map draws `loop`, and the form counts its vertices and shows the one chosen, to the box's step. */
async function agree(loop: Point[], at: number | null): Promise<void> {
  await loopDrawn(loop);
  await eventually(() => lines("outline", "state")[0]).toContain(`${loop.length} vertices, edited, not saved.`);
  const boxes = (): number[] =>
    ["r", "z"].flatMap((axis) =>
      all<HTMLInputElement>(field("outline", `vertex.${axis}`, "input")).map((each) =>
        Number(each.value.replace("−", "-")),
      ),
    );
  if (at === null) return void (await eventually(boxes).toEqual([]));
  await eventually(() => boxes().map((each, axis) => Math.abs(each - loop[at][axis]) <= 0.005 + 1e-12)).toEqual([
    true,
    true,
  ]);
}

test("test_ver107_i_an_outlines_vertex_is_chosen_stepped_typed_inserted_and_deleted_by_keys", {
  tags: ["ci"],
}, async () => {
  await editing();
  await focusMap();
  await keys("]");
  await eventually(() => all(field("outline", "vertex.r", "label"))[0]?.textContent).toBe(
    `Vertex 1 of ${LOOP.length}, r`,
  );
  expect(sent("choose")).toEqual([{ index: 0 }]);

  await keys("{ArrowUp}");
  const stepped = replaced(LOOP, 0, [LOOP[0][0], hundredths(LOOP[0][1] + 0.01)]);
  await agree(stepped, 0);
  expect(sent("vertex")).toEqual([{ index: 0, r_nm: stepped[0][0], z_nm: stepped[0][1] }]);

  await typed(field("outline", "vertex.r", "input"), "3.5");
  await agree(replaced(stepped, 0, [3.5, stepped[0][1]]), 0);
  await typed(field("outline", "vertex.z", "input"), "-2.2");
  const both = replaced(stepped, 0, [3.5, -2.2]);
  await agree(both, 0);
  expect(sent("set").slice(1)).toEqual([
    set("outline", { field: "vertex.r", value: "3.5" }),
    set("outline", { field: "vertex.z", value: "-2.2" }),
  ]);

  await focusMap();
  await keys("{Insert}");
  const inserted = [both[0], between(both[0], both[1]), ...both.slice(1)];
  await agree(inserted, 1);
  expect(sent("insert")).toEqual([{ edge: 0 }]);
  await focusMap();
  await keys("{Delete}");
  await agree(both, null);
  for (const [id, loop] of [
    ["undo", inserted],
    ["undo", both],
    ["redo", inserted],
    ["redo", both],
  ] as const) {
    await entered(stripTool(id));
    await agree(loop, null);
  }
  expect(sent("tool")).toEqual(["delete", "undo", "undo", "redo", "redo"].map((id) => ({ id })));
  expect(page.errors).toEqual([]);
});

const pixel = ({ camera, plot }: MapProbe, [r, z]: Point): { x: number; y: number } => ({
  x: plot.left + plot.width / 2 + (r - camera.centre[0]) * camera.scale,
  y: plot.top + plot.height / 2 - (z - camera.centre[1]) * camera.scale,
});
const plane = ({ camera, plot }: MapProbe, { x, y }: { x: number; y: number }): Point => [
  camera.centre[0] + (x - plot.left - plot.width / 2) / camera.scale,
  camera.centre[1] - (y - plot.top - plot.height / 2) / camera.scale,
];
const shifted = async (work: () => Promise<void>): Promise<void> => {
  await keys("{Shift>}");
  await work();
  await keys("{/Shift}");
};

test("test_ver117_k_shift_click_and_shift_drag_select_and_ctrl_z_on_the_map_undoes_a_step", {
  tags: ["ci"],
}, async () => {
  // A Shift press that moved a vertex or panned, or a chord the map kept from the page, would leave the selection
  // unmade and the step not undone.
  await editing();
  await mouse({ do: "click", ...pixel(await settledMap(), LOOP[0]) });
  await selected([0]);
  // The click focuses the map and its readout says the vertex chosen, which can wrap and move the plot: each press is
  // aimed by the map as it stands after the one before.
  const aimed = pixel(await settledMap(), LOOP[3]);
  await shifted(() => mouse({ do: "click", ...aimed }));
  await selected([0, 1, 2, 3]);
  expect(sent("select")).toEqual([{ index: 3, span: true }]);

  const now = await settledMap();
  const from = { x: now.plot.left + 4, y: now.plot.top + 4 };
  const to = { x: now.plot.left + now.plot.width - 4, y: now.plot.top + now.plot.height / 2 };
  expect(map().box).toBeNull();
  await shifted(async () => {
    await mouse({ do: "move", ...from }, { do: "down" }, { do: "move", ...to, steps: 10 });
    const corners = [from.x - now.plot.left, from.y - now.plot.top, to.x - now.plot.left, to.y - now.plot.top];
    await eventually(() => map().box?.map((each, at) => Math.abs(each - corners[at]) < 1)).toEqual(Array(4).fill(true));
    await mouse({ do: "up" });
  });
  await eventually(() => map().box).toBeNull();
  await eventually(() => sent("select")).toHaveLength(2);
  const [[r0, z1], [r1, z0]] = [plane(now, from), plane(now, to)];
  const box = (sent("select")[1] as { box_nm: number[] }).box_nm;
  for (const [at, edge] of [r0, r1, z0, z1].entries())
    expect(Math.abs(box[at] - edge)).toBeLessThan(1 / now.camera.scale);
  const boxed = LOOP.flatMap(([r, z], k) => (r >= r0 && r <= r1 && z >= z0 && z <= z1 ? [k] : []));
  expect(boxed.length).toBeGreaterThan(0);
  expect(boxed.length).toBeLessThan(LOOP.length);
  await selected(boxed);
  expect(map().vertices).toEqual(LOOP);
  expect(sent("vertex")).toEqual([]);

  await focusMap();
  await keys("{Escape}");
  await selected([]);
  await keys("]");
  await selected([0]);
  await keys("{ArrowUp}");
  const stepped = replaced(LOOP, 0, [LOOP[0][0], hundredths(LOOP[0][1] + 0.01)]);
  await loopDrawn(stepped);
  await focusMap();
  await keys("{Control>}z{/Control}");
  await loopDrawn(LOOP);
  await focusMap();
  await keys("{Control>}{Shift>}z{/Shift}{/Control}");
  await loopDrawn(stepped);
  expect(page.writes.map((each) => each.name).filter((each) => each.startsWith("frame/"))).toEqual([
    "frame/undo",
    "frame/redo",
  ]);
  expect(page.errors).toEqual([]);
});

test("test_ver117_k_move_puts_the_chosen_vertex_at_a_click_and_an_empty_click_lets_it_go", {
  tags: ["ci"],
}, async () => {
  // Under *Move*, a click that panned or chose nothing would leave the vertex where it stood; with no mode pressed, a
  // click on empty canvas that moved the vertex would move it unasked.
  await editing();
  await focusMap();
  await keys("]");
  await selected([0]);
  await keys("m");
  const now = await settledMap();
  const { left, top, width } = now.plot;
  const aimed = { x: left + 6, y: top + 6 };
  await mouse({ do: "click", ...aimed });
  const moved = plane(now, aimed).map(hundredths) as Point;
  await loopDrawn(replaced(LOOP, 0, moved));
  expect(sent("vertex")).toEqual([{ index: 0, r_nm: moved[0], z_nm: moved[1] }]);
  await settledMap();
  await mouse({ do: "click", x: left + width - 6, y: top + 6 });
  await selected([]);
  await page.quiet();
  expect(sent("vertex")).toHaveLength(1);
  expect(sent("choose").at(-1)).toEqual({ index: null });
  expect(map().vertices).toEqual(replaced(LOOP, 0, moved));
  expect(page.errors).toEqual([]);
});

/** Choose the first vertex and select it with the `more` after it, by the keys. */
async function run(more: number): Promise<void> {
  await focusMap();
  await keys("{Escape}");
  await selected([]);
  await keys("]");
  await selected([0]);
  for (let each = 1; each <= more; each += 1) {
    await keys("{Shift>}{BracketRight}{/Shift}");
    await selected([...Array(each + 1).keys()]);
  }
}

test("test_ver117_k_each_reshaping_tool_of_the_strip_acts_on_the_selection_and_undoes", { tags: ["ci"] }, async () => {
  // A tool that sent another, or a press that took the selection away, would act on vertices the user did not select.
  const shaped = Object.fromEntries(
    ["align-r", "align-z", "smooth", "snap"].map((id, at) => [
      id,
      LOOP.map(([r, z], k): Point => (k < 3 ? [r + 0.01 * (at + 1), z] : [r, z])),
    ]),
  );
  await editing(Object.fromEntries(Object.entries(shaped).map(([id, loop]) => [id, () => ({ loop })])));
  await run(2);
  expect(sent("select")).toEqual([{ extend: 1 }, { extend: 1 }]);
  for (const [id, loop] of Object.entries(shaped)) {
    await entered(stripTool(id));
    await loopDrawn(loop);
    await entered(stripTool("undo"));
    await loopDrawn(LOOP);
    await selected([0, 1, 2]);
  }
  await entered(stripTool("redo"));
  await loopDrawn(shaped.snap);
  expect(sent("tool")).toEqual([...Object.keys(shaped).flatMap((id) => [id, "undo"]), "redo"].map((id) => ({ id })));
  expect(page.errors).toEqual([]);
});

test("test_ver117_k_insert_delete_paste_and_select_all_on_the_strip_act_on_the_selection", {
  tags: ["ci"],
}, async () => {
  // A tool that sent another, or a paste of other text than the clipboard's, would edit vertices the user did not
  // select. What each does to the loop is test_gui_meso_side.py's.
  const copied = clipboard();
  await editing();
  answering("meso/paste", ({ text }) => {
    const rows = String(text)
      .trim()
      .split("\n")
      .map((each) => each.split("\t").map(Number) as Point);
    return step({ loop: [...rows, ...edit.loop.slice(edit.selected.length)] });
  });
  await run(0);
  await entered(stripTool("insert"));
  await loopDrawn([LOOP[0], between(LOOP[0], LOOP[1]), ...LOOP.slice(1)]);
  await selected([1]);
  await entered(stripTool("undo"));
  await loopDrawn(LOOP);

  await run(2);
  await entered(stripTool("delete"));
  await loopDrawn(LOOP.slice(3));
  await entered(stripTool("undo"));
  await loopDrawn(LOOP);

  await run(1);
  const rows = LOOP.slice(0, 2).map(([r, z]): Point => [hundredths(r + 0.01), z]);
  copied.text = rows.map(([r, z]) => `${r.toFixed(6)}\t${z.toFixed(6)}\n`).join("");
  await entered(stripTool("paste"));
  await loopDrawn([...rows, ...LOOP.slice(2)]);
  await selected([0, 1]);
  expect(sent("paste")).toEqual([{ text: copied.text }]);
  await entered(stripTool("undo"));
  await loopDrawn(LOOP);

  await entered(stripTool("select-all"));
  await selected([...LOOP.keys()]);
  expect(sent("tool")).toEqual(["insert", "undo", "delete", "undo", "undo", "select-all"].map((id) => ({ id })));
  expect(page.errors).toEqual([]);
});

/** The rows' texts of the vertices' table, its boxes' values in their cells. */
const vertexRows = (): string[][] =>
  tableRows(VERTICES_VIEW).map((each) =>
    [...each.children].map((cell) => cell.querySelector("input")?.value ?? cell.textContent ?? ""),
  );

test("test_ver117_l_vertices_lists_the_loop_takes_a_typed_r_and_its_copy_pastes_back", { tags: ["ci"] }, async () => {
  // Cells copied as the workbench's text of a number, or a paste of other text than was copied, would bring the loop
  // back moved.
  const held = clipboard();
  await editing();
  answering("meso/paste", () => step({ loop: typedLoop, chosen: 0, selected: [...LOOP.keys()] }));
  await eventually(vertexRows).toEqual(answer<TableScene>(VERTICES).rows);
  expect(keysOf(VERTICES_VIEW)).toEqual(LOOP.map((_, k) => String(k)));
  // *Vertices* opens as a tab behind *Residues*, which stays in front.
  await eventually(() => first(within(VERTICES_VIEW, "tbody")).checkVisibility()).toBe(false);
  const tab = (title: string): HTMLElement | undefined =>
    all(".lm-TabBar-tab").find((each) => each.title === `${title}, ${MODEL}`);
  await eventually(() => {
    const bar = tab("Residues")?.closest<HTMLElement>(".lm-DockPanel-tabBar");
    return bar ? all(".lm-TabBar-tab", bar).map((each) => each.title) : null;
  }).toEqual([`Residues, ${MODEL}`, `Vertices, ${MODEL}`]);
  await pressed(async () => tab("Vertices") as HTMLElement);

  const typedLoop = replaced(LOOP, 3, [3.25, LOOP[3][1]]);
  const cell = (key: number, axis: string): string =>
    within(VERTICES_VIEW, `tbody tr[data-key='${key}'] input[data-field='${axis}']`);
  await typed(cell(3, "r"), "3.25");
  await loopDrawn(typedLoop);
  await eventually(() => all<HTMLInputElement>(cell(3, "r"))[0]?.value).toBe("3.250000");
  await pressed(within(VERTICES_VIEW, ".np-views-strip button[data-tool='export']"));
  await pressed(within(VERTICES_VIEW, ".np-views-strip button[data-tool='copy-csv']"));
  await eventually(() => held.text).not.toBe("");
  const copied = held.text;
  expect(csvRows(copied)).toEqual([
    ["Vertex", "r (nm)", "z (nm)"],
    ...typedLoop.map(([r, z], k) => [String(k + 1), r.toFixed(6), z.toFixed(6)]),
  ]);

  await typed(cell(0, "z"), "-3");
  await loopDrawn(replaced(typedLoop, 0, [LOOP[0][0], -3]));
  expect(sent("edit-vertex")).toEqual([
    { key: "3", field: "r", value: "3.25" },
    { key: "0", field: "z", value: "-3" },
  ]);
  await focusMap();
  await keys("{Escape}");
  await selected([]);
  // The browser's own paste reads a clipboard that every page of the run shares, so its event is made here.
  const table = within(VERTICES_VIEW, ".np-views-table-body");
  await focused(table);
  const clipboardData = new DataTransfer();
  clipboardData.setData("text/plain", copied);
  first(table).dispatchEvent(new ClipboardEvent("paste", { clipboardData, bubbles: true, cancelable: true }));
  await loopDrawn(typedLoop);
  await selected([...LOOP.keys()]);
  expect(sent("paste")).toEqual([{ text: copied }]);
  expect(page.errors).toEqual([]);
});

test("test_ver117_m_zoom_to_constriction_fits_the_servers_window_and_squares_follow_the_edges", {
  tags: ["ci"],
}, async () => {
  // A place fitted by the page's own window, or a square of fixed size, would frame another part of the pore or crowd
  // the vertices of a long loop.
  const [r0, r1, z0, z1] = [0, 4.81, -3.77, 0.23];
  await editing();
  head().places = [{ id: "constriction", label: "Constriction", window_nm: [r0, r1, z0, z1] }];
  page.changed(LOOK);
  const select = within(MAP_VIEW, "select[data-places]");
  await eventually(() => [...first<HTMLSelectElement>(select).options].map((each) => each.label)).toContain(
    "Constriction",
  );
  await userEvent.selectOptions(await found(select), "Constriction");
  await eventually(() => map().readout).toBe("Zoomed to Constriction.");
  const { plot, camera, vertexHalf, vertices } = await settledMap();
  // The plot's box is read to 1/64 px: the camera fits the window within half a pixel.
  const half_px = 0.5 / camera.scale;
  const scale = Math.min(plot.width / (r1 - r0), plot.height / (z1 - z0));
  expect(Math.abs(camera.scale / scale - 1)).toBeLessThanOrEqual(1e-3);
  expect(Math.abs(camera.centre[0] - (r0 + plot.width / (2 * camera.scale)))).toBeLessThanOrEqual(half_px);
  expect(Math.abs(camera.centre[1] - (z0 + z1) / 2)).toBeLessThanOrEqual(half_px);
  const points = vertices as Point[];
  const edges = points
    .map(([r, z], k) => Math.hypot(points[(k + 1) % points.length][0] - r, points[(k + 1) % points.length][1] - z))
    .sort((a, b) => a - b);
  const median = ((edges[edges.length / 2 - 1] + edges[edges.length / 2]) / 2) * camera.scale;
  const half = Math.min(5, Math.max(2, 0.35 * median));
  expect(Math.abs((vertexHalf as number) / half - 1)).toBeLessThanOrEqual(1e-12);
  const square = within(MAP_VIEW, "rect[data-vertex]");
  await eventually(() => Math.abs(Number(first(square).getAttribute("width")) / 2 / half - 1)).toBeLessThanOrEqual(
    1e-9,
  );
  expect(page.errors).toEqual([]);
});

/** Mark each place a check failed at on the map, with its name. */
function failing(marksAt: [string, Point][]): void {
  head().layers = head().layers.filter((each) => !each.id.startsWith("failed"));
  line(
    "failed",
    "Places of the failed checks",
    marksAt.map(([, at]) => at),
    "worst",
  );
  Object.assign(head().layers.at(-1) ?? {}, { kind: "points", colours: marksAt.map(() => "#e34948") });
  head().layers.push({
    id: "failed-names",
    title: "The checks that failed",
    shown: true,
    kind: "labels",
    labels: marksAt.map(([text, at_nm]) => ({ text, at_nm, outline: null })),
  } as never);
}
const drawnNames = (): string => all(within(MAP_VIEW, ".np-map"))[0]?.textContent ?? "";
const said = (): string | null | undefined => all("[data-region='properties'] [data-said='notes']")[0]?.textContent;

test("test_ver107_j_an_edit_on_the_axis_measured_lists_each_failed_check_marked_and_moved_residues", {
  tags: ["ci"],
}, async () => {
  await editing();
  const FAILED: [string, Point][] = [
    ["The outline cuts into the atoms", [2.81, -0.38]],
    ["The outline crosses itself", [0.4, 0.3]],
    ["A feature is thinner than the mesh", [0.2, -0.8]],
  ];
  const last = LOOP.length - 1;
  // The last vertex, chosen by [, moved to the axis.
  await focusMap();
  await keys("[[");
  await typed(field("outline", "vertex.r", "input"), "0.05");
  await agree(replaced(LOOP, last, [0.05, LOOP[last][1]]), last);
  expect(sent("choose")).toEqual([{ index: last }]);
  answering("meso/set", () => {
    editSection().notes.push(note("measure", "", ["The outline is being measured."], { title: null, verdict: true }));
  }, [LOOK]);
  await pressed(action("outline", "measure"));
  const measure = form("outline", "[data-note='measure']");
  await found(measure);
  // The measure runs off the queue, and its answer comes with the topics of its end.
  const sentences = [...FAILED.map(([title]) => `${title}: at the mark.`), "Move the outline at the mark."];
  const { notes } = editSection();
  notes.pop();
  notes.push(note("measure", `${FAILED.length} failed checks`, sentences, { tone: "error", verdict: true }));
  failing(FAILED);
  listed(`Residues, ${MODEL}`, residues().columns, [
    ["A:114", ["A:114 ASP", "Out of the protein", "12", "8", "−1 e"]],
    ["A:102", ["A:102 ASP", "Into the protein", "12", "3", "−1 e"]],
  ]);
  page.changed(FILE, LOOK);
  await eventually(() => all(measure)[0]?.dataset.tone).toBe("error");
  await eventually(() => first(`${measure} .np-FormNoteTitle`).textContent).toBe(
    `Error: ${FAILED.length} failed checks`,
  );
  await eventually(said).toContain(`Error: ${FAILED.length} failed checks`);
  await eventually(said).toContain(sentences[0]);
  // The foot shows a verdict's first two lines and folds the rest under *Details*.
  await pressed(`${measure} details > summary`);
  await eventually(() => lines("outline", "measure")).toEqual(sentences);
  await eventually(layers).toContain("failed");
  for (const [title] of FAILED) await eventually(drawnNames).toContain(title);
  await eventually(() => keysOf(RESIDUES_VIEW)).toEqual(["A:114", "A:102"]);
  expect(sent("set").at(-1)).toEqual(set("outline", { action: "measure" }));
  expect(page.errors).toEqual([]);
});

test("test_ver107_l_a_blocked_outline_is_said_in_the_workbenchs_words_linked_and_marked", {
  tags: ["ci"],
}, async () => {
  // The words are the server's: what the page must not do is drop one, its detail or its mark.
  const REFUSALS = [
    {
      title: "Nothing of the map reaches the isolevel",
      lines: [
        "The isolevel is 0.9, and the map's largest value is 0.8469.",
        "Make the isolevel smaller, and build again.",
      ],
      detail: ["Stage 4 contour gate, loop topology: the map has no closed contour at isolevel 0.9."],
      at: [] as [string, Point][],
    },
    {
      title: "The outline cuts into the atoms",
      lines: ["At (r, z) = (2.805 nm, −0.375 nm) the outline lies 0.1231 nm inside the probe radius of 2.928 nm."],
      detail: ["Stage 4 contour gate, radius profile: the lumen lies 0.1231 nm inside the probe radius."],
      at: [["The outline cuts into the atoms", [2.805, -0.375]]] as [string, Point][],
    },
  ];
  await show("outline");
  let at = 0;
  const [built] = acting("outline", "build").actions;
  answering(
    "meso/set",
    ({ action: done, value }) => {
      const states = answer<Record<string, Record<string, { state: string; word: string }>>>(STATES)[ITEM];
      if (done === undefined) {
        Object.assign(fieldOf("outline", ISOLEVEL), { value: Number(value), changed: "value" });
        states["meso:outline"] = { state: "empty", word: "not built" };
        acting("outline", "build").notes = [];
        return;
      }
      const { title, lines: each, detail, at: marksAt } = REFUSALS[at];
      at += 1;
      states["meso:outline"] = { state: "blocked", word: "blocked" };
      const link = { ...structuredClone(built), id: "show", label: "Isolevel", primary: false, field: ISOLEVEL };
      acting("outline", "build").notes = [
        note("refusal", title, each, { tone: "error", verdict: true, detail, actions: [link] }),
      ];
      if (marksAt.length > 0) failing(marksAt);
    },
    [FILE, "frame:queue"],
  );
  const refusal = form("outline", "[data-note='refusal']");
  const build = "[data-region='properties'] .np-Footer[data-tool='meso:outline'] button[data-action='build']";
  for (const [which, { title, lines: each, detail }] of REFUSALS.entries()) {
    const isolevel = ["0.9", "0.01"][which];
    await typed(field("outline", ISOLEVEL, "input"), isolevel);
    await eventually(() => all(refusal)).toEqual([]);
    await pressed(build);
    await eventually(() => all(`${refusal} .np-FormNoteTitle`)[0]?.textContent).toBe(`Error: ${title}`);
    await found(`${row("outline")}[data-state='blocked']`);
    await pressed(`${refusal} details summary`);
    await eventually(() => all(`${refusal} .np-FormNoteLine`).map((one) => one.textContent)).toEqual([
      ...each,
      ...detail,
    ]);
    await pressed(`${refusal} [data-field-link='${ISOLEVEL}']`);
    await eventually(focusedField).toBe(ISOLEVEL);
    expect(sent("set").slice(-2)).toEqual([
      set("outline", { field: ISOLEVEL, value: isolevel }),
      set("outline", { action: "build" }),
    ]);
  }
  await eventually(layers).toContain("failed");
  await eventually(drawnNames).toContain(REFUSALS[1].title);
  expect(page.errors).toEqual([]);
});

// -- The value under the pointer, and the layers Molecular sets -----------------------------------------------------

test("test_meso_the_value_under_the_pointer_is_the_density_maps_own_and_none_outside_it", {
  tags: ["ci"],
}, async () => {
  // A pointer whose place was sent with r and z swapped would say the value of another point. That the value is the
  // map's own is test_gui_meso_side.py's.
  await show("density");
  const asked: { r_nm: number; z_nm: number }[] = [];
  page.answers["meso/value"] = ({ r_nm, z_nm }: Record<string, unknown>) => {
    const at = { r_nm: Number(r_nm), z_nm: Number(z_nm) };
    asked.push(at);
    return at.r_nm > 0 ? { value: 0.42, text: "Density 0.42" } : { value: null, text: "No value here." };
  };
  const now = await settledMap();
  for (const [at, text] of [
    [[3, 0.5], "Density 0.42"],
    [[-1, -2], "No value here."],
  ] as [Point, string][]) {
    await mouse({ do: "move", ...pixel(now, at) });
    await eventually(() => map().readout).toContain(text);
    await eventually(() => {
      const last = asked.at(-1) ?? { r_nm: Number.NaN, z_nm: Number.NaN };
      return Math.max(Math.abs(last.r_nm - at[0]), Math.abs(last.z_nm - at[1])) * now.camera.scale;
    }).toBeLessThanOrEqual(1);
  }
  expect(page.errors).toEqual([]);
});

interface Node {
  kind: string;
  children?: Node[];
}
/** The node of the molecule's document that holds its components, one a layer drawn. */
function holding(node: Node): Node {
  if (node.children?.some((each) => each.kind === "component")) return node;
  for (const each of node.children ?? []) {
    const inner = holding(each);
    if (inner.children?.some((one) => one.kind === "component")) return inner;
  }
  return node;
}

test("test_ver116_r_a_layer_set_in_molecular_is_drawn_by_mesos_structure", { tags: ["ci"] }, async () => {
  // Meso draws its molecular model's list: a layer Molecular adds is drawn here too, on the topic both suites'
  // molecules read again on (RUL-8.14-4).
  await show("density", true);
  await eventually(() => molecule().representations).toBe(1);
  const { children } = holding((scene().document as { root: Node }).root);
  children?.push(structuredClone(children[0]));
  page.changed(LAYERS);
  await eventually(() => molecule().representations).toBe(2);
  await rested();
  children?.pop();
  page.changed(LAYERS);
  await eventually(() => molecule().representations).toBe(1);
  await rested();
  expect(page.errors).toEqual([]);
});
