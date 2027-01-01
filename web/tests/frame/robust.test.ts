// VER-102 (r), on the page's side: how often the page reads, the tree's one plus, a model's clone, rename and deletion,
// what a box sends and shows, the palette, a dialog's Enter, and the log's search and copy.

import { createElement } from "react";
import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
import { beforeAll, beforeEach, expect, onTestFinished, test } from "vitest";
import { userEvent } from "vitest/browser";
import { FieldRow } from "../../src/frame/Form";
import { clipboard, frames } from "../browser";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import {
  all,
  anyModel,
  button,
  eventually,
  first,
  focusedField,
  found,
  items,
  named,
  nameOf,
  note,
  pane,
  pressed,
  section,
  servedForm,
} from "./frame";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});
beforeEach(() => page.fresh());

const FIELD = (path: string): string => `[data-tool='panes:served'] [data-field='${path}']`;
const COUNT = `${FIELD("panes.count")} input`;
const SALT = `${FIELD("panes.salt")} input`;
const shown = (box: string): string | undefined => all<HTMLInputElement>(box)[0]?.value;
const written = (name: string): Record<string, unknown>[] =>
  page.writes.filter((each) => each.name === name).map((each) => each.values);
const valuesOf = (field: string): unknown[] =>
  written("panes/set")
    .filter((each) => each.field === field)
    .map((each) => each.value);

async function typed(box: string, text: string): Promise<void> {
  await userEvent.fill(await found(box), text);
  await userEvent.keyboard("{Enter}");
}

/** The number the fixture's write reads of each text these tests type, as `typed_number` gives it. */
const READ: Record<string, number> = { "1e-6": 0.000001, "100 mM": 0.1, "4": 4, "6": 6, "8": 8 };

/** The fixture's write of a value, which changes its form's answer and, where it is the count, adds its note. */
function sets(topics: string[] = []): void {
  page.answers["write/panes/set"] = ({ field, value }: Record<string, unknown>) => {
    const form = section(page);
    const number = value === null ? null : READ[String(value)];
    Object.assign(form.fields.find((each) => each.id === field) ?? {}, { value: number });
    form.notes = form.notes.filter((each) => each.id !== "counted");
    if (field === "panes.count" && number !== null)
      form.notes.push(note("counted", "Counted", [`The count is ${number} nm.`]));
    if (topics.length === 0) return null;
    // The whole answer as the server sends it, with the topics whose event follows it.
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value: null, topics })]);
  };
}

test("test_ver102_r_a_served_write_reads_its_form_once_and_the_tree_its_states_once_a_suite", async () => {
  sets(["panes:form"]);
  await servedForm(page);
  await page.quiet();
  page.asked.length = 0;
  await typed(COUNT, "4");
  await eventually(() => all("[data-tool='panes:served'] [data-note='counted']")[0]?.textContent).toContain(
    "The count is 4 nm.",
  );
  await page.quiet();
  expect(valuesOf("panes.count")).toEqual(["4"]);
  expect(page.asked.filter((each) => each.startsWith("panes/form"))).toHaveLength(1);
  const states = page.asked.map((each) => each.split("?")[0]).filter((each) => each.endsWith("/states"));
  expect(states).toContain("panes/states");
  expect(states.toSorted()).toEqual([...new Set(states)].toSorted());
});

test("test_ver102_r_the_projects_name_holds_the_trees_one_plus_and_it_makes_a_study", async () => {
  // The models are made in the Library, so the tree heads no kind of model.
  const heads = () =>
    all("[data-region='rail'] .np-RowHead").map(
      (head) => head.querySelector(".np-HeadAdd:not(.np-RowMenu)")?.getAttribute("aria-label") ?? null,
    );
  await eventually(heads).toEqual(["New study"]);
});

interface Study {
  models: Record<string, { name: string; item: string }>;
}
const tree = () => page.answers["frame/tree"] as { studies: Study[]; unused: number };

const DIALOG = "[role='dialog']";
const nameBox = async (): Promise<HTMLInputElement> =>
  (await named(`${DIALOG} .np-Label`, "Name")).nextElementSibling as HTMLInputElement;
const viewIds = (): string[] => (page.state().groups as { views: string[] }[]).flatMap((each) => each.views);

