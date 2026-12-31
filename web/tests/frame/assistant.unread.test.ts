// VER-153 (e), on the page's side: a page whose first read of the assistant's state is refused starts all the same, and
// its column says why until the state is read, over the recorded project `assistant/assisted`.

import { beforeAll, beforeEach, expect, test } from "vitest";
import type { AssistantState } from "../../src/frame/assistant/held";
import { type OpenPage, openPage } from "../page";
import { COLUMN, opened, pageShown, said } from "./assistant";
import { button, eventually } from "./frame";

const REFUSAL = "The assistant's files in your settings folder cannot be read or written: Permission denied.";

let page: OpenPage;
let state: AssistantState;
beforeAll(async () => {
  page = await openPage("assistant/assisted", (answers) => {
    state = answers["assistant/state"] as AssistantState;
    answers["assistant/state"] = () => {
      throw { refusal: REFUSAL };
    };
  });
});
beforeEach(() => page.fresh());

test("test_ver153_e_the_page_starts_where_the_assistants_state_cannot_be_read_and_reads_it_again", async () => {
  await opened(page);
  expect(said()).toContain(`Could not load the assistant. ${REFUSAL}`);
  page.answers["assistant/state"] = state;
  await button("Try again", COLUMN);
  await eventually(pageShown).toBe("talk");
  expect(said()).not.toContain(REFUSAL);
});
