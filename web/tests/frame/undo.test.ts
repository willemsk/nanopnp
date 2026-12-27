// VER-102 (t) and (u), on the page's side: the undo and redo of a value typed in Physics' form, by their keys, the
// *Edit* menu and the palette, the notice that says each, and a reset that writes at once.

import { beforeAll, beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { userEvent } from "vitest/browser";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import { all, button, eventually, type Field, focusedField, found, named, pressed } from "./frame";

const ITEM = "physics/charged-tube";
const TEMPERATURE = "electrolyte.temperature_K";
const FORM = `physics/pane?item=${ITEM}&tool=physics:electrolyte`;
const BOX = `[data-region='properties'] [data-tool='physics:electrolyte'] [data-field='${TEMPERATURE}']`;
const LABEL = "Temperature of physics model charged-tube";
const TOPICS = ["physics:pane", "frame:history", "frame:changes"];

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});

/** The project's history as the server keeps it: the temperatures before each step, and those undone. */
let done: number[];
let undone: number[];

const temperature = (): Field => {
  const { sections } = page.answers[FORM] as { sections: { fields: Field[] }[] };
  const each = sections.flatMap((section) => section.fields).find((one) => one.id === TEMPERATURE);
  if (each === undefined) throw new Error("Physics' recorded form holds no temperature");
  return each;
};
let start: number;

/** Hold `kelvin`, as a write leaves the form's and the history's answers. */
function hold(kelvin: number): void {
  const changed = kelvin === start ? null : "value";
  Object.assign(temperature(), { value: kelvin, changed, resets: changed !== null });
  page.answers["frame/history"] = { undo: done.length > 0 ? LABEL : null, redo: undone.length > 0 ? LABEL : null };
  queueMicrotask(() => page.changed(...topics(), "frame:history", "frame:changes"));
}
const topics = (): string[] =>
  (page.answers["physics/tools"] as { id: string; topics: string[] }[]).find(
    (each) => each.id === "physics:electrolyte",
  )?.topics ?? TOPICS;

function step(from: number[], to: number[]): unknown {
  const [before, after] = [Number(temperature().value), from.pop()];
  if (after === undefined) throw { refusal: "There is no edit to undo." };
  to.push(before);
  hold(after);
  const values = [before, after].map((each) => `${each}\u202fK`);
  return { label: LABEL, item: ITEM, path: TEMPERATURE, tool: null, values };
}

beforeEach(async () => {
  await page.fresh();
  [done, undone, start] = [[], [], Number(temperature().value)];
  page.answers["write/physics/set"] = ({ value, reset }: Record<string, unknown>) => {
    done.push(Number(temperature().value));
    undone.length = 0;
    hold(reset === true ? start : Number(value));
    return null;
  };
  page.answers["write/frame/undo"] = () => step(done, undone);
  page.answers["write/frame/redo"] = () => step(undone, done);
  await page.execute("app:suite-physics");
  await pressed(`[data-tool-row='${ITEM}#physics:electrolyte']`);
  await found("[data-region='properties'] [data-tool='physics:electrolyte'] [data-field='shown-in']");
});

const history = (): { undo: string | null; redo: string | null } =>
  page.state().history as { undo: string | null; redo: string | null };
const written = (name: string): Record<string, unknown>[] =>
  page.writes.filter((each) => each.name === name).map((each) => each.values);
const shown = (): string | undefined => all<HTMLInputElement>(`${BOX} input`)[0]?.value;
const leave = (): void => (document.activeElement as HTMLElement | null)?.blur();
/** Press a chord of the history once the page has read it: with no step read, the chord is left to the browser. */
const chord = async (keys: string): Promise<void> => {
  await page.quiet();
  await userEvent.keyboard(keys);
};
const undo = (): Promise<void> => chord("{Control>}z{/Control}");
const redo = (): Promise<void> => chord("{Control>}{Shift>}z{/Shift}{/Control}");

/** Type a temperature and enter it, then leave its box, so that the next chord reaches the frame. */
async function typed(value: string): Promise<void> {
  const before = done.length;
  await userEvent.fill(await found(`${BOX} input`), value);
  await userEvent.keyboard("{Enter}");
  await eventually(() => done.length).toBe(before + 1);
  await eventually(history).toEqual({ undo: LABEL, redo: null });
  await page.quiet();
  leave();
}

