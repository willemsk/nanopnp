// VER-102 (e) and (y), on the page's side: the accent and the store's clean-ups in the settings, over the charged
// tube's recorded answers.

import { beforeAll, beforeEach, expect, onTestFinished, test } from "vitest";
import { userEvent } from "vitest/browser";
import { state } from "../../src/platform/state";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually, found, named, pressed } from "./frame";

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
  await button("Delete", "[role='alertdialog']");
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
  expect(await clean("Delete unused results…")).toBe(1);
  await eventually(() => page.state().dialog).toBe("settings");
  expect(await clean("Delete every result…")).toBe(1);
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
  const named = "Delete the runs of deleted studies…";
  const dialog = (): string => all("[role='alertdialog']")[0]?.textContent ?? "";
  await page.execute("app:settings");
  await button("Runs and storage");
  await button(named);
  await eventually(dialog).toContain("Deletes 12 runs of 2 deleted studies and frees about 3.4 MB.");
  expect(dialog()).toContain("This cannot be undone.");
  await button("Cancel", "[role='alertdialog']");
  // The settings open again, the focus on the button that asked.
  await eventually(() => document.activeElement?.textContent).toBe(named);
  expect(page.writes.filter((each) => each.name.startsWith("frame/"))).toEqual([]);

  await button(named);
  await eventually(dialog).toContain("Deletes 12 runs");
  await button("Delete", "[role='alertdialog']");
  await eventually(() => page.writes.map((each) => [each.name, each.values])).toEqual([
    ["frame/clear-deleted", { root: "/project" }],
  ]);
  await eventually(() => page.state().dialog).toBe("settings");
  await button(named);
  await eventually(dialog).toContain("No deleted study has runs left");
  expect(page.errors).toEqual([]);
});

const token = (name: string): string => getComputedStyle(document.documentElement).getPropertyValue(`--${name}`).trim();

type Setting = { id: string; value: unknown; source: string; held: string | null };
const setting = (id: string): Setting =>
  (page.answers["frame/settings"] as Setting[]).find((each) => each.id === id) as Setting;

test("test_ver102_e_amber_is_written_once_and_the_page_draws_its_accent_once", async () => {
  let emitted = 0;
  onTestFinished(
    state.on("theme", () => {
      emitted += 1;
    }),
  );
  page.answers["write/frame/setting"] = ({ id, value }: Record<string, unknown>) => {
    Object.assign(setting(id as string), { value, source: "user" });
    queueMicrotask(() => page.changed("frame:settings"));
    return value;
  };
  await page.execute("app:settings");
  await button("Appearance and accessibility");
  await pressed("[data-field='accent'] .np-SelectButton");
  await pressed(() => named("[role='option']", "Amber"));
  await eventually(() => document.documentElement.dataset.accent).toBe("amber");
  await page.quiet();
  expect(token("accent")).toBe("#9e4808");
  expect(emitted).toBe(1);
  expect(page.writes.map((each) => [each.name, each.values.id, each.values.value])).toEqual([
    ["frame/setting", "accent", "amber"],
  ]);
});

test("test_ver102_e_a_theme_of_the_users_own_keeps_the_colours_it_sets_over_amber", async () => {
  const [violet, amber] = [
    { light: "#5b3fd6", dark: "#b4a2ff" },
    { light: "#9e4808", dark: "#e2a04f" },
  ];
  Object.assign(setting("theme"), { value: "mine", source: "user" });
  Object.assign(setting("accent"), { value: "amber", source: "user" });
  // As the server answers: a theme that sets an accent holds the setting and is drawn in violet otherwise.
  const held = "Set by your theme. Your choice here is used only with themes that have no accent colour of their own.";
  const chosen = async (base: "light" | "dark", accent: "violet" | "amber", rule: string): Promise<void> => {
    setting("accent").held = accent === "violet" ? held : null;
    page.answers["frame/theme"] = {
      name: "mine",
      base,
      accent,
      editable: true,
      css: `:root[data-user-theme="mine"][data-theme]{${rule}}`,
      colours: [],
    };
    page.changed("frame:settings");
    await page.quiet();
  };
  await page.execute("app:settings");
  await button("Appearance and accessibility");
  for (const base of ["light", "dark"] as const) {
    await chosen(base, "violet", "--accent:#123456;");
    await eventually(() => document.documentElement.dataset.accent).toBeUndefined();
    expect([token("accent"), token("focus")]).toEqual(["#123456", violet[base]]);
    await found("[data-field='accent'] [data-held]");
    expect((await found("[data-field='accent'] [data-held]")).textContent).toBe(held);

    await chosen(base, "amber", "--warn:#aa0000;");
    await eventually(() => document.documentElement.dataset.accent).toBe("amber");
    expect([token("warn"), token("accent")]).toEqual(["#aa0000", amber[base]]);
  }
});
