// VER-120 (i), on the page's side: every row of the project tree and *Back*, over the recorded project with no charge.

import { beforeAll, beforeEach, test } from "vitest";
import type { OpenPage } from "../page";
import { openProject, WALK, walked } from "./tree";

let page: OpenPage;
beforeAll(async () => {
  page = await openProject("project/uncharged");
});
beforeEach(() => page.fresh());

test("test_ver120_i_each_row_shows_its_suite_and_tool_and_back_walks_them_all_uncharged", WALK, () => walked(page, 0));
