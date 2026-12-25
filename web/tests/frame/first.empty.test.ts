// VER-126 (n), on the page's side, over the recorded answers of a project that holds
// nothing yet: each way of giving a structure sends the first study's write, once, and what the write
// answers is shown.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { userEvent, page as window_ } from "vitest/browser";
import type { ProjectView, SettingView, store as Store } from "../../src/frame/store";
import type { Write } from "../answers";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually, found, named, pressed } from "./frame";

const PANEL = "[data-first-study]";
const ROOT = "/project";

let page: OpenPage;
let store: typeof Store;
beforeAll(async () => {
  page = await openPage("project/empty-project");
  // The page's own module, imported after it, as it reads the tab's storage at its import.
  ({ store } = await import("../../src/frame/store"));
});
beforeEach(() => page.fresh());

const sent = (): Write[] => page.writes.filter((each) => each.name === "frame/first-study");
const setting = (id: string): SettingView =>
  (page.answers["frame/settings"] as SettingView[]).find((each) => each.id === id) as SettingView;

function dropped(target: Element, file: File): void {
  const carried = new DataTransfer();
  carried.items.add(file);
  for (const kind of ["dragover", "drop"])
    target.dispatchEvent(new DragEvent(kind, { dataTransfer: carried, bubbles: true, cancelable: true }));
}

test("test_ver126_n_a_file_dropped_on_an_empty_project_is_sent_as_its_first_study", async () => {
  dropped(await found(`${PANEL} .np-FirstDrop p`), new File(["ATOM"], "ring.pdb"));
  await eventually(() => sent().length).toBe(1);
  const [{ values, files }] = sent();
  expect(values).toEqual({ root: ROOT });
  expect([files.file.name, await files.file.text()]).toEqual(["ring.pdb", "ATOM"]);
});

test("test_ver126_n_a_file_chosen_from_this_computer_or_the_workbenchs_folders_is_sent", async () => {
  await userEvent.upload(await found(`${PANEL} [data-file-input]`), new File(["ATOM"], "ring.cif"));
  await eventually(() => sent().map((each) => each.files.file?.name)).toEqual(["ring.cif"]);
  await page.quiet();

  page.answers["frame/folders"] = { path: "/files", parent: null, folders: [], files: ["notes.txt", "pore.pdb.gz"] };
  await pressed(`${PANEL} [data-browse]`);
  await eventually(() => all(".np-Folders button").map((each) => each.textContent?.trim())).toEqual(["≡ pore.pdb.gz"]);
  await pressed(".np-Folders button");
  await button("Choose", "[role='dialog']");
  await eventually(() => sent().length).toBe(2);
  expect(sent()[1].values).toEqual({ root: ROOT, path: "/files/pore.pdb.gz" });
});

test("test_ver126_n_an_entry_is_fetched_only_where_the_setting_is_on_and_the_field_links_to_it", async () => {
  // A field that is off with no way on leaves the user to find the setting.
  const input = await found<HTMLInputElement>("[data-first-entry]");
  expect(input.disabled).toBe(true);
  await pressed("[data-first-setting]");
  await found("[role='dialog'] [data-field='fetch_structures']");
  await button("Close", "[role='dialog']");

  setting("fetch_structures").value = true;
  page.changed("frame:settings");
  await eventually(() => input.disabled).toBe(false);
  await userEvent.fill(input, " 2wcd ");
  await pressed("[data-first-fetch]");
  await eventually(() => sent().map((each) => each.values)).toEqual([{ root: ROOT, pdb_id: "2wcd" }]);
});

test("test_ver126_n_the_example_pore_makes_the_study_and_its_refusal_is_said_in_place", async () => {
  page.answers["write/frame/first-study"] = () => {
    throw Object.assign(new Error(), { refusal: "The project already holds a model or a study." });
  };
  await button("Use the example pore", PANEL);
  await eventually(() => sent().map((each) => each.values)).toEqual([{ root: ROOT, example: true }]);
  await eventually(() => all(`${PANEL} [role='alert']`).map((each) => each.textContent)).toEqual([
    "The project already holds a model or a study.",
  ]);
  await eventually(() => all(`${PANEL} [data-sending]`).length).toBe(0);
  const errors = page.errors.splice(0);
  expect(errors).toEqual([]);
});