test("test_ver102_r_a_models_clone_and_rename_show_in_the_tree_and_the_study_follows", async () => {
  anyModel(page);
  page.answers["write/frame/clone-model"] = ({ name }: Record<string, unknown>) => {
    items(page).physics.push({ name: String(name), changed: true, refused: false });
    tree().unused = 1;
    queueMicrotask(() => page.changed("frame:project"));
    return { select: `physics/${name}` };
  };
  page.answers["write/frame/rename-model"] = ({ name }: Record<string, unknown>) => {
    items(page).continuum[0].name = String(name);
    Object.assign(tree().studies[0].models.continuum, { name, item: `continuum/${name}` });
    queueMicrotask(() => page.changed("frame:project"));
    return { select: `continuum/${name}` };
  };
  const kept = pane("kept", "continuum/charged-tube");
  await page.execute("panes:open", { n: "kept", item: "continuum/charged-tube" });
  await eventually(viewIds).toContain(kept);
  await page.execute("app:clone-model", { item: "physics/charged-tube" });
  await eventually(async () => (await nameBox()).value).toBe("charged-tube-copy");
  await userEvent.fill(await nameBox(), "cloned");
  await button("Duplicate", DIALOG);
  await eventually(() => page.state().selection).toBe("physics/cloned");
  await found("[data-item='physics/cloned']");
  expect(all("[data-item='physics/cloned']")).toHaveLength(1);
  expect(written("frame/clone-model")).toEqual([{ root: "/project", item: "physics/charged-tube", name: "cloned" }]);
  await page.execute("app:rename-model", { item: "continuum/charged-tube" });
  await userEvent.fill(await nameBox(), "renamed");
  await button("Rename", DIALOG);
  await eventually(() => page.state().selection).toBe("continuum/renamed");
  await eventually(() => all("[data-item='continuum/charged-tube']").length).toBe(0);
  await found("[data-item='continuum/renamed']");
  expect(written("frame/rename-model")).toEqual([
    { root: "/project", item: "continuum/charged-tube", name: "renamed" },
  ]);
  await eventually(viewIds).not.toContain(kept);
  await page.quiet();
});

const notices = (): (string | null)[] => all(".np-Notice").map((each) => each.textContent);

test("test_ver102_r_deleting_a_model_in_use_is_refused_naming_its_study", async () => {
  const refusal = "charged-tube is used by the study charged-tube. Choose another model there first.";
  page.answers["write/frame/delete-model"] = () => {
    throw { refusal };
  };
  await page.execute("app:delete-model", { item: "physics/charged-tube" });
  await eventually(() => notices().some((each) => each?.includes(refusal))).toBe(true);
  expect(all("[role='alertdialog']")).toEqual([]);
  // The one write asks whether the model may go, and deletes nothing.
  expect(written("frame/delete-model")).toEqual([{ root: "/project", item: "physics/charged-tube", check: true }]);
});

test("test_ver102_r_deleting_an_unused_model_asks_first_cancel_focused_with_the_questions_off", async () => {
  anyModel(page);
  const settings = page.answers["frame/settings"] as { id: string }[];
  Object.assign(settings.find((each) => each.id === "confirm") ?? {}, { value: false, source: "user" });
  items(page).physics.push({ name: "spare", changed: false, refused: false });
  tree().unused = 1;
  page.changed("frame:settings", "frame:project");
  page.answers["write/frame/delete-model"] = ({ check }: Record<string, unknown>) => {
    if (check === true) return null;
    items(page).physics.pop();
    tree().unused = 0;
    queueMicrotask(() => page.changed("frame:project"));
    return null;
  };
  await page.quiet();
  await page.execute("app:show-item", { item: "physics/spare" });
  await found("[data-item='physics/spare']");
  await page.execute("app:delete-model", { item: "physics/spare" });
  const heading = "[role='alertdialog'] :is(h1, h2, h3, [slot='title'])";
  await eventually(() => all(heading)[0]?.textContent).toBe("Delete the physics model “spare”?");
  expect(first("[role='alertdialog']").textContent).toContain(
    "Nothing in the project uses this model. You can undo this until you quit nanopnp.",
  );
  await eventually(() => document.activeElement?.textContent).toBe("Cancel");
  await button("Delete", "[role='alertdialog']");
  await eventually(() => all("[data-item='physics/spare']").length).toBe(0);
  const item = "physics/spare";
  expect(written("frame/delete-model")).toEqual([
    { root: "/project", item, check: true },
    { root: "/project", item },
  ]);
  await page.quiet();
});

