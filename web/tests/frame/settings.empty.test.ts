// VER-102 (h) and (w), on the page's side, over the recorded answers of the workbench with no project: the settings set
// away from their defaults listed alone, and the glossary's markers.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually, found, named, pressed } from "./frame";
import { markersNamed, openedByItsMarker } from "./glossary";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/empty");
});
beforeEach(() => page.fresh());

const listed = (): (string | undefined)[] => all(".np-SettingRow [data-field]").map((each) => each.dataset.field);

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
