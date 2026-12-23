// VER-102 (d), on the page's side: the problems of the recorded state whose boot was refused.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { type OpenPage, openPage } from "../page";
import { all, eventually, first, found } from "./frame";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/refused");
});
beforeEach(() => page.fresh());

test("test_ver102_d_the_refused_state_lists_its_refusal_among_the_problems", async () => {
  const listed = page.answers["frame/problems"] as { message: string }[];
  expect(listed.length).toBeGreaterThanOrEqual(1);
  await page.execute("app:show-problems");
  await found("[data-problems]");
  await eventually(() => all("[data-problems] > li").length).toBe(listed.length);
  await eventually(() => first("[data-problems]").textContent).toContain(listed[0].message);
});