test("test_ver102_r_numbers_typed_with_a_power_or_a_unit_reach_the_write_as_typed", async () => {
  sets();
  await servedForm(page);
  await typed(COUNT, "1e-6");
  await eventually(() => shown(COUNT)).toBe("0.000001");
  await typed(SALT, "100 mM");
  await eventually(() => shown(SALT)).toBe("0.1");
  expect(valuesOf("panes.count")).toEqual(["1e-6"]);
  expect(valuesOf("panes.salt")).toEqual(["100 mM"]);
});

test("test_ver102_r_an_optional_number_emptied_is_removed", async () => {
  const counted = "[data-tool='panes:served'] [data-note='counted']";
  sets();
  await servedForm(page);
  await typed(COUNT, "6");
  await found(counted);
  await eventually(() => shown(COUNT)).toBe("6");
  await typed(COUNT, "");
  // The note the count adds goes once the form is read again with no count.
  await eventually(() => all(counted).length).toBe(0);
  expect(valuesOf("panes.count")).toEqual(["6", null]);
  await eventually(() => shown(COUNT)).toBe("");
});

test("test_ver102_r_enter_then_leaving_the_box_writes_once_and_escape_restores_it", async () => {
  sets();
  await servedForm(page);
  await typed(COUNT, "8");
  await userEvent.keyboard("{Tab}");
  await eventually(() => shown(COUNT)).toBe("8");
  await page.quiet();
  await userEvent.fill(await found(COUNT), "9");
  await userEvent.keyboard("{Escape}");
  await eventually(() => shown(COUNT)).toBe("8");
  await userEvent.keyboard("{Tab}");
  await page.quiet();
  expect(valuesOf("panes.count")).toEqual(["8"]);
});

/**
 * One row alone, drawn again by `read` with a value read: the page draws that value and the box's new text one after the
 * other, at times of its own, and here a test leaves the box between the two.
 */
function lone(kind: "number" | "code"): { read: (value: number | string) => void; host: HTMLElement; sent: unknown[] } {
  const host = document.body.appendChild(document.createElement("div"));
  const root = createRoot(host);
  onTestFinished(() => {
    root.unmount();
    host.remove();
  });
  const sent: unknown[] = [];
  const set = (each: unknown): void => void sent.push(each);
  const read = (value: number | string): void =>
    flushSync(() => root.render(createElement(FieldRow, { field: { id: "z", label: "z", kind, value, set } })));
  return { read, host, sent };
}

test("test_ver102_r_a_box_left_as_its_write_is_read_back_writes_once_and_shows_the_next_value", async () => {
  const { read, host, sent } = lone("number");
  read(-1);
  const box = host.querySelector("input") as HTMLInputElement;
  await userEvent.fill(box, "-6");
  await userEvent.keyboard("{Enter}");
  await eventually(() => sent).toEqual(["-6"]);
  await frames(5); // the write is answered, and its row drawn
  read(-6);
  expect(box.value).toBe("-6"); // the text typed, not yet the number read, whose minus is U+2212
  box.blur();
  await eventually(() => box.value).toBe("\u22126");
  read(4);
  await eventually(() => box.value).toBe("4");
  expect(sent).toEqual(["-6"]);
});

test("test_ver102_r_a_code_box_left_as_another_value_is_read_sends_nothing_over_it", async () => {
  const { read, host, sent } = lone("code");
  read("old");
  const box = host.querySelector("textarea") as HTMLTextAreaElement;
  await userEvent.click(box);
  read("new from elsewhere");
  expect(box.value).toBe("old"); // the value is read, and not yet drawn
  box.blur();
  await eventually(() => box.value).toBe("new from elsewhere");
  expect(sent).toEqual([]);
  // A text that is typed still goes once.
  await userEvent.fill(box, "typed");
  box.blur();
  await eventually(() => sent).toEqual(["typed"]);
});

test("test_ver102_r_a_fields_label_focuses_its_box", async () => {
  await servedForm(page);
  await pressed(`${FIELD("panes.count")} .np-Label`);
  await eventually(focusedField).toBe("panes.count");
  expect(document.activeElement?.tagName).toBe("INPUT");
});

