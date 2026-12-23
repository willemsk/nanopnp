// VER-120 (i), on the page's side: every row of the project tree and *Back*, and each model's marks, over the recorded
// project that holds a refused value.

import { beforeAll, beforeEach, test } from "vitest";
import type { OpenPage } from "../page";
import { marked, openProject, WALK, walked } from "./tree";

let page: OpenPage;
beforeAll(async () => {
  page = await openProject("project/refused");
});
beforeEach(() => page.fresh());

test("test_ver120_i_each_row_shows_its_suite_and_tool_and_back_walks_them_all_refused", WALK, () => walked(page, 0));

test("test_ver120_i_models_carry_their_marks_and_the_filter_keeps_what_is_changed_refused", () => marked(page));
