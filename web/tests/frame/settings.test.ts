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
  const held = page.answers["frame/store"] as { entries: number; total: string };
  page.answers["write/frame/store-clean"] = ({ everything }: Record<string, unknown>) => {
    const none = { ...held, entries: 0, total_bytes: 0, kept_bytes: 0, total: "0 B", kept: "0 B", unused: "0 B" };
    if (everything === true) page.answers["frame/store"] = none;
    queueMicrotask(() => page.changed("frame:store"));
    return null;
  };
  expect(held.entries).toBeGreaterThan(0);
  await page.execute("app:settings");
  await eventually(usage).toContain(`Total: ${held.total} (${held.entries} results).`);
  await userEvent.keyboard("{Escape}");
  expect(await clean("Remove the unused results…")).toBe(1);
  await eventually(() => page.state().dialog).toBe("settings");
  expect(await clean("Remove every result…")).toBe(1);
  await eventually(usage).toContain("Total: 0 B (0 results).");
  await page.quiet();
  expect(page.writes.map((each) => [each.name, each.values.everything])).toEqual([
    ["frame/store-clean", false],
    ["frame/store-clean", true],
  ]);
});

test("test_ver126_n_the_runs_of_deleted_studies_are_removed_once_asked_with_the_confirmations_off", async () => {
  const settings = page.answers["frame/settings"] as { id: string; value: unknown; source: string }[];
  Object.assign(settings.find((each) => each.id === "confirm") ?? {}, { value: false, source: "user" });
  page.changed("frame:settings");
  const held = page.answers["frame/store"] as Record<string, unknown>;
  page.answers["frame/store"] = { ...held, deleted: 2, deleted_runs: 12, deleted_size: "3.4 MB" };
  page.answers["write/frame/clear-deleted"] = () => {
    page.answers["frame/store"] = { ...held, deleted: 0, deleted_runs: 0, deleted_size: "0 B" };
    queueMicrotask(() => page.changed("frame:store"));
    return null;
  };
  const named = "Remove the runs of deleted studies…";
  const dialog = (): string => all("[role='alertdialog']")[0]?.textContent ?? "";
  await page.execute("app:settings");
  await button("Runs and storage");
  await button(named);
  await eventually(dialog).toContain("Removes 12 runs of 2 deleted studies and frees about 3.4 MB.");
  expect(dialog()).toContain("This cannot be undone.");
  await button("Cancel", "[role='alertdialog']");
  // The settings open again, the focus on the button that asked.
  await eventually(() => document.activeElement?.textContent).toBe(named);
  expect(page.writes.filter((each) => each.name.startsWith("frame/"))).toEqual([]);

  await button(named);
  await eventually(dialog).toContain("Removes 12 runs");
  await button("Remove", "[role='alertdialog']");
  await eventually(() => page.writes.map((each) => [each.name, each.values])).toEqual([
    ["frame/clear-deleted", { root: "/project" }],
  ]);
  await eventually(() => page.state().dialog).toBe("settings");
  await button(named);
  await eventually(dialog).toContain("No deleted study has runs left");
  expect(page.errors).toEqual([]);
});
