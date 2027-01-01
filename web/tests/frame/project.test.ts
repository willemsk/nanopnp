// VER-120 (i), (j) and (m), on the page's side: the project tree and the project map, over the recorded project of
// three studies that share their models, and the note over a model they share.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent, page as window_ } from "vitest/browser";
import { aim, press } from "../browser";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import { all, button, eventually, first, focused, found, items, named, pressed } from "./frame";
import {
  back,
  CHARGE_MAP,
  marked,
  placeOf,
  STUDIES,
  type Study,
  stands,
  TREE,
  toolRow,
  treeOf,
  unfold,
  WALK,
  walked,
} from "./tree";

const TUBE = "charged-tube";
const MAP = "[data-view-id='study:map']";
const formOf = (tool: string): string => `[data-region='properties'] [data-tool='${tool}']`;

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("project/shared");
});
beforeEach(() => page.fresh());

test("test_ver120_i_each_row_shows_its_suite_and_tool_and_back_walks_them_all_first_of_three", WALK, () =>
  walked(page, 0),
);
test("test_ver120_i_each_row_shows_its_suite_and_tool_and_back_walks_them_all_second_of_three", WALK, () =>
  walked(page, 1),
);
test("test_ver120_i_each_row_shows_its_suite_and_tool_and_back_walks_them_all_third_of_three", WALK, () =>
  walked(page, 2),
);

test("test_ver120_i_models_carry_their_marks_and_the_filter_keeps_what_is_changed", () => marked(page));

test("test_ver120_i_a_model_in_no_study_stands_at_the_foot_while_it_is_selected", { tags: ["ci"] }, async () => {
  const spare = "physics/spare";
  const row = "tr[data-key='project/physics/spare']";
  const foot = (): number => all(`${TREE} [data-item='${spare}']`).length;
  // The form of the model picked, as the write's topic has the page read it again.
  page.answers["write/library/pick"] = () => {
    const form = page.answers["library/form?item=library/use:unused&tool=library:models"] as { sections: unknown[] };
    const open = {
      id: "open",
      label: "Open in Physics",
      primary: true,
      command: "app:show-item",
      args: { item: spare },
    };
    form.sections.push({ title: "spare", notes: [], fields: [], tables: [], actions: [open] });
    queueMicrotask(() => page.changed("library:shown"));
    return { select: "library/use:unused" };
  };
  await found(STUDIES);
  await eventually(foot).toBe(0);
  // The foot's line counts the unused models and shows them in the Library.
  const line = "[data-region='rail'] .np-RailFoot button";
  await eventually(() => first(line).dataset.unused).toBe(String(treeOf(page).unused));
  await pressed(line);
  await pressed(row);
  await button("Open in Physics");
  expect(page.writes.filter((each) => each.name === "library/pick").map((each) => each.values)).toEqual([
    { root: "/project", key: "project/physics/spare" },
  ]);
  await eventually(foot).toBe(1);
  await pressed(toolRow(`${spare}#physics:conditions`));
  await stands(page, "physics", spare, "physics:conditions");
  await pressed(`${TREE} [data-item='study/second'] .np-RowLabel`);
  await eventually(foot).toBe(0);
  await back();
  await eventually(foot).toBe(1);
  await stands(page, "physics", spare, "physics:conditions");
  expect(page.errors).toEqual([]);
});

test("test_ver126_n_a_models_row_opens_its_first_tool_that_is_not_held", { tags: ["ci"] }, async () => {
  // A model that reads a PQR file holds every form before View, and opened on the first of them.
  const states = page.answers["molecular/states"] as Record<string, Record<string, { held?: boolean }>>;
  const tube = `molecular/${TUBE}`;
  expect(states[tube]["molecular:prepare"].held).toBe(true);
  await pressed(`${TREE} [data-item='${tube}'] .np-RowLabel`);
  await stands(page, "molecular", tube, "molecular:view");
  // An item shown with no tool of its own chosen shows the form of the same one.
  await page.execute("app:show-item", { item: "molecular/blank" });
  await found(formOf("molecular:prepare"));
  await page.execute("app:show-item", { item: tube });
  await found(formOf("molecular:view"));
  // A held form is still a row that opens.
  await pressed(toolRow(`${tube}#molecular:prepare`));
  await stands(page, "molecular", tube, "molecular:prepare");
  expect(page.errors).toEqual([]);
});