test("test_ver126_n_a_first_study_goes_on_and_its_refusal_is_said_where_the_user_left_the_panel", async () => {
  let refuse = (): void => {};
  page.answers["write/frame/first-study"] = () =>
    new Promise((_, refused) => {
      refuse = () => refused(Object.assign(new Error(), { refusal: "The databank holds no entry 0XXX." }));
    });
  await button("Use the example pore", PANEL);
  await eventually(() => sent().length).toBe(1);
  store.set({ suite: "library" });
  await eventually(() => all(PANEL).length).toBe(0);
  // The work is still shown on the way back, and no second one starts beside it.
  store.set({ suite: "molecular" });
  await found(`${PANEL} [data-sending]`);
  expect((await found<HTMLButtonElement>("[data-first-example]")).disabled).toBe(true);
  store.set({ suite: "library" });
  await eventually(() => all(PANEL).length).toBe(0);
  refuse();
  const said = "The databank holds no entry 0XXX.";
  await eventually(() => all(".np-Notice").some((each) => each.textContent?.includes(said))).toBe(true);
  store.set({ suite: "molecular" });
  await eventually(() => all(`${PANEL} [role='alert']`).map((each) => each.textContent)).toEqual([said]);
});

test("test_ver126_n_the_panel_stands_for_the_views_until_the_project_holds_an_item", async () => {
  await found(PANEL);
  const views = await found("[data-region='views']");
  expect(views.hidden).toBe(true);
  // The Library lists other sources than the project: its views stand.
  await page.execute("app:suite-library");
  await eventually(() => [all(PANEL).length, views.hidden]).toEqual([0, false]);
  await page.execute("app:first-study");
  await eventually(() => document.activeElement?.textContent).toBe("Choose a file…");
  expect(page.state().suite).toBe("molecular");

  const project = page.answers["frame/project"] as ProjectView;
  project.items.study = [{ name: "ring", changed: false, refused: false }];
  page.changed("frame:project");
  await eventually(() => [all(PANEL).length, views.hidden]).toEqual([0, false]);
});

// -- VER-126 (m): what an empty project's screens lead to ---------------------------------------------------------------

test("test_ver126_m_the_tree_and_the_matrix_of_a_project_with_no_study_lead_nowhere", async () => {
  // Each button puts the focus on the panel's own first control.
  const chosen = (): boolean => document.activeElement?.closest("[data-first-choose]") !== null;
  await pressed("[data-region='rail'] [data-next]");
  await eventually(chosen).toBe(true);
  (document.activeElement as HTMLElement).blur();
  // The Library shows no panel: its matrix's button shows the suite that does.
  await page.execute("app:suite-library");
  await pressed(async () => {
    const label = await named(".lm-TabBar-tabLabel", "Matrix");
    return label.closest("[role='tab']") ?? label;
  });
  const said = await found(".np-library-matrix [data-next]");
  expect(said.textContent).toBe("Start from a structure");
  await pressed(".np-library-matrix [data-next]");
  await eventually(chosen).toBe(true);
});

test.each([
  [1440, 900],
  [720, 450],
  [320, 256],
])(
  "test_ver126_l_the_route_of_an_empty_project_lights_the_ways_to_give_a_structure[%i by %i]",
  async (width, height) => {
    await window_.viewport(width, height);
    await page.execute("app:route");
    const card = (await found("[data-route-card]")).getBoundingClientRect.bind(await found("[data-route-card]"));
    const ring = await found("[data-route-ring]");
    expect(document.querySelector<HTMLElement>("[data-route]")?.dataset.route).toBe("structure");
    const [lit, own] = [ring.getBoundingClientRect(), card()];
    expect(own.right <= lit.left || own.left >= lit.right || own.bottom <= lit.top || own.top >= lit.bottom).toBe(true);
    const choose = (await found("[data-first-choose]")).getBoundingClientRect();
    expect(choose.top >= lit.top && choose.bottom <= lit.bottom).toBe(true);
    await pressed("[data-route-leave]");
    await eventually(() => all("[data-route]").length).toBe(0);
    // The views are hidden under the panel, so the focus goes to it and not to the page's body.
    expect(document.activeElement?.closest(PANEL)).not.toBeNull();
  },
);
