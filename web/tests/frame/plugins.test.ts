// VER-102 (w), on the page's side: a suite whose plugin's module does not answer, which the page reads once at its
// start, so that this file opens a page of its own; and what the tab keeps for a plugin, by the project's folder.

import { beforeAll, beforeEach, expect, onTestFinished, test } from "vitest";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually, first } from "./frame";

/** The name Meso's plugin is listed by: no module stands at its address. */
const ABSENT = "meso-absent";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube", (answers) => {
    const { plugins, suites } = answers["api/plugins"] as {
      plugins: { name: string }[];
      suites: { plugin: string }[];
    };
    for (const each of plugins) if (each.name === "meso") each.name = ABSENT;
    for (const each of suites) if (each.plugin === "meso") each.plugin = ABSENT;
  });
});
beforeEach(() => page.fresh());

test("test_ver102_w_a_suite_whose_plugin_did_not_load_says_so_and_shows_the_plugins", async () => {
  await page.execute("app:suite-meso");
  await eventually(() => first("[data-no-tools]").textContent).toContain(
    "Meso has no tools, because its plugin did not load.",
  );
  await button("Show plugins", "[data-no-tools]");
  await eventually(() => all("[data-view-id]").some((each) => each.textContent?.includes(ABSENT))).toBe(true);
});

test("test_ver102_w_a_plugins_value_stays_in_its_projects_folder_and_a_shared_one_does_not", async () => {
  const { state } = await import("../../src/platform/state");
  const { handTo } = await import("../../src/platform/workbench");
  const { store } = await import("../../src/frame/store");
  const handed = handTo("kept", () => []);
  const { state: own } = handed.api;
  onTestFinished(() => {
    state.openIn(store.laidOut());
    own.set("hidden:study/iv", undefined);
    own.shared.set("lists", undefined);
    handed.revoke("the test ended");
  });
  own.set("hidden:study/iv", ["Run 1"]);
  own.shared.set("lists", false);
  // Two projects may name an item alike, and the plugin names its values by the item.
  state.openIn("/another");
  expect(own.get("hidden:study/iv")).toBeUndefined();
  expect(own.shared.get("lists")).toBe(false);
  own.set("hidden:study/iv", ["Run 2"]);
  // An earlier project in this folder takes its own values with it, and no other's.
  state.forget();
  expect(own.get("hidden:study/iv")).toBeUndefined();
  state.openIn(store.laidOut());
  expect(own.get("hidden:study/iv")).toEqual(["Run 1"]);
  expect(own.shared.get("lists")).toBe(false);
});