test("test_ver102_r_the_palette_lists_no_internal_command_and_finds_a_setting_by_a_keyword", async () => {
  await page.execute("app:palette");
  await found("[role='option']");
  const listed = (): (string | undefined)[] => all("[role='option']").map((each) => each.dataset.key);
  await eventually(listed).toContain("app:settings");
  for (const each of ["app:show-field", "app:show-tool", "app:ask"]) expect(listed()).not.toContain(each);
  await userEvent.keyboard("cache");
  await found("[role='option'][data-key='setting:store_cap_gb']");
  await userEvent.keyboard("{Enter}");
  await found("[data-field='store_cap_gb']");
  const box = "input[placeholder='Search the settings']";
  await eventually(() => first<HTMLInputElement>(box).value).toBe("Storage limit");
  expect(nameOf(first(box))).toBe("Search the settings");
});

test("test_ver102_r_the_palette_lists_every_command_of_the_frame_under_an_area_of_its_own", async () => {
  await page.execute("app:palette");
  await found("[role='option'][data-key='app:settings']");
  const under = (area: string): string[] =>
    all(".np-PaletteSection")
      .filter((each) => each.querySelector(".np-PaletteHead")?.textContent === area)
      .flatMap((each) => [...each.querySelectorAll<HTMLElement>("[role='option']")])
      .map((each) => each.dataset.key ?? "");
  expect(under("Plugins").filter((key) => /^(app|workspace):/.test(key))).toEqual([]);
  expect(under("Project")).toContain("app:open-library");
  expect(under("Go to a suite")).toContain("app:back");
});

test("test_ver102_r_a_dialog_submits_on_enter", async () => {
  anyModel(page);
  page.answers["write/frame/new-model"] = ({ name }: Record<string, unknown>) => {
    items(page).continuum.push({ name: String(name), changed: false, refused: false });
    tree().unused = 1;
    queueMicrotask(() => page.changed("frame:project"));
    return { select: `continuum/${name}` };
  };
  await page.execute("app:new-model", { kind: "continuum" });
  await userEvent.fill(await nameBox(), "entered");
  await userEvent.keyboard("{Enter}");
  await eventually(() => page.state().selection).toBe("continuum/entered");
  await eventually(() => all(DIALOG).length).toBe(0);
  expect(written("frame/new-model")).toEqual([{ root: "/project", kind: "continuum", name: "entered" }]);
  await page.quiet();
});

test("test_ver102_r_a_button_that_leaves_with_its_dialog_leaves_no_announcement_that_names_nothing", async () => {
  anyModel(page);
  let answer = (): void => undefined;
  page.answers["write/frame/new-model"] = ({ name }: Record<string, unknown>) => {
    items(page).continuum.push({ name: String(name), changed: false, refused: false });
    tree().unused = 1;
    return new Promise((resolve) => {
      answer = () => {
        page.changed("frame:project");
        resolve({ select: `continuum/${name}` });
      };
    });
  };
  const said = (): Element[] => all("[data-live-announcer] [role='img']");
  await page.execute("app:new-model", { kind: "continuum" });
  await userEvent.fill(await nameBox(), "entered");
  await button("Create", DIALOG);
  // The button pressed, and waiting, is said by its own id.
  await eventually(() => said().length).toBeGreaterThan(0);
  answer();
  await eventually(() => all(DIALOG).length).toBe(0);
  // React Aria takes the announcement away itself after 7 s: it goes well before that.
  await expect.poll(() => said().length, { interval: 20, timeout: 3000 }).toBe(0);
  await page.quiet();
});

test("test_ver102_r_the_log_finds_a_typed_word_and_copies_the_lines_shown", async () => {
  const copied = clipboard();
  const rows = (): string[] => all("[data-region='bottom'] .np-LogLine").map((each) => each.textContent?.trim() ?? "");
  await page.execute("app:show-log");
  await eventually(() => rows().length).toBeGreaterThan(0);
  const every = (await still(rows)).length;
  await userEvent.fill(await found<HTMLInputElement>("input[placeholder='Find in the log']"), "queued");
  await eventually(() => rows().length).toBeLessThan(every);
  const found_ = await still(rows);
  expect(found_.length).toBeGreaterThan(0);
  expect(found_.filter((each) => !each.toLowerCase().includes("queued"))).toEqual([]);
  await button("Copy the lines shown");
  await eventually(() => copied.text.split("\n")).toEqual(found_);
});
