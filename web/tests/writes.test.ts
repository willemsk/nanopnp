// VER-122 (g): both stand-ins for the server refuse a write that it would refuse, and fail the test that sent it.

import { afterAll, beforeAll, expect, onTestFailed, test } from "vitest";
import type { TableScene } from "../src/scenes";
import { answersOf, unadmitted } from "./answers";
import { press } from "./browser";
import { mountView } from "./mount";
import { type OpenPage, openPage } from "./page";

const said = (name: string, values: Record<string, unknown>, files: Record<string, File> = {}): string | null =>
  unadmitted({ name, values, files });

test("test_ver122_g_a_write_is_refused_by_its_name_and_by_each_argument_the_server_would_refuse", () => {
  const picked = { root: "/project", model: "charged-tube" };
  const set = { root: "/project", item: "molecular/2wcd", tool: "molecular:structure" };
  expect(said("meso/pick", picked)).toBeNull();
  expect(said("meso/pick", { ...picked, key: null })).toBeNull();
  expect(said("meso/pick", { ...picked, id: undefined })).toBeNull();
  expect(said("molecular/set", set, { file: new File([], "2wcd.pdb") })).toBeNull();
  // Its handler takes its view's context, whatever that holds.
  expect(said("analysis/cut", { root: "/project", axis: "r", at_nm: 1, group: "g" })).toBeNull();

  expect(said("analysis/cut", { root: "/project", axis: "r", at_nm: 1, context: "g" })).toBe(
    "analysis/cut with context, which it does not take",
  );
  expect(said("meso/picked", picked)).toBe("meso/picked, a write that no plugin registers");
  expect(said("meso/pick", { ...picked, id: "A:113" })).toBe("meso/pick with id, which it does not take");
  expect(said("meso/pick", { root: "/project" })).toBe("meso/pick without model, which it needs");
  expect(said("meso/set", set, { file: new File([], "a") })).toBe("meso/set with file, which it does not take");
});

// `test.fails` passes whatever the failure: each test's own is kept, and held to the one it means once it has run.
const failures: { said: string[]; meant: string }[] = [];
const failsBy = (meant: string): void =>
  onTestFailed(({ task }) => {
    failures.push({ said: (task.result?.errors ?? []).map(({ message }) => message), meant });
  });
afterAll(() => {
  for (const { said, meant } of failures) expect(said).toEqual([meant]);
});

test.fails("test_ver122_g_a_view_that_sends_a_write_the_server_would_refuse_fails_its_test", async () => {
  failsBy("The view sent what its server would refuse: gallery/picked, a write that no plugin registers");
  const answers = await answersOf("gallery/solved");
  (answers["gallery/table"] as TableScene).writes = { pick: "gallery/picked" };
  const view = await mountView("views:table", { source: "gallery/table" }, answers);
  await press(() => view.element.querySelector("tbody tr[data-key='s1'] td") as HTMLElement);
});

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});

test.fails("test_ver122_g_a_page_that_sends_a_write_the_server_would_refuse_fails_its_test", async () => {
  failsBy("The page sent what its server would refuse: meso/pick without model, which it needs");
  await page.fresh();
  await fetch("/api/write/meso/pick", { method: "POST", body: JSON.stringify({ root: "/project" }) });
});