test("test_ver126_n_a_fork_and_a_clone_of_a_model_open_the_tool_its_own_row_opens", { tags: ["ci"] }, async () => {
  // Shown before the tree had read its states, a copy of a PQR model opened on a form that it holds.
  const tube = `molecular/${TUBE}`;
  const reads = Object.keys(page.answers).filter((key) => /^molecular\/.*charged-tube/.test(key));
  const states = page.answers["molecular/states"] as Record<string, unknown>;
  const made = (name: string) => () => {
    states[`molecular/${name}`] = states[tube];
    for (const key of reads) page.answers[key.replaceAll(/charged-tube(?=&|$)/g, name)] ??= page.answers[key];
    items(page).molecular.push({ name, changed: false, refused: false });
    queueMicrotask(() => page.changed("frame:project"));
    return { select: `molecular/${name}` };
  };
  page.answers["write/frame/fork-for-study"] = made("forked");
  page.answers["write/frame/clone-model"] = made("cloned");
  await unfold(page, TUBE);
  await press(() => found(`${TREE} [data-item='${tube}'] .np-RowLabel`), "click", "right");
  await pressed(() => named("[role='menuitem']", "Copy for this study"));
  await stands(page, "molecular", "molecular/forked", "molecular:view");
  await page.execute("app:clone-model", { item: tube });
  await userEvent.fill(await found<HTMLInputElement>("[role='dialog'] input"), "cloned");
  await button("Duplicate", "[role='dialog']");
  await eventually(() => page.state().selection).toBe("molecular/cloned");
  await found(formOf("molecular:view"));
  expect(all(formOf("molecular:prepare"))).toHaveLength(0);
  expect(page.errors).toEqual([]);
});

test("test_ver126_f_a_pqr_file_dropped_on_an_empty_model_shows_the_tool_its_write_names", {
  tags: ["ci"],
}, async () => {
  const blank = "molecular/blank";
  page.answers["write/molecular/set"] = { select: blank, tool: "molecular:view" };
  await page.execute("app:show-item", { item: blank });
  await found(formOf("molecular:prepare"));
  const zone = await found(".np-views-molecule-empty[data-drop]");
  const carried = new DataTransfer();
  carried.items.add(new File(["ATOM"], "ring.pqr"));
  zone.dispatchEvent(new DragEvent("drop", { dataTransfer: carried, bubbles: true, cancelable: true }));
  await stands(page, "molecular", blank, "molecular:view");
  expect(page.writes.filter((each) => each.name === "molecular/set")).toHaveLength(1);
  expect(page.errors).toEqual([]);
});

interface Cell {
  id: string;
  title: string;
  line: string;
  link: number | null;
  state: string;
  change: string;
  first: number;
  tools: { tool: string; state: string; word: string; tip: string }[];
  downstream: string[];
}
interface MapScene {
  columns: { study: string; headline: string | null }[];
  cells: Cell[];
}
const scene = (): MapScene => page.answers["study/map?study="] as MapScene;

async function mapInFront(): Promise<void> {
  await eventually(() => page.state().activeView).toBe("study:map");
  expect(page.state().suite).toBe("study");
  await found(`${MAP} [data-cell]`);
  // What each cell says comes by reads of its own.
  await page.quiet();
}
const cellOf = (id: string): string => `${MAP} [data-cell='${id}']`;
const root = (): Promise<void> => pressed(`${TREE} [data-root] .np-RowLabel`);

/** Each state's glyph on the map. */
const GLYPHS: Record<string, string> = {
  none: "\u2013",
  empty: "○",
  building: "●",
  built: "✓",
  stale: "↻",
  blocked: "✕",
};

