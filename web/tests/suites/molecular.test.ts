// VER-106 (b), (d) to (j), (l) and (m), and VER-116 (r) and (s), on the page's side: Molecular's forms, molecule,
// table and chart over the recorded pore, its deposited model `pore` and the one prepared from it. What a write changes
// of an answer is changed here as the server changes it, which test_gui_molecular_side.py holds to the library.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent, page as window_ } from "vitest/browser";
import type { MoleculeScene, PlotScene, TableScene } from "../../src/scenes";
import { all, eventually, type Field, focusedField, found, note, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";
import { shot } from "../views/helpers";

const PORE = "pore";
const PREPARED = "pore-prepared";
const TOPIC = "molecular:model";
const SOURCE = "structure.source.path";
const STATES = "molecular/states";
type Tool = "prepare" | "ensemble" | "protonation" | "edit" | "view" | "exposed";
type Point = [number, number];

const pane = (tool: Tool, model = PREPARED): string => `molecular/pane?item=molecular/${model}&tool=molecular:${tool}`;
const sceneOf = (part: string, model = PREPARED): string => `molecular/scene?model=${model}&part=${part}`;
const GROUPS = `molecular/groups?model=${PREPARED}`;
const TITRATION = `molecular/titration?model=${PREPARED}`;

/** The id of a view of `model`, as the page names it. */
function viewOf(kind: string, read: string, title: string, part: string | null = null, model = PREPARED): string {
  const subject = {
    item: `molecular/${model}`,
    model,
    ...(part && { part }),
    source: `molecular/${read}`,
    title: `${title}, ${model}`,
  };
  return `views:${kind}?${Object.entries(subject)
    .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
    .join("&")}`;
}
const STRUCTURE = viewOf("molecule", "scene", "Structure", "structure");
const ORIENTATION = viewOf("molecule", "scene", "Orientation", "orientation");
const GROUPS_VIEW = viewOf("table", "groups", "Titratable groups");
const TITRATION_VIEW = viewOf("plot", "titration", "Net charge against pH");
/** A selector within a view: an apostrophe in its id is a part of the id. */
const within = (view: string, inner: string): string => `[data-view-id="${view}"] ${inner}`;

const form = (tool: Tool, inner = ""): string => `[data-region='properties'] [data-tool='molecular:${tool}'] ${inner}`;
const field = (tool: Tool, path: string, inner = ""): string => form(tool, `[data-field='${path}'] ${inner}`);
const action = (tool: Tool, id: string): string => form(tool, `button[data-action='${id}']`);
const build = (tool: Tool): string =>
  `[data-region='properties'] .np-Footer[data-tool='molecular:${tool}'] button[data-action='build']`;
const row = (tool: Tool, model = PREPARED): string => `[data-tool-row='molecular/${model}#molecular:${tool}']`;

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("molecular/pore");
});
beforeEach(async () => {
  await commands.mouse([{ do: "move", x: window.innerWidth - 1, y: window.innerHeight - 1 }]);
  await page.fresh();
});

// -- What the page reads and writes ---------------------------------------------------------------------------------

const answer = <T>(read: string): T => page.answers[read] as T;
const scene = (part = "structure", model = PREPARED): MoleculeScene => answer<MoleculeScene>(sceneOf(part, model));

interface Section {
  title: string | null;
  notes: Record<string, unknown>[];
  fields: Field[];
  tables: { id: string; rows: Row[] }[];
  actions: { id: string; label: string; held: string | null }[];
}
interface Row {
  id: string;
  label: string;
  lines: string[];
  fields: Field[];
  actions: unknown[];
}
const sections = (tool: Tool, model = PREPARED): Section[] =>
  answer<{ sections: Section[] }>(pane(tool, model)).sections;
const fieldOf = (tool: Tool, id: string, model = PREPARED): Field =>
  sections(tool, model)
    .flatMap((each) => each.fields)
    .find((each) => each.id === id) as Field;
const tableOf = (tool: Tool, id: string): { rows: Row[] } =>
  sections(tool)
    .flatMap((each) => each.tables)
    .find((each) => each.id === id) as { rows: Row[] };
const states = (model = PREPARED) =>
  answer<Record<string, Record<string, { state: string; word: string }>>>(STATES)[`molecular/${model}`];

