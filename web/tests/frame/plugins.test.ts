// VER-102 (w), on the page's side: a suite whose plugin's module does not answer, which the page reads once at its
// start, so that this file opens a page of its own.

import { beforeAll, beforeEach, test } from "vitest";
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
  await eventually(() => first("[data-no-tools]").textContent).toContain("Meso has no tool: its plugin did not load.");
  await button("Show plugins", "[data-no-tools]");
  await eventually(() => all("[data-view-id]").some((each) => each.textContent?.includes(ABSENT))).toBe(true);
});
