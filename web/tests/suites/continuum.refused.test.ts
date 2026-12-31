// VER-105 (i), and a word where a number belongs, on the page's side: the charged tube whose model file holds “wide”
// for its reservoir's radius, as the recorded server of the state `refused` answers it. Where the claim is that an open
// page takes in a file written outside the workbench, the page first stands on the answers of `charged-tube`.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { commands, userEvent } from "vitest/browser";
import { answersOf } from "../answers";
import { all, eventually, type Field, first, focusedField, found, named, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";

const ITEM = "continuum/charged-tube";
const RESERVOIR = "geometry.reservoir.radius_nm";
const FILE = "models/continuum/charged-tube.yaml";
const PANE = `continuum/pane?item=${ITEM}&tool=continuum:region`;
const EQUATIONS = "physics/pane?item=physics/charged-tube&tool=physics:equations";
const FORM = "[data-region='properties'] [data-tool='continuum:region']";
const PROBLEM = ".np-Problems li";
/** The topics of a write that changes a model's file. */
const TOPICS = ["continuum:model", "frame:project", "frame:changes", "frame:problems", "frame:history"];

/** The topics by which the server names a model's file that another program has written, held to it in Tier 1. */
const WRITTEN = ["continuum:model", "frame:project", "frame:changes", "frame:problems"];

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("continuum/refused");
});
beforeEach(async () => {
  await commands.mouse([{ do: "move", x: window.innerWidth - 1, y: window.innerHeight - 1 }]);
  await page.fresh();
});

/**
 * Take the open page back to the file as it was before the word: the built model's answers, and Physics' form without
 * its note. Gives what writes the word in the file outside the workbench, while the page stays open.
 */
async function beforeTheWord(): Promise<() => void> {
  const word = await answersOf("continuum/refused");
  Object.assign(page.answers, await answersOf("continuum/charged-tube"));
  const { sections } = page.answers[EQUATIONS] as { sections: { notes: { id: string }[] }[] };
  for (const each of sections) each.notes = each.notes.filter(({ id }) => id !== "problem");
  page.changed(...WRITTEN);
  await page.quiet();
  return () => {
    Object.assign(page.answers, word);
    page.changed(...WRITTEN);
  };
}

/** Show the problems beside Study's tools, and press the link of the first. */
async function linked(): Promise<void> {
  await page.execute("app:suite-study");
  await page.execute("app:show-problems");
  await pressed(`${PROBLEM} .np-Link`);
}

test("test_ver105_i_refused_rows_read_blocked_and_the_problems_link_selects_regions_row", async () => {
  await page.execute("app:suite-continuum");
  for (const tool of ["region", "mesh"])
    await found(`[data-tool-row='${ITEM}#continuum:${tool}'][data-state='blocked']`);
  await linked();
  await eventually(() => page.state().suite).toBe("continuum");
  await eventually(() =>
    all("[role='row'][aria-selected='true'] [data-tool-row]").map((each) => each.dataset.toolRow),
  ).toEqual([`${ITEM}#continuum:region`]);
  expect(page.errors).toEqual([]);
});

