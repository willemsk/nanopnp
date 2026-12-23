// VER-112's empty state, on the page's side: Analysis over the recorded charged tube, which no run has solved.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { all, eventually, found, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("analysis/charged-tube");
});
beforeEach(() => page.fresh());

const NOTE = "[data-region='view-area'] [data-note='no-run']";

test("test_before_any_run_the_view_area_says_so_and_opens_the_studys_runs", async () => {
  // A blank area says nothing of what is missing or where to start.
  page.answers["write/analysis/act"] = { select: "study/charged-tube", tool: "study:runs", suite: "study" };
  await page.execute("app:suite-analysis");
  await page.execute("workspace:reset-layout", { asked: true });
  expect((await found(NOTE)).textContent).toContain("No results yet");
  // Said once: the tree gives the word, and the properties pane asks for no entry of it.
  expect(all("[data-note='no-run']")).toHaveLength(1);
  await eventually(() => all("[data-region='rail']")[0]?.textContent).toContain("No results yet");
  expect(all("[data-region='properties']")[0]?.textContent ?? "").not.toContain("Select an entry");
  const action = await found(`${NOTE} button`);
  expect(action.textContent).toMatch(/^Open Runs/);
  await pressed(async () => action);
  await found("[data-region='properties'] section[data-tool='study:runs']");
  expect(page.writes.filter((each) => each.name === "analysis/act").map((each) => each.values)).toEqual([
    { root: "/project", node: null, action: "runs" },
  ]);
  await eventually(() => all(NOTE).length).toBe(0);
});
