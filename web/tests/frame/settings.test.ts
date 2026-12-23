// VER-102 (y), on the page's side: the store's clean-ups in the settings, over the charged tube's recorded store.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { userEvent } from "vitest/browser";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually } from "./frame";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});
beforeEach(() => page.fresh());

const usage = (): string => all("[data-store-usage]")[0]?.textContent ?? "";

/** Press the clean-up `named`, count the questions it asks, and answer that they are removed. */
async function clean(name: string): Promise<number> {
  await page.execute("app:settings");
  await button("Runs and storage");
  await button(name);
  await eventually(() => all("[role='alertdialog']").length).toBeGreaterThan(0);
  const asked = all("[role='alertdialog']").length;
  await button("Remove", "[role='alertdialog']");
  return asked;
}

test("test_ver102_y_the_stores_clean_ups_ask_with_the_confirmations_off_and_write_once", async () => {
  const settings = page.answers["frame/settings"] as { id: string; value: unknown; source: string }[];
  Object.assign(settings.find((each) => each.id === "confirm") ?? {}, { value: false, source: "user" });
  page.changed("frame:settings");
  page.answers["write/frame/store-clean"] = ({ everything }: Record<string, unknown>) => {
    const none = { entries: 0, total_bytes: 0, kept_bytes: 0, total: "0 B", kept: "0 B", unused: "0 B" };
    if (everything === true) page.answers["frame/store"] = none;
    queueMicrotask(() => page.changed("frame:store"));
    return null;
  };
  const held = page.answers["frame/store"] as { entries: number; total: string };
  expect(held.entries).toBeGreaterThan(0);
  await page.execute("app:settings");
  await eventually(usage).toContain(`${held.total} in ${held.entries} results`);
  await userEvent.keyboard("{Escape}");
  expect(await clean("Remove the unused results…")).toBe(1);
  await eventually(() => page.state().dialog).toBe("settings");
  expect(await clean("Remove every result…")).toBe(1);
  await eventually(usage).toMatch(/^0 B in 0 results/);
  await page.quiet();
  expect(page.writes.map((each) => [each.name, each.values.everything])).toEqual([
    ["frame/store-clean", false],
    ["frame/store-clean", true],
  ]);
});