/** The *Edit* menu's entries: each one's words, and whether it is held. */
async function editMenu(): Promise<Record<string, [string | null | undefined, boolean]>> {
  await button("Edit");
  const menu = await found("[role='menu'][aria-label='Edit']");
  const entries = all("[role='menuitem']", menu).map((each) => [
    each.dataset.key ?? "",
    [each.querySelector("span")?.textContent, each.getAttribute("aria-disabled") === "true"],
  ]);
  await userEvent.keyboard("{Escape}");
  await eventually(() => all("[role='menu']").length).toBe(0);
  return Object.fromEntries(entries);
}

test("test_ver102_t_the_edit_menu_after_file_names_the_step_and_holds_redo_where_none_is_undone", {
  tags: ["ci"],
}, async () => {
  await eventually(() =>
    all(".np-MenuButton")
      .map((each) => each.textContent)
      .slice(0, 2),
  ).toEqual(["File", "Edit"]);
  const before = await still(shown);
  await typed("302.25");
  const edited = await editMenu();
  expect(edited["app:undo"]).toEqual([`Undo: ${LABEL}`, false]);
  expect(edited["app:redo"]).toEqual(["Redo", true]);
  await button("Edit");
  await pressed("[role='menuitem'][data-key='app:undo']");
  await eventually(shown).toBe(before);
  expect(written("frame/undo")).toEqual([{ root: "/project" }]);
  await eventually(() => history().redo).toBe(LABEL);
  expect((await editMenu())["app:redo"]).toEqual([`Redo: ${LABEL}`, false]);
});

test("test_ver102_t_ctrl_z_in_a_text_box_is_left_to_the_box_and_undoes_no_step", async () => {
  await typed("303.25");
  await pressed(`${BOX} input`);
  await userEvent.keyboard("{End}5");
  await eventually(shown).toBe("303.255");
  // Heard last, once every handler of the page may have taken the chord from the browser.
  const heard: boolean[] = [];
  const listen = (event: KeyboardEvent): void => {
    if (event.ctrlKey && event.code === "KeyZ") heard.push(event.defaultPrevented);
  };
  window.addEventListener("keydown", listen);
  onTestFinished(() => window.removeEventListener("keydown", listen));
  await undo();
  await eventually(() => heard).toEqual([false]);
  await page.quiet();
  await userEvent.keyboard("{Escape}");
  expect(written("frame/undo")).toEqual([]);
  expect(temperature().value).toBe(303.25);
});

test("test_ver102_t_ctrl_z_in_a_box_whose_text_was_committed_undoes_the_edit", async () => {
  // A form that writes the box's text anew leaves the browser nothing to undo there, and the chord did nothing.
  const before = await still(shown);
  const box = await found<HTMLInputElement>(`${BOX} input`);
  await userEvent.fill(box, "305.25");
  await userEvent.keyboard("{Enter}");
  await eventually(history).toEqual({ undo: LABEL, redo: null });
  await page.quiet();
  expect(document.activeElement).toBe(box);
  await undo();
  await eventually(shown).toBe(before);
  expect(written("frame/undo")).toEqual([{ root: "/project" }]);
  await redo();
  await eventually(shown).toBe("305.25");
  // Text typed since is the box's own again, and so is text that the server refused.
  await userEvent.keyboard("{End}5");
  await undo();
  await page.quiet();
  page.answers["write/physics/set"] = () => {
    throw { refusal: "The temperature must be above 273.15 K." };
  };
  await userEvent.fill(box, "1");
  await userEvent.keyboard("{Enter}");
  await eventually(() => all(`${BOX} [role='alert']`).length).toBe(1);
  await page.quiet();
  await undo();
  await page.quiet();
  expect(written("frame/undo").length).toBe(1);
  await userEvent.keyboard("{Escape}");
});

test("test_ver102_t_on_macos_option_and_an_arrow_move_the_caret_of_a_box_whose_text_was_committed", async () => {
  // There the chord moves the caret by a word: taken by *Back*, it left the form that was being typed in.
  const [suite, tool] = [page.state().suite, page.state().tool];
  expect(page.state().trail).toBeGreaterThan(0);
  await userEvent.fill(await found<HTMLInputElement>(`${BOX} input`), "305.25");
  await userEvent.keyboard("{Enter}");
  await eventually(history).toEqual({ undo: LABEL, redo: null });
  await page.quiet();
  const platform = vi.spyOn(navigator, "platform", "get").mockReturnValue("MacIntel");
  onTestFinished(() => platform.mockRestore());
  await userEvent.keyboard("{Alt>}{ArrowLeft}{/Alt}");
  await page.quiet();
  expect([page.state().suite, page.state().tool]).toEqual([suite, tool]);
  // Elsewhere the chord is *Back*'s, as it is on every platform.
  leave();
  await userEvent.keyboard("{Alt>}{ArrowLeft}{/Alt}");
  await eventually(() => [page.state().suite, page.state().tool]).not.toEqual([suite, tool]);
});