test("test_ver142_o_the_project_map_marks_a_blocked_tool_with_its_reason_and_one_not_walked_with_a_dash", async () => {
  const [cell] = scene().cells.filter((each) => each.change === "continuum");
  const [blocked, unwalked, idle] = cell.tools;
  Object.assign(blocked, { state: "blocked", word: "blocked", tip: "The pore reaches outside the reservoir." });
  Object.assign(unwalked, { state: "none", word: "outline supplied", tip: "" });
  Object.assign(idle, { state: "none", word: "", tip: "" });
  await mapInFront();
  page.changed("study:study");
  const shown = () =>
    all(`${cellOf(cell.id)} [data-tool]`)
      .slice(0, 3)
      .map((tool) => [tool.querySelector(".np-study-state")?.textContent ?? null, tool.title]);
  await eventually(shown).toEqual([
    ["✕", "The pore reaches outside the reservoir."],
    ["\u2013", "outline supplied"],
    [null, ""],
  ]);
});

test("test_ver120_j_each_cell_shows_its_read_and_lights_what_a_change_of_it_reaches", { tags: ["ci"] }, async () => {
  await mapInFront();
  const { cells, columns } = scene();
  const drawn = () =>
    all(`${MAP} [data-cell]`).map((cell) => ({
      id: cell.dataset.cell,
      title: cell.querySelector(".np-study-celltitle")?.textContent,
      line: cell.querySelector(".np-study-line")?.textContent ?? "",
      link: cell.dataset.link === "" ? null : Number(cell.dataset.link),
      state: cell.querySelector<HTMLElement>("[data-main] .np-study-state")?.dataset.state ?? "none",
      // VER-142 (o): the glyph and the tooltip; no glyph for a tool that builds nothing.
      tools: all("[data-tool]", cell).map((tool) => [
        tool.dataset.tool,
        tool.querySelector(".np-study-state")?.textContent ?? null,
        tool.title,
      ]),
    }));
  const byId = <T extends { id?: string }>(each: T[]): T[] =>
    each.toSorted((a, b) => ((a.id ?? "") < (b.id ?? "") ? -1 : 1));
  await eventually(() => byId(drawn())).toEqual(
    byId(
      cells.map(({ id, title, line, link, state, tools, change }) => ({
        id,
        title,
        line,
        link,
        state,
        // A study's own cell opens its first tool by its title.
        tools: (change ? tools : tools.slice(1))
          .filter((each) => each.tool)
          .map(({ tool, state, word, tip }) => [
            tool,
            state === "none" && word === "" ? null : GLYPHS[state],
            tip || word,
          ]),
      })),
    ),
  );
  const headed = () =>
    all(`${MAP} .np-study-colhead`).map((head) => [
      head.dataset.study,
      head.querySelector(".np-study-headline")?.textContent,
    ]);
  await eventually(headed).toEqual(columns.map((each) => [each.study, each.headline ?? ""]));
  const heads = headed();
  const marks = (page.answers["frame/marks"] as { studies: Record<string, { headline: string | null }> }).studies;
  expect(Object.fromEntries(heads.map(([study, text]) => [study, text || null]))).toEqual(
    Object.fromEntries(Object.entries(marks).map(([study, mark]) => [study, mark.headline])),
  );
  // The model neighbours share stands over both their columns.
  const [span, start, end] = await still(() =>
    [`physics@${TUBE}`, `runs@${TUBE}`, "runs@second"].map((id) => first(cellOf(id)).getBoundingClientRect()),
  );
  expect([Math.round(span.left), Math.round(span.right)]).toEqual([Math.round(start.left), Math.round(end.right)]);

  const lit = (): string[] =>
    all(`${MAP} [data-lit]`)
      .map((each) => each.dataset.cell ?? "")
      .toSorted();
  for (const { id, downstream } of cells) {
    const main = `${cellOf(id)} [data-main]`;
    const reached = [...new Set(downstream)].toSorted();
    await commands.mouse([{ do: "move", ...(await aim(() => found(main))) }]);
    await eventually(lit).toEqual(reached);
    await focused(main);
    await eventually(lit, id).toEqual(reached);
    await commands.mouse([{ do: "move", x: 0, y: 0 }]);
  }

  page.answers["write/study/open"] = { select: `continuum/${TUBE}`, tool: CHARGE_MAP };
  await pressed(`${cellOf("physics@third")} [data-tool='physics:conditions']`);
  await stands(page, "physics", "physics/nacl-fork", "physics:conditions");
  await root();
  await pressed(`${cellOf(`charge@${TUBE}`)} [data-main]`);
  await stands(page, "meso", `continuum/${TUBE}`, CHARGE_MAP);
  expect(page.writes.filter((each) => each.name === "study/open").map((each) => each.values)).toEqual([
    { root: "/project", study: TUBE, pair: false },
  ]);
  await root();
  await pressed(`${cellOf("setup@second")} [data-tool='study:sweep']`);
  await stands(page, "study", "study/second", "study:sweep");
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver120_i_back_from_a_cell_of_the_map_shows_the_map_again", { tags: ["ci"] }, async () => {
  await mapInFront();
  await pressed(`${cellOf("physics@third")} [data-tool='physics:conditions']`);
  await stands(page, "physics", "physics/nacl-fork", "physics:conditions");
  await back();
  await mapInFront();
  // The study's own screen stands in the map's suite, with the same item and tool: the map is a place beside it.
  await pressed(toolRow(`${page.state().selection}#study:overview`));
  await eventually(() => page.state().activeView).not.toBe("study:map");
  await page.quiet();
  await back();
  await mapInFront();
  // Reached from another suite, the map leaves no place of the study's own views between them.
  await unfold(page, "third");
  await pressed(toolRow("study/third#study:overview"));
  await stands(page, "study", "study/third", "study:overview");
  await pressed(toolRow("physics/nacl-fork#physics:conditions"));
  await stands(page, "physics", "physics/nacl-fork", "physics:conditions");
  await root();
  await mapInFront();
  await back();
  await stands(page, "physics", "physics/nacl-fork", "physics:conditions");
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver120_i_back_shows_the_tab_that_was_in_front_among_a_tools_views", async () => {
  await mapInFront();
  const item = `study/${TUBE}`;
  await page.execute("app:show-tool", { item, tool: "study:runs" });
  await stands(page, "study", item, "study:runs");
  await page.quiet();
  const front = (): string => String(page.state().activeView);
  const [behind] = (page.state().groups as { views: string[]; active: string }[]).flatMap((group) =>
    group.views.filter((view) => view !== group.active && view.includes("manifest")),
  );
  await pressed("[data-region='views'] [title^='Manifest']");
  await eventually(front).toBe(behind);
  await pressed(toolRow(`${item}#study:setup`));
  await stands(page, "study", item, "study:setup");
  await back();
  await stands(page, "study", item, "study:runs");
  await eventually(front).toBe(behind);
  // A tab brought forward is no place of its own.
  await back();
  await mapInFront();
  expect(page.errors).toEqual([]);
});