/** The values each write named `name` sent, less the project. */
function sent(name: string): Record<string, unknown>[] {
  return page.writes
    .filter((each) => each.name === `molecular/${name}`)
    .map(({ values: { root, ...values } }) => {
      expect(root).toBe("/project");
      return values;
    });
}
const set = (tool: Tool, values: Record<string, unknown>, model = PREPARED) => ({
  item: `molecular/${model}`,
  tool: `molecular:${tool}`,
  ...values,
});

/** Answer the write `name` as the server does: the answers changed by `change`, then the topics named. */
function answering(name: string, change: (values: Record<string, never>) => unknown, topics: string[] = [TOPIC]): void {
  page.answers[`write/molecular/${name}`] = (values: Record<string, unknown>) => {
    const value = change(values as Record<string, never>) ?? null;
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value, topics })]);
  };
}

// -- What a tool shows ----------------------------------------------------------------------------------------------

interface Probe {
  camera: { position: number[]; target: number[]; up: number[] };
  busy: boolean;
  builds: number;
  loads: number;
  draws: number;
  representations: number;
  picked: string[];
  background: string;
  cut: boolean;
  clicks: number;
  clicked: string | null;
}
const molecule = (view = STRUCTURE): Probe => page.probe(view) as unknown as Probe;

/** Wait until the molecule is loaded and its camera has stopped. */
async function rested(view = STRUCTURE): Promise<void> {
  await eventually(() => molecule(view)?.loads ?? 0).toBeGreaterThan(0);
  await eventually(() => molecule(view).busy).toBe(false);
  let last = "";
  let held = 0;
  await eventually(async () => {
    await new Promise((done) => requestAnimationFrame(done));
    const now = JSON.stringify([molecule(view).draws, molecule(view).camera]);
    held = now === last ? held + 1 : 0;
    last = now;
    return held;
  }).toBeGreaterThanOrEqual(20);
}

/** Draw no molecule, whose load most of these tests would wait for and none of them reads. */
function noMolecule(): void {
  for (const model of [PORE, PREPARED])
    for (const part of ["orientation", "structure"])
      Object.assign(scene(part, model), {
        document: { metadata: { version: "1.4" }, root: { kind: "root", children: [] } },
        files: {},
        empty: "No atoms are drawn.",
      });
}

