// VER-102 (h), (q) and (w), on the page's side, over the recorded answers of the workbench with no project: the settings
// on a small page, those set away from their defaults listed alone, and the glossary's markers. VER-126 (l): the guided
// route asked for with no project.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { page as window_ } from "vitest/browser";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually, first, found, named, pressed } from "./frame";
import { markersNamed, openedByItsMarker } from "./glossary";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/empty");
});
beforeEach(() => page.fresh());

const listed = (): (string | undefined)[] => all(".np-SettingRow [data-field]").map((each) => each.dataset.field);

test("test_ver102_q_the_settings_end_on_a_page_of_320_by_256_px_each_control_under_its_whole_name", async () => {
  // A page of 1280 x 1024 px at 400 % (WCAG 2.2 1.4.10).
  await window_.viewport(320, 256);
  await page.execute("app:settings");
  await button("Appearance and accessibility");
  const field = await found("[role='dialog'] [data-field='density']");
  const name = field.querySelector<HTMLElement>(".np-FieldText") as HTMLElement;
  const control = field.querySelector<HTMLElement>(".np-SelectButton") as HTMLElement;
  expect(control.getBoundingClientRect().top).toBeGreaterThanOrEqual(name.getBoundingClientRect().bottom);
  const text = first(".np-Label", field);
  expect(text.scrollWidth).toBeLessThanOrEqual(text.clientWidth);
  expect(first(".np-SettingsSheet").getBoundingClientRect().bottom).toBeLessThanOrEqual(256);
});

test("test_ver153_c_the_assistant_is_set_up_for_an_open_project_alone", async () => {
  await page.execute("app:settings", { search: "Assistant service" });
  await eventually(() => all(".np-SettingsSection").map((each) => each.textContent)).toEqual([
    "AssistantPreviewOpen a project to set up its assistant.",
  ]);
});

test("test_ver102_w_modified_only_lists_the_setting_set_away_from_its_default_alone", async () => {
  page.answers["write/frame/setting"] = ({ id, value }: Record<string, unknown>) => {
    const settings = page.answers["frame/settings"] as { id: string }[];
    Object.assign(settings.find((each) => each.id === id) ?? {}, { value, source: "user" });
    queueMicrotask(() => page.changed("frame:settings"));
    return value;
  };
  await page.execute("app:settings");
  await button("Appearance and accessibility");
  await pressed("[data-field='density'] .np-SelectButton");
  await pressed(() => named("[role='option']", "Compact"));
  await found("[data-field='density'] [data-changed]");
  expect(page.writes.map((each) => [each.name, each.values.id, each.values.value])).toEqual([
    ["frame/setting", "density", "compact"],
  ]);
  expect(listed().length).toBeGreaterThan(1);
  const shortcuts = (): number =>
    all("h3, h4").filter((each) => each.textContent?.includes("Keyboard shortcuts")).length;
  await eventually(shortcuts).toBe(1);
  await button("Modified only");
  await eventually(listed).toEqual(["density"]);
  await eventually(shortcuts).toBe(0);
});

test("test_ver102_h_each_glossary_marker_names_a_listed_term_and_opens_its_entry_with_no_project", async () => {
  markersNamed(page, "the workbench with no project");
  await openedByItsMarker();
});

test("test_ver126_l_the_guided_route_asked_for_with_no_project_asks_for_a_new_one_first", async () => {
  page.answers["frame/folders"] = { path: "/files", parent: null, folders: [], files: [] };
  await pressed(
    () =>
      all("[data-start] button").find((each) =>
        each.textContent?.includes("From a structure to a conductance"),
      ) as Element,
  );
  await found("[role='dialog'] input");
  expect(all("[data-route]").length).toBe(0);
  // The tab keeps the asking, so that the page of the project made goes on with the route.
  const { state } = await import("../../src/platform/state");
  expect(state.shared.get("frame", "route")).toEqual({ root: null, mark: null });
  // Turned down, it is not kept for another project that the tab opens later.
  await button("Cancel", "[role='dialog']");
  await eventually(() => all("[role='dialog']").length).toBe(0);
  expect(state.shared.get("frame", "route")).toBeNull();
});