test("test_a_word_in_the_file_shows_in_its_box_which_the_problems_link_reaches_and_a_number_corrects", {
  tags: ["ci"],
}, async () => {
  // A disabled box of the default hides what the file holds, and the link leaves it below the fold, under the form's
  // footer, until a second click.
  const problem = (): string[] => all(PROBLEM).map((each) => each.textContent ?? "");
  const writeTheWord = await beforeTheWord();
  await page.execute("app:suite-study");
  await page.execute("app:show-problems");
  await eventually(problem).toEqual([]);
  writeTheWord();
  await eventually(() => problem().length).toBe(1);
  const problems = structuredClone(page.answers["frame/problems"]);
  const refused = structuredClone(page.answers[PANE]);
  page.answers["write/continuum/set"] = ({ value }: Record<string, unknown>) => {
    const { sections } = page.answers[PANE] as { sections: { notes: { id: string }[]; fields: Field[] }[] };
    for (const each of sections) {
      each.notes = each.notes.filter(({ id }) => id !== "problem");
      for (const one of each.fields)
        if (one.id === RESERVOIR)
          Object.assign(one, { value: Number.parseFloat(String(value)), refusal: null, tone: null });
    }
    page.answers["frame/problems"] = [];
    page.answers["frame/history"] = { undo: "Reservoir radius", redo: null };
    queueMicrotask(() => page.changed(...TOPICS));
    return new Blob([JSON.stringify({ value: true, topics: TOPICS })]);
  };
  page.answers["write/frame/undo"] = () => {
    Object.assign(page.answers, { [PANE]: refused, "frame/problems": problems });
    page.answers["frame/history"] = { undo: null, redo: "Reservoir radius" };
    queueMicrotask(() => page.changed(...TOPICS));
    return { label: "Reservoir radius", item: ITEM, path: RESERVOIR, tool: "continuum:region", values: null };
  };
  await linked();
  await eventually(focusedField).toBe(RESERVOIR);
  const field = `${FORM} [data-field='${RESERVOIR}']`;
  const box = (): HTMLInputElement => first<HTMLInputElement>(`${field} input`);
  await eventually(() => problem().length).toBe(1);
  expect(problem()[0]).toContain("“wide”");
  expect(problem()[0]).toContain("a length in nm");
  await eventually(() => [document.activeElement === box(), box().value, box().disabled]).toEqual([
    true,
    "wide",
    false,
  ]);
  await eventually(
    () =>
      first("[data-region='properties'] .np-Footer").getBoundingClientRect().top - box().getBoundingClientRect().bottom,
  ).toBeGreaterThanOrEqual(0);
  await eventually(() => first(field).textContent).toContain(`${FILE} contains “wide”`);

  await userEvent.fill(await found(`${field} input`), "30 nm");
  await userEvent.keyboard("{Enter}");
  await eventually(problem).toEqual([]);
  await eventually(() => box().value).toBe("30");
  expect(page.writes.map(({ name, values }) => [name, values])).toContainEqual([
    "continuum/set",
    { root: "/project", item: ITEM, tool: "continuum:region", field: RESERVOIR, value: "30 nm" },
  ]);
  await page.quiet();
  (document.activeElement as HTMLElement | null)?.blur();
  await userEvent.keyboard("{Control>}z{/Control}");
  await eventually(() => page.writes.at(-1)?.name).toBe("frame/undo");
  await eventually(() => box().value).toBe("wide");
  await eventually(() => problem().length).toBe(1);
  expect(page.errors).toEqual([]);
});

/** The words of an element that stand on two lines, a path's parts each a word. */
function cutWords(element: Element): string[] {
  const cut: string[] = [];
  const walk = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  for (let text = walk.nextNode() as Text | null; text; text = walk.nextNode() as Text | null)
    for (const word of text.data.matchAll(/[^\s/_-]+/g)) {
      const range = document.createRange();
      range.setStart(text, word.index);
      range.setEnd(text, word.index + word[0].length);
      if (new Set([...range.getClientRects()].map((box) => Math.round(box.top))).size > 1) cut.push(word[0]);
    }
  return cut;
}

test("test_physics_note_of_a_word_in_the_continuum_file_breaks_its_path_at_its_parts_and_links_there", async () => {
  // A note of another model's value with no link leaves the user to look for the form that holds it, and a path broken
  // in a word reads as two names.
  const writeTheWord = await beforeTheWord();
  await page.execute("app:suite-physics");
  const note = "[data-region='properties'] [data-tool^='physics:'] [data-note='problem']";
  await found("[data-region='properties'] [data-tool^='physics:'] [data-field='shown-in']");
  await page.quiet();
  expect(all(note)).toEqual([]);
  writeTheWord();
  await eventually(() => first(note).textContent).toContain("Study blocked");
  await eventually(() => first(note).textContent).toContain(FILE);
  await page.quiet();
  await eventually(() => cutWords(first(note))).toEqual([]);
  await pressed(() => named(`${note} button`, "Go to Reservoir radius"));
  await eventually(focusedField).toBe(RESERVOIR);
  expect(page.errors).toEqual([]);
});