/** Clone the study `third` five times, in every answer that lists a study. */
function eightStudies(): string[] {
  const names = [0, 1, 2, 3, 4].map((each) => `study-${each}`);
  const { cells, columns } = scene();
  const { studies } = treeOf(page);
  const states = page.answers["study/states"] as Record<string, unknown>;
  const marks = page.answers["frame/marks"] as { studies: Record<string, unknown> };
  const own = cells.filter((each) => each.id.endsWith("@third"));
  for (const name of names) {
    const first = columns.push({ ...columns[2], study: name }) - 1;
    const renamed = (id: string): string => id.replace(/@third$/, `@${name}`);
    for (const each of own)
      cells.push({ ...each, id: renamed(each.id), first, downstream: each.downstream.map(renamed) });
    studies.push({ ...studies[2], name });
    items(page).study.push({ ...items(page).study[2], name });
    states[`study/${name}`] = states["study/third"];
    marks.studies[name] = marks.studies.third;
  }
  return studies.map((each) => each.name);
}

test("test_ver120_j_eight_studies_scroll_sideways_with_the_stages_pinned_and_the_open_one_in_view", async () => {
  await window_.viewport(1280, 800);
  await mapInFront();
  const studies = eightStudies();
  page.changed("frame:project", "study:study");
  await eventually(() => all(`${MAP} .np-study-colhead`).length).toBe(8);
  const map = await found(`${MAP} .np-study-map`);
  const box = (each: Element): DOMRect => each.getBoundingClientRect();
  const stages = (): DOMRect[] => all(".np-study-stage", map).map(box);
  const edge = (): number => Math.max(...stages().map((each) => Math.abs(each.left - box(map).left)));
  const inView = (): string | null => {
    const open = map.querySelector<HTMLElement>(".np-study-colhead[data-open]");
    if (open === null) return null;
    const { left, right } = box(open);
    const names = Math.max(...stages().map((each) => each.right));
    return left >= names - 1 && right <= box(map).left + map.clientWidth + 1 ? (open.dataset.study ?? null) : null;
  };
  await eventually(() => map.scrollWidth - map.clientWidth).toBeGreaterThan(0);
  await eventually(() => [map.scrollLeft, edge()]).toEqual([0, 0]);
  for (const study of [studies[studies.length - 1], studies[0], studies[4]]) {
    await pressed(`${TREE} [data-item='study/${study}'] .np-Chevron`);
    await eventually(inView).toBe(study);
    await eventually(edge, "the stages' names at the left edge").toBeLessThanOrEqual(1);
  }
  expect(map.scrollLeft).toBeGreaterThan(0);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

test("test_ver120_j_the_arrows_walk_the_map_and_one_button_takes_the_tab_key", async () => {
  await mapInFront();
  const stops = (): number => all(`${MAP} .np-study-grid button[tabindex='0']`).length;
  await eventually(stops).toBe(1);
  const at = (): string | undefined => {
    const cell = document.activeElement?.closest<HTMLElement>("[data-cell], .np-study-colhead");
    return cell?.dataset.cell ?? cell?.dataset.study;
  };
  await focused(`${cellOf("molecular@second")} [data-main]`);
  // The column walked is kept through the cell that spans two.
  for (const cell of ["continuum@second", "charge@second", `physics@${TUBE}`, "setup@second"]) {
    await userEvent.keyboard("{ArrowDown}");
    await eventually(at).toBe(cell);
  }
  await userEvent.keyboard("{Home}");
  await eventually(at).toBe(`setup@${TUBE}`);
  await userEvent.keyboard("{End}");
  await eventually(at).toBe("setup@third");
  await eventually(stops).toBe(1);
  expect(page.errors).toEqual([]);
});

const NOTE = "[data-region='properties'] [data-note='shared']";
const noteText = (): string | undefined => all(NOTE)[0]?.textContent ?? undefined;

/** Fork the physics model of `study` in each answer that names it; give the fork's item. */
function forked(study: Study, marks: Record<string, { studies: string[]; runs: number }>): string {
  const was = study.models.physics;
  const name = `${was.name}-${study.name}`;
  const item = `physics/${name}`;
  study.models.physics = { ...was, name, item, fork: true, users: 1 };
  for (const each of treeOf(page).studies) if (each.models.physics.item === was.item) each.models.physics.users -= 1;
  items(page).physics.push({ name, changed: false, refused: false });
  marks[was.item].studies = marks[was.item].studies.filter((each) => each !== study.name);
  marks[item] = { studies: [study.name], runs: 0 };
  // The project's own fork of the same model stands for the new one, whose form says whose fork it is.
  for (const key of Object.keys(page.answers)) {
    const read = key.split("?")[0];
    if (/^physics\/\w+\?.*nacl-fork/.test(key))
      page.answers[read] ??= ({ tool }: Record<string, unknown>) =>
        page.answers[tool === undefined ? key : `${read}?item=physics/nacl-fork&tool=${tool}`];
  }
  return item;
}

test("test_ver120_m_the_note_over_a_shared_model_names_its_studies_and_a_fork_ends_it", { tags: ["ci"] }, async () => {
  const [item, tool] = [`physics/${TUBE}`, "physics:electrolyte"];
  const { models } = page.answers["frame/marks"] as { models: Record<string, { studies: string[]; runs: number }> };
  const mark = models[item];
  // The fork's study is reached too.
  expect(mark.studies).toEqual([TUBE, "second", "third"]);
  expect(mark.runs).toBeGreaterThan(1);
  await found(STUDIES);
  for (const each of ["physics:equations", tool]) {
    await page.execute("app:show-tool", { item, tool: each });
    await eventually(noteText).toContain("Shared by 3 studies");
    for (const study of mark.studies) await eventually(noteText).toContain(study);
    await eventually(noteText).toContain(
      `Their ${mark.runs} finished runs, including sweep points, would then no longer match the model.`,
    );
  }
  // A model one study uses has no note.
  await page.execute("app:show-item", { item: "molecular/blank" });
  await eventually(() => placeOf(page).item).toBe("molecular/blank");
  await eventually(noteText).toBeUndefined();

  page.answers["write/frame/fork-for-study"] = () => {
    const select = forked(treeOf(page).studies[0], models);
    queueMicrotask(() => page.changed("frame:project"));
    return { select };
  };
  await unfold(page, TUBE);
  await page.execute("app:show-tool", { item, tool });
  const action = `${NOTE} [data-action='fork-for-study']`;
  await eventually(() => first(action).textContent).toMatch(/^Copy for this study/);
  await pressed(action);
  const fork = `physics/${TUBE}-${TUBE}`;
  await stands(page, "physics", fork, tool);
  expect(page.writes.filter((each) => each.name === "frame/fork-for-study").map((each) => each.values)).toEqual([
    { root: "/project", study: TUBE, kind: "physics" },
  ]);
  await eventually(noteText).toBeUndefined();
  await eventually(() => all("[data-region='properties'] [data-note='fork']")[0]?.textContent).toContain(TUBE);
  await found(`${TREE} [data-item='${fork}']`);
  await page.quiet();
  expect(page.errors).toEqual([]);
});

/** Ask to delete the study at `at` from its row's menu, the server answering that `runs` of its runs stay. */
async function deleting(at: number, runs: number, sweeps = 0): Promise<string> {
  const { name } = treeOf(page).studies[at];
  page.answers["write/frame/delete-study"] = { runs, sweeps };
  await press(() => found(`${TREE} [data-item='study/${name}'] .np-StudyName`), "click", "right");
  await pressed(() => named("[role='menuitem']", "Delete…"));
  await found("[role='alertdialog']");
  return name;
}

const sent = () => page.writes.filter((each) => each.name === "frame/delete-study").map((each) => each.values);

test("test_ver126_n_delete_on_a_study_says_its_runs_and_sends_nothing_before_the_answer", async () => {
  // The question is asked with the confirmations off too: it cannot be taken for a reset, which they guard.
  const settings = page.answers["frame/settings"] as { id: string; value: unknown; source: string }[];
  Object.assign(settings.find((each) => each.id === "confirm") ?? {}, { value: false, source: "user" });
  page.changed("frame:settings");
  const name = await deleting(1, 12);
  const dialog = first("[role='alertdialog']").textContent ?? "";
  expect(dialog).toContain(`Delete the study “${name}”?`);
  expect(dialog).toContain("Deletes the study file and its sweep settings.");
  // A deletion that did not say it can be undone read as final.
  expect(dialog).toContain(
    "Its 12 runs are kept. You can delete them in Settings › Runs and storage. You can undo this until you quit nanopnp.",
  );
  const asked = { root: "/project", study: name, check: true };
  expect(sent()).toEqual([asked]);
  await eventually(() => document.activeElement?.textContent).toBe("Cancel");
  await button("Cancel", "[role='alertdialog']");
  await eventually(() => all("[role='alertdialog']").length).toBe(0);
  expect(sent()).toEqual([asked]);

  await deleting(1, 1);
  expect(first("[role='alertdialog']").textContent).toContain("Its run is kept. You can delete it in Settings");
  await button("Delete", "[role='alertdialog']");
  await eventually(sent).toEqual([asked, asked, { root: "/project", study: name }]);
  expect(page.errors).toEqual([]);
});

test("test_ver126_n_each_button_of_the_queue_names_the_project_whose_queue_it_shows", async () => {
  // Sent without it, a tab that had lost its connection cancelled the runs of a project made since in the same folder.
  const settings = page.answers["frame/settings"] as { id: string; value: unknown; source: string }[];
  Object.assign(settings.find((each) => each.id === "confirm") ?? {}, { value: false, source: "user" });
  const queue = page.answers["frame/queue"] as { entries: Record<string, unknown>[] };
  const [entry] = queue.entries;
  queue.entries.push({ ...entry, number: 3, status: "waiting" });
  queue.entries.push({ ...entry, number: 4, status: "failed", cause: "fault", again: true });
  page.changed("frame:settings", "frame:queue");
  await page.execute("app:show-queue");
  await pressed("[data-entry='3'] button.np-IconButton");
  await pressed("[data-retry='4']");
  await button("Cancel all…", ".np-QueueActions");
  await button("Clear finished", ".np-QueueActions");
  const root = "/project";
  await eventually(() => page.writes.map(({ name, values }) => [name, values])).toEqual([
    ["frame/drop", { entry: 3, root }],
    ["frame/retry", { entry: 4, root }],
    ["frame/cancel-all", { root }],
    ["frame/clear-finished", { root }],
  ]);
  expect(page.errors).toEqual([]);
});

test("test_ver126_n_a_study_deleted_with_the_last_view_leaves_the_project_map_in_its_place", async () => {
  // Study was left with a blank view area, in a project whose other studies stand in the tree.
  const { name } = treeOf(page).studies[0];
  await pressed(`${TREE} [data-item='study/${name}'] .np-StudyName`);
  await eventually(() => all("[data-view-id]").some((view) => view.dataset.viewId?.includes(name))).toBe(true);
  if (all(MAP).length > 0) {
    await page.execute("study:project-map");
    await page.execute("workspace:close-view");
  }
  await eventually(() => all(MAP).length).toBe(0);
  await deleting(0, 0);
  await button("Delete", "[role='alertdialog']");
  await found(MAP);
  await eventually(() => all("[data-view-id]").map((view) => view.dataset.viewId)).toEqual(["study:map"]);
  expect(page.errors).toEqual([]);
});

test("test_ver126_n_delete_on_a_study_whose_sweep_left_no_run_says_that_its_record_stays", async () => {
  // It read as a study that leaves nothing, though its name stays taken until the clean-up.
  await deleting(1, 0, 1);
  const said = first("[role='alertdialog']").textContent;
  expect(said).toContain("It has no runs. The record of its sweep is kept. You can delete it in Settings");
  await button("Cancel", "[role='alertdialog']");
});

test("test_ver126_n_a_study_that_the_server_keeps_is_not_asked_about", async () => {
  const { name } = treeOf(page).studies[0];
  page.answers["write/frame/delete-study"] = () => {
    throw new Error(`A run of ${name} waits or runs.`);
  };
  await press(() => found(`${TREE} [data-item='study/${name}'] .np-StudyName`), "click", "right");
  await pressed(() => named("[role='menuitem']", "Delete…"));
  await eventually(() => document.body.textContent).toContain(`A run of ${name} waits or runs.`);
  expect(all("[role='alertdialog']")).toHaveLength(0);
});