/** Show `tool` of a model of the pore, its views drawn, with the molecule where the test reads it. */
async function show(tool: Tool, model = PREPARED, drawn = false): Promise<void> {
  if (!drawn) noMolecule();
  await page.execute("app:show-tool", { item: `molecular/${model}`, tool: `molecular:${tool}` });
  await found(tool === "exposed" ? field(tool, "expose") : form(tool, "[data-table='built']"));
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
const boxed = (box: string): string | undefined => all<HTMLInputElement>(`${box} input`)[0]?.value;
const fileReads = (): string[] => page.asked.filter((each) => each.startsWith("molecular/file"));

// -- The tests ------------------------------------------------------------------------------------------------------

test("test_ver106_b_the_deposited_build_is_blocked_by_the_orientation_check_in_plain_words", {
  tags: ["ci"],
}, async () => {
  // The words are the server's: what the page must not do is drop one, or its detail, or link another tool's field.
  const title = "The structure is tilted from the z axis";
  const lines = [
    "The pore's axis is 22.89° from the file's z axis. At most 10° is allowed, so that +z names the cis end.",
    "Open Prepare structure, estimate the tilt, save the prepared structure and build again.",
  ];
  const detail = ["Orientation gate: the detected axis is 22.89 degrees from the file's z, against a limit of 10."];
  await show("prepare", PORE);
  answering("set", () => {
    const blocked = { state: "blocked", word: "blocked" };
    Object.assign(states(PORE), { "molecular:prepare": blocked, "molecular:ensemble": blocked });
    for (const tool of ["prepare", "ensemble"] as const) {
      const head = sections(tool, PORE).find((each) => each.actions.some(({ id }) => id === "build")) as Section;
      const like = head.actions.find(({ id }) => id === "build");
      const link = { ...structuredClone(like), id: "show", label: "Structure file", primary: false, field: SOURCE };
      head.notes.push(note("refusal", title, lines, { tone: "error", verdict: true, detail, actions: [link] }));
    }
  }, [TOPIC, "frame:queue"]);
  await pressed(build("prepare"));
  await found(`${row("prepare", PORE)}[data-state='blocked']`);
  await pressed(`${row("ensemble", PORE)}[data-state='blocked']`);
  const refusal = form("ensemble", "[data-note='refusal']");
  await eventually(() => all(`${refusal} .np-FormNoteTitle`)[0]?.textContent).toBe(`Error: ${title}`);
  await pressed(`${refusal} details summary`);
  expect(all(`${refusal} .np-FormNoteLine`).map((each) => each.textContent)).toEqual([...lines, ...detail]);
  // The file is a field of *Prepare structure*, which its link shows.
  await pressed(`${refusal} [data-field-link='${SOURCE}']`);
  await eventually(focusedField).toBe(SOURCE);
  const selected = all("[role='row'][aria-selected='true'] [data-tool-row]").map((each) => each.dataset.toolRow);
  expect(selected).toEqual([`molecular/${PORE}#molecular:prepare`]);
  expect(sent("set")).toEqual([set("prepare", { action: "build" }, PORE)]);
  expect(page.errors).toEqual([]);
});

test("test_ver106_d_structure_builds_its_viewer_once_through_four_tools_and_orientation_once", {
  tags: ["ci"],
}, async () => {
  await show("prepare", PREPARED, true);
  await rested(ORIENTATION);
  expect(molecule(ORIENTATION).builds).toBe(1);
  const builds = [];
  for (const tool of ["ensemble", "protonation", "edit", "view"] as const) {
    await show(tool, PREPARED, true);
    await rested();
    builds.push(molecule().builds);
  }
  expect(builds).toEqual([1, 1, 1, 1]);
  expect(page.errors).toEqual([]);
});

/** The window's points deep inside what the molecule's canvas draws, the nearest its middle first. */
async function drawnPoints(count: number): Promise<{ x: number; y: number }[]> {
  const canvas = await found<HTMLCanvasElement>(within(STRUCTURE, "canvas"));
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
  const span = [-3, -2, -1, 0, 1, 2, 3];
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

/** Hold the residue `key` picked, as the server's answers then give it: none where null. */
function hold(key: string | null): void {
  scene().picked = key === null ? [] : [key];
  answer<TableScene>(GROUPS).picked = key === null ? [] : [key];
}
/** Answer the pick's write: the residue picked, and none where it was the one picked. */
function picking(): void {
  answering("pick", ({ key }) => {
    const now = scene().picked?.[0] === key ? null : key;
    hold(now);
    return now;
  });
}

test("test_ver106_e_a_residue_found_by_keys_and_one_clicked_are_drawn_selected_with_no_file_read", {
  tags: ["ci"],
}, async () => {
  // *Protonation*'s curve stands under the molecule: a taller window keeps the molecule large enough to be clicked.
  await window_.viewport(1280, 1200);
  await show("protonation", PREPARED, true);
  await rested();
  const { loads } = molecule();
  const reads = fileReads().length;
  expect(reads).toBeGreaterThan(0);
  picking();
  answering("set", () => hold("A:129"));
  await typed(field("protonation", "look.find", "input"), "GLU 129");
  await eventually(() => molecule().picked).toEqual(["A:129"]);
  expect(sent("set")).toEqual([set("protonation", { field: "look.find", value: "GLU 129" })]);

  await rested();
  // A click on the residue typed unpicks it, and the next point is clicked.
  for (const point of await drawnPoints(24)) {
    const { clicks } = molecule();
    await commands.mouse([{ do: "click", ...point }]);
    await eventually(() => molecule().clicks).toBeGreaterThan(clicks);
    if (![null, "A:129"].includes(molecule().clicked)) break;
    // A click turns the camera to its residue, and one made while it turns finds none.
    await page.quiet();
    await rested();
  }
  const { clicked } = molecule();
  expect(clicked).toMatch(/^[A-L]:1[0-3]\d$/);
  expect(clicked).not.toBe("A:129");
  expect(sent("pick").at(-1)).toEqual({ model: PREPARED, key: clicked });
  await eventually(() => molecule().picked).toEqual([clicked]);
  expect(molecule().loads).toBe(loads);
  expect(fileReads()).toHaveLength(reads);
  expect(page.errors).toEqual([]);
});

test("test_ver106_f_the_groups_table_holds_each_group_as_its_text_picks_by_enter_and_filters", {
  tags: ["ci"],
}, async () => {
  await show("protonation", PREPARED, true);
  await rested();
  picking();
  const drawnRows = (): HTMLElement[] => all(within(GROUPS_VIEW, "tbody tr"));
  const { rows, keys: given } = answer<TableScene>(GROUPS);
  expect(rows.length).toBeGreaterThan(0);
  await eventually(() => drawnRows().length).toBe(rows.length);
  expect(drawnRows().map((each) => [...each.children].map((cell) => cell.textContent))).toEqual(rows);
  expect(drawnRows().map((each) => each.dataset.key)).toEqual(given);

  (await found(within(GROUPS_VIEW, ".np-views-table-body"))).focus();
  await keys("{ArrowDown}{ArrowDown}{ArrowDown}{Enter}");
  const entered = given?.[2];
  await eventually(() => molecule().picked).toEqual([entered]);
  expect(sent("pick")).toEqual([{ model: PREPARED, key: entered }]);
  await eventually(() => all(within(GROUPS_VIEW, "tbody tr[data-picked]")).map((each) => each.dataset.key)).toEqual(
    given?.filter((each) => each === entered),
  );

  const filter = await found<HTMLInputElement>(within(GROUPS_VIEW, "[data-filter]"));
  await userEvent.fill(filter, "GLU");
  const kept = rows.flatMap((cells, at) => (cells.join("").toLowerCase().includes("glu") ? [given?.[at]] : []));
  expect(kept.length).toBeGreaterThan(0);
  expect(kept.length).toBeLessThan(rows.length);
  await eventually(() =>
    drawnRows()
      .filter((each) => !each.hidden)
      .map((each) => each.dataset.key),
  ).toEqual(kept);
  expect(all(within(GROUPS_VIEW, "[data-count]"))[0].textContent).toBe(`${kept.length} of ${rows.length} rows`);
  await userEvent.fill(filter, "");

  const net = tableOf("protonation", "built").rows.find((each) => each.id === "Net charge per frame") as Row;
  const line = form("protonation", "[data-table='built'] [data-row='Net charge per frame'] .np-TableLine");
  expect(all(line).map((each) => each.textContent)).toEqual(net.lines);
  expect(page.errors).toEqual([]);
});

const PH = "charge.ph";

test("test_ver106_g_a_typed_ph_stands_in_the_file_unbuilds_protonation_and_a_build_builds_it", {
  tags: ["ci"],
}, async () => {
  await show("protonation");
  await found(`${row("protonation")}[data-state='built']`);
  answering("set", ({ action: done, value }) => {
    if (done === undefined) Object.assign(fieldOf("protonation", PH), { value: Number(value), changed: "value" });
    states()["molecular:protonation"] =
      done === undefined ? { state: "empty", word: "not built" } : { state: "building", word: "building" };
  });
  await typed(field("protonation", PH, "input"), "6.5");
  const emptied = await found(`${row("protonation")}[data-state='empty']`);
  expect(emptied.title).toBe("Protonation: not built");
  await eventually(() => boxed(field("protonation", PH))).toBe("6.5");
  await pressed(build("protonation"));
  await found(`${row("protonation")}[data-state='building']`);
  // The build runs in the queue, whose topic its end names.
  states()["molecular:protonation"] = { state: "built", word: "built" };
  page.changed("frame:queue");
  await found(`${row("protonation")}[data-state='built']`);
  expect(sent("set")).toEqual([
    set("protonation", { field: PH, value: "6.5" }),
    set("protonation", { action: "build" }),
  ]);
  expect(page.errors).toEqual([]);
});

test("test_ver106_h_an_edit_saved_as_a_linked_variant_is_selected_and_moves_the_charge_by_twelve", {
  tags: ["ci"],
}, async () => {
  // The variant's file and its charge are the server's; the page sends each part of the edit and follows the variant.
  const variant = `${PREPARED}-variant`;
  await show("edit");
  answering(
    "set",
    ({ action: done, field: path, value }) => {
      const adding = sections("edit").find((each) => each.actions.some(({ id }) => id === "add-edit")) as Section;
      if (path === "edit.number") fieldOf("edit", path).value = Number(value);
      else if (path !== undefined) {
        fieldOf("edit", path).value = value;
        if (path === "edit.kind") {
          const like = fieldOf("protonation", PH);
          const number = {
            ...structuredClone(like),
            id: "edit.number",
            label: "Charge change",
            value: null,
            unit: "e",
          };
          adding.fields = [...adding.fields.filter(({ id }) => id !== "edit.state"), number as Field];
        }
      } else if (done === "add-edit") {
        adding.notes.push(note("staged", "", ["Not saved yet: save them as a variant."], { tone: "warning" }));
        const [like] = tableOf("edit", "built").rows;
        const lines = ["12 copies: +12 e, the net charge from −24 e to −12 e."];
        tableOf("edit", "edits").rows.push({
          ...structuredClone(like),
          id: "0",
          label: "GLU 129: charge change 1",
          lines,
        });
        const saving = sections("edit")
          .flatMap((each) => each.actions)
          .find(({ id }) => id === "save-variant");
        Object.assign(saving ?? {}, { held: null });
      } else {
        const { molecular } = answer<{ items: Record<string, unknown[]> }>("frame/project").items;
        molecular.push({ name: variant, changed: false, refused: false });
        // The variant's answers are its parent's own.
        for (const key of Object.keys(page.answers)) {
          if (!key.startsWith("molecular/") || !key.includes(PREPARED)) continue;
          page.answers[key.replace(PREPARED, variant)] ??= page.answers[key];
        }
        answer<Record<string, unknown>>(STATES)[`molecular/${variant}`] = structuredClone(states());
        return { select: `molecular/${variant}` };
      }
      return null;
    },
    [TOPIC, "frame:project"],
  );
  await userEvent.fill(await found(field("edit", "edit.residue", "input")), "GLU 129");
  await pressed("[role='option'][data-key='GLU 129']");
  await eventually(() => boxed(field("edit", "edit.residue"))).toBe("GLU 129");
  await chosen(field("edit", "edit.kind"), "charge_change_e");
  await typed(field("edit", "edit.number", "input"), "1");
  await eventually(() => boxed(field("edit", "edit.number"))).toBe("1");
  await pressed(action("edit", "add-edit"));
  await found(form("edit", "[data-note='staged']"));
  const label = form("edit", "[data-table='edits'] [data-row='0'] .np-TableLabel");
  await eventually(() => all(label)[0]?.textContent).toBe("GLU 129: charge change 1");
  await pressed(action("edit", "save-variant"));
  await eventually(() => page.state().selection).toBe(`molecular/${variant}`);
  await found(row("protonation", variant));
  expect(sent("set")).toEqual([
    set("edit", { field: "edit.residue", value: "GLU 129" }),
    set("edit", { field: "edit.kind", value: "charge_change_e" }),
    set("edit", { field: "edit.number", value: "1" }),
    set("edit", { action: "add-edit" }),
    set("edit", { action: "save-variant" }),
  ]);
  expect(page.errors).toEqual([]);
});

test("test_ver106_i_a_file_from_this_computer_stands_in_the_inputs_with_its_bytes_and_is_named", {
  tags: ["ci"],
}, async () => {
  await show("prepare", PORE);
  answering("set", () => {
    fieldOf("prepare", SOURCE, PORE).value = "../../inputs/sent.pdb";
  });
  const text = "ATOM      1  N   LEU A 100       1.000   2.000   3.000  1.00  0.00           N\n";
  const file = new File([text], "sent.pdb", { type: "chemical/x-pdb" });
  await userEvent.upload(await found(field("prepare", SOURCE, "[data-file-input]")), file);
  await eventually(() => all(field("prepare", SOURCE, "[data-file-name]"))[0]?.textContent).toBe("sent.pdb");
  const [write] = page.writes.filter((each) => each.name === "molecular/set");
  expect(write.values).toMatchObject({ root: "/project", ...set("prepare", { field: SOURCE }, PORE) });
  expect(write.files.file.name).toBe("sent.pdb");
  expect(await write.files.file.text()).toBe(text);
  expect(page.errors).toEqual([]);
});

test("test_ver106_j_a_value_exposed_stands_under_its_leaf_and_is_listed_under_its_label", async () => {
  await show("exposed");
  const { choices } = fieldOf("exposed", "expose") as Field & { choices: { value: string; label: string }[] };
  const [{ value: path, label }] = choices;
  const leaf = path.split(".").at(-1) as string;
  answering("set", () => {
    const { rows } = tableOf("exposed", "exposed");
    rows.push({ ...structuredClone(rows[0]), id: path, label });
    answer<TableScene>(`molecular/exposed?model=${PREPARED}`).rows.push([label, leaf, "", "e", ""]);
  });
  await chosen(field("exposed", "expose"), path);
  const shown = form("exposed", `[data-table='exposed'] [data-row='${path}'] .np-TableLabel`);
  await eventually(() => all(shown)[0]?.textContent).toMatch(new RegExp(`^${label}`));
  const listed = (): string[][] =>
    all(within(viewOf("table", "exposed", "Exposed values"), "tbody tr")).map((each) =>
      [...each.children].map((cell) => cell.textContent ?? ""),
    );
  await eventually(() => listed().find(([first]) => first === label)?.[1]).toBe(leaf);
  expect(sent("set")).toEqual([set("exposed", { field: "expose", value: path })]);
  expect(page.errors).toEqual([]);
});

const NEAR_BLACK = "#0d0f13";
const WHITE = "#ffffff";

test("test_ver106_l_views_background_is_the_models_own_and_as_in_the_settings_restores_it", {
  tags: ["ci"],
}, async () => {
  await show("view", PREPARED, true);
  answering("set", ({ item, value }) => {
    expect(item).toBe(`molecular/${PREPARED}`);
    fieldOf("view", "look.background").value = value;
    scene().background = value === "white" ? WHITE : NEAR_BLACK;
  });
  const others = viewOf("molecule", "scene", "Structure", "structure", PORE);
  await chosen(field("view", "look.background"), "white");
  await eventually(() => molecule().background).toBe(WHITE);
  await rested();
  await show("view", PORE, true);
  await rested(others);
  expect(molecule(others).background).toBe(NEAR_BLACK);
  await show("view", PREPARED, true);
  await rested();
  await chosen(field("view", "look.background"), "settings");
  await eventually(() => molecule().background).toBe(NEAR_BLACK);
  await rested();
  expect(sent("set")).toEqual(["white", "settings"].map((value) => set("view", { field: "look.background", value })));
  expect(page.errors).toEqual([]);
});

interface Node {
  kind: string;
  params?: Record<string, unknown>;
  children?: Node[];
}
/** The nodes of `kind` in a scene's document, and the node that holds the first of them. */
function nodes(kind: string, part = "structure"): { of: Node; each: Node[] } {
  const inner = (node: Node): { of: Node; each: Node[] } | null => {
    const each = (node.children ?? []).filter((one) => one.kind === kind);
    if (each.length > 0) return { of: node, each };
    for (const one of node.children ?? []) {
      const below = inner(one);
      if (below !== null) return below;
    }
    return null;
  };
  const hit = inner((scene(part).document as { root: Node }).root);
  if (hit === null) throw new Error(`the scene's document holds no ${kind}`);
  return hit;
}

test("test_ver106_m_with_the_front_half_cut_away_no_atom_is_drawn_in_front_of_the_cut", { tags: ["ci"] }, async () => {
  await show("view", PREPARED, true);
  await rested();
  answering("switch", ({ on }) => {
    for (const each of scene().switches ?? []) each.on = on;
    // The plane through the axis that faces the camera, which looks along +y, as the server's cut document has them.
    const plane = { type: "plane", point: [0, 0, 0], normal: [0, 1, 0], invert: true };
    nodes("representation").each[0].children?.push({ kind: "clip", params: plane });
    const camera = { target: [0, 0, -1.5], position: [0, -105.7, -1.5], up: [0, 0, 1] };
    (scene().document as { root: Node }).root.children?.push({ kind: "camera", params: camera });
    return on;
  });
  // The cut is the strip's switch, no longer a toggle of *View*'s form.
  const button = within(STRUCTURE, "[data-switches] button[data-tool='cut']");
  await pressed(button);
  await eventually(() => molecule().cut).toBe(true);
  await eventually(() => all(button)[0].getAttribute("aria-pressed")).toBe("true");
  await rested();
  const front = page.measure(STRUCTURE, "front") as { ahead: number; picks: number };
  expect(front.ahead).toBe(0);
  expect(front.picks).toBeGreaterThanOrEqual(1);
  expect(all(field("view", "look.clip"))).toEqual([]);
  expect(sent("switch")).toEqual([{ model: PREPARED, id: "cut", on: true }]);
  expect(page.errors).toEqual([]);
});

const LAYERS = "molecular:layers";

test("test_ver116_r_a_layer_added_draws_with_the_camera_kept_no_structure_read_and_ctrl_z_drops_it", {
  tags: ["ci"],
}, async () => {
  // A changed list drawn anew from the files read again, or framed anew, would lose the user's view at each change of a
  // layer (D3); the list is the project's, so an undo takes it.
  await show("view", PREPARED, true);
  await rested();
  expect(molecule().representations).toBe(1);
  const { camera } = molecule();
  const structures = (): string[] => fileReads().filter((each) => each.includes("what=structure"));
  const reads = structures().length;
  const label = `Layers of molecular model ${PREPARED}`;
  const history = (undo: string | null): void => {
    page.answers["frame/history"] = { undo, redo: null };
  };
  answering("set", () => {
    const { of, each } = nodes("component");
    of.children?.push(structuredClone(each[0]));
    const { rows } = tableOf("view", "layers");
    rows.push({ ...structuredClone(rows[0]), id: "1", label: "Layer 2" });
    history(label);
  }, [TOPIC, LAYERS, "frame:history"]);
  await pressed(action("view", "add-layer"));
  await eventually(() => [molecule().representations, molecule().busy]).toEqual([2, false]);
  await rested();
  expect(sent("set")).toEqual([set("view", { action: "add-layer" })]);
  expect(structures()).toHaveLength(reads);
  for (const part of ["position", "target", "up"] as const)
    for (const [at, value] of camera[part].entries())
      expect(Math.abs(molecule().camera[part][at] - value)).toBeLessThanOrEqual(1e-6 * Math.max(1, Math.abs(value)));

  page.answers["write/frame/undo"] = () => {
    nodes("component").of.children?.pop();
    tableOf("view", "layers").rows.pop();
    history(null);
    queueMicrotask(() => page.changed(TOPIC, LAYERS, "frame:history"));
    return { label, item: `molecular/${PREPARED}`, path: null, tool: "molecular:view", values: null };
  };
  (document.activeElement as HTMLElement | null)?.blur();
  await eventually(() => (page.state().history as { undo: string | null }).undo).toBe(label);
  await keys("{Control>}z{/Control}");
  await eventually(() => [molecule().representations, molecule().busy]).toEqual([1, false]);
  await rested();
  expect(all(form("view", "[data-table='layers'] li.np-TableRow"))).toHaveLength(1);
  expect(page.errors).toEqual([]);
});

test("test_ver116_s_a_typed_tilt_turns_orientation_with_no_save", { tags: ["ci"] }, async () => {
  // A typed draft drawn nowhere until it is saved left the user guessing (REV-243): the page draws the structure moved
  // by the scene's own transform, and sends no save. The transform is test_gui_molecular_side.py's.
  await show("prepare", PREPARED, true);
  await rested(ORIENTATION);
  const { loads } = molecule(ORIENTATION);
  const [x, y, z] = page.measure(ORIENTATION, "centroid") as number[];
  const [cos, sin] = [Math.cos(Math.PI / 6), Math.sin(Math.PI / 6)];
  const shift = [30, -20, 10];
  answering("set", ({ value }) => {
    fieldOf("prepare", "prepare.tilt").value = Number(value);
    // Turned by 30° about x, each column of the rotation in turn.
    const params = { rotation: [1, 0, 0, 0, cos, sin, 0, -sin, cos], translation: shift };
    nodes("component", "orientation").of.children?.unshift({ kind: "transform", params });
    scene("orientation").framing = "turned";
  });
  await typed(field("prepare", "prepare.tilt", "input"), "30");
  await eventually(() => molecule(ORIENTATION).loads).toBeGreaterThan(loads);
  await rested(ORIENTATION);
  const centre = page.measure(ORIENTATION, "centroid") as number[];
  const moved = [x + shift[0], cos * y - sin * z + shift[1], sin * y + cos * z + shift[2]];
  for (const [at, value] of moved.entries()) expect(Math.abs(centre[at] - value)).toBeLessThanOrEqual(1e-3);
  expect(sent("set")).toEqual([set("prepare", { field: "prepare.tilt", value: "30" })]);
  expect(all(".np-ViewRefusal:not([hidden])")).toEqual([]);
  expect(page.errors).toEqual([]);
});

test("test_ver116_s_residue_typed_into_lists_the_residues_that_match_and_takes_the_one_picked", {
  tags: ["ci"],
}, async () => {
  // A box that filtered nothing, or matched by the start of the name alone, would list another set than the residues
  // whose name holds the text typed.
  await show("edit");
  answering("set", ({ value }) => {
    fieldOf("edit", "edit.residue").value = value;
  });
  const { choices } = fieldOf("edit", "edit.residue") as Field & { choices: { value: string; label: string }[] };
  const matching = choices.filter((each) => each.label.includes("12")).map((each) => each.value);
  expect(matching.length).toBeGreaterThan(0);
  expect(matching.length).toBeLessThan(choices.length);
  const box = field("edit", "edit.residue");
  await userEvent.fill(await found(`${box} input`), "12");
  await eventually(() => all("[role='listbox'] [role='option']").map((each) => each.dataset.key)).toEqual(matching);
  const last = matching.at(-1) as string;
  await pressed(`[role='option'][data-key='${last}']`);
  await eventually(() => boxed(box)).toBe(last);
  await eventually(() => sent("set")).toEqual([set("edit", { field: "edit.residue", value: last })]);
  expect(page.errors).toEqual([]);
});

test("test_ver116_s_a_marker_of_the_curve_picks_its_residue_and_the_link_shows_charge_edit_with_it", {
  tags: ["ci"],
}, async () => {
  // A marker that sent another group's key, or a link that showed *Charge edit* with the edit it held before, would
  // each look plausible on the page.
  await show("protonation", PREPARED, true);
  await rested();
  const { series, picks } = answer<PlotScene>(TITRATION) as unknown as {
    series: { id: string }[];
    picks: Record<string, string[]>;
  };
  const [key] = picks.groups;
  const residue = "GLU 129";
  answering("pick", ({ key: sentKey }) => {
    hold(sentKey);
    const [head] = sections("protonation");
    const like = sections("protonation").flatMap((each) => each.actions)[0];
    const args = { item: `molecular/${PREPARED}`, tool: "molecular:edit" };
    const link = {
      ...structuredClone(like),
      id: "show-edit",
      label: "Edit its charge",
      command: "app:show-tool",
      args,
    };
    head.notes.push(note("picked", "Residue picked", [`${residue}, chain A`], { actions: [link] }));
    return sentKey;
  });
  answering("shown", ({ tool }) => {
    if (tool === "molecular:edit") fieldOf("edit", "edit.residue").value = residue;
    return true;
  });
  // From the first series, up wraps to the last, the groups' markers; Home their first.
  expect(series.at(-1)?.id).toBe("groups");
  (await found(within(TITRATION_VIEW, "[role='application']"))).focus();
  await keys("{ArrowUp}{Home}{Enter}");
  await eventually(() => sent("pick")).toEqual([{ model: PREPARED, key }]);
  await eventually(() => molecule().picked).toEqual([key]);
  const picked = form("protonation", "[data-note='picked']");
  await eventually(() => all(`${picked} .np-FormNoteLine`)[0]?.textContent).toBe(`${residue}, chain A`);
  await pressed(`${picked} [data-action='show-edit']`);
  await found(form("edit", "[data-table='built']"));
  await eventually(() => boxed(field("edit", "edit.residue"))).toBe(residue);
  expect(page.state().selection).toBe(`molecular/${PREPARED}`);
  await rested();
  expect(page.errors).toEqual([]);
});