test("test_ver102_t_a_notice_says_what_was_undone_moving_nothing_and_show_opens_its_field", {
  tags: ["ci"],
}, async () => {
  await typed("304.25");
  await page.execute("app:suite-continuum");
  await eventually(() => page.state().suite).toBe("continuum");
  await page.quiet();
  await undo();
  await eventually(() => all(".np-Notice").some((each) => each.textContent?.includes(`Undone: ${LABEL}`))).toBe(true);
  expect(page.state().suite).toBe("continuum");
  await pressed(async () => named(".np-Notice button", "Show"));
  await eventually(focusedField).toBe(TEMPERATURE);
  await eventually(() => [page.state().suite, page.state().selection]).toEqual(["physics", ITEM]);
  await page.quiet();
});

test("test_ver102_t_one_notice_stands_for_the_last_undo_or_redo_and_says_both_values", { tags: ["ci"] }, async () => {
  // A notice for each step stacks over the plot, and none says what the value went back to.
  const notices = (): (string | null)[] => all(".np-NoticeText").map((each) => each.textContent);
  const said = (word: string, from: string, to: string): string[] => [
    `${word}: ${LABEL}, from ${from}\u202fK to ${to}\u202fK`,
  ];
  const before = (await still(shown)) ?? "";
  await typed("303.5");
  await typed("304.5");
  await undo();
  await eventually(notices).toEqual(said("Undone", "304.5", "303.5"));
  await undo();
  await eventually(notices).toEqual(said("Undone", "303.5", before));
  await redo();
  await eventually(notices).toEqual(said("Redone", before, "303.5"));
  await redo();
  await eventually(notices).toEqual(said("Redone", "303.5", "304.5"));
  await eventually(shown).toBe("304.5");
  // The log keeps each, with those of the tests before, which undid other temperatures.
  await page.execute("app:show-log");
  const lines = (word: string): number =>
    all("[data-region='bottom'] [role='tabpanel'] .np-LogLine").filter((each) =>
      new RegExp(`${word}: ${LABEL}, from .*303\\.5\u202fK`).test(each.textContent ?? ""),
    ).length;
  await eventually(() => [lines("Undone"), lines("Redone")]).toEqual([2, 2]);
});

test("test_ver102_t_the_palette_lists_undo_and_redo_under_edit", async () => {
  await page.execute("app:palette");
  await found("[role='option']");
  const sections = () =>
    Object.fromEntries(
      all(".np-PaletteSection").map((section) => [
        section.querySelector(".np-PaletteHead")?.textContent,
        all("[role='option']", section).map((each) => each.dataset.key),
      ]),
    );
  await eventually(() => sections().Edit).toEqual(["app:redo", "app:undo"]);
});

test("test_ver102_u_a_forms_reset_writes_at_once_and_ctrl_z_puts_the_value_back", { tags: ["ci"] }, async () => {
  await typed("306.25");
  await pressed(async () => named(`${BOX} button`, "Reset Temperature"));
  await eventually(() => written("physics/set").length).toBe(2);
  expect(written("physics/set")[1]).toMatchObject({ item: ITEM, field: TEMPERATURE, reset: true });
  await page.quiet();
  expect(all("[role='alertdialog']")).toEqual([]);
  // The reset's button hides itself and leaves the focus in the field's box, where Ctrl+Z still takes back the reset:
  // nothing was typed there.
  await eventually(focusedField).toBe(TEMPERATURE);
  await page.quiet();
  await undo();
  await eventually(() => written("frame/undo").length).toBe(1);
  await eventually(shown).toBe("306.25");
});

interface Change {
  path: string;
  label: string;
  value: string;
}

test("test_ver102_u_a_changed_values_reset_writes_at_once", async () => {
  await typed("307.25");
  const changes = page.answers["frame/changes"] as { item: string; changes: Change[] }[];
  const physics = changes.find((each) => each.item === ITEM)?.changes ?? [];
  physics.push({ ...physics[0], path: TEMPERATURE, label: "Temperature", value: "307.25 K" });
  page.changed("frame:changes");
  await page.execute("app:show-changes");
  await pressed(async () => {
    const row = await found(`[data-path='${TEMPERATURE}']`);
    const each = all("button", row).find((one) => one.textContent?.includes("Reset"));
    if (each === undefined) throw new Error("the changed value offers no reset");
    return each;
  });
  await eventually(() => written("frame/reset")).toEqual([{ root: "/project", item: ITEM, path: TEMPERATURE }]);
  expect(all("[role='alertdialog']")).toEqual([]);
});
