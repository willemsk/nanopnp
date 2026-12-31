// VER-153 (b), (c), (e) and (h), on the page's side: the page of the assistant's service, its switch and its key, and
// the kept conversations, over the recorded project `assistant/assisted`.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { userEvent } from "vitest/browser";
import type { AssistantState, KeptList, Talk } from "../../src/frame/assistant/held";
import { type OpenPage, openPage } from "../page";
import {
  ADDRESS,
  COLUMN,
  CURRENT,
  HOST,
  OLDER,
  opened,
  pageShown,
  said,
  sent,
  serving,
  stated,
  within,
} from "./assistant";
import { all, button, eventually, first, found, named, pressed, settled } from "./frame";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("assistant/assisted");
});
beforeEach(async () => {
  await page.fresh();
  serving(page);
});

const OFF: Partial<AssistantState> = {
  service: null,
  on: false,
  address: null,
  conversation: null,
  entries: 0,
  solves: [],
};
const state = (): AssistantState => page.answers["assistant/state"] as AssistantState;
/** The box whose label reads `name`. */
async function box(name: string): Promise<HTMLInputElement> {
  const label = await named<HTMLLabelElement>(`${COLUMN} label`, name);
  return first<HTMLInputElement>(`#${CSS.escape(label.htmlFor)}`);
}
async function typed(name: string, text: string): Promise<void> {
  const input = await box(name);
  input.focus();
  input.select();
  await userEvent.keyboard(`{Backspace}${text.replace(/[{[]/g, "$&$&")}`);
}
const keyBox = (): HTMLInputElement => first<HTMLInputElement>(`${COLUMN} [data-key-box]`);
const press = (name: string): Promise<void> => button(name, COLUMN);
const held = (name: string): boolean =>
  within("button")
    .find((each) => each.textContent?.trim() === name)
    ?.hasAttribute("disabled") ?? false;
const shownAddress = (): string => within("[data-address]")[0]?.textContent?.replace("Requests go to", "").trim() ?? "";

const SWITCH = "Switch on for this project";
const KEY = "sk-planted-0123456789";

test("test_ver153_c_the_switch_is_held_until_the_complete_address_stands_and_sends_the_key_then_itself", async () => {
  stated(page, OFF);
  await opened(page);
  expect(pageShown()).toBe("service");
  expect(within("[data-words]")).toEqual([]);
  expect(held(SWITCH)).toBe(true);
  await typed("Address", "https://models.example.org/v1/");
  await typed("Model", "large-chat");
  expect(sent(page)).toEqual([]);
  await userEvent.tab();
  await eventually(shownAddress).toBe(ADDRESS);
  const service = { address: "https://models.example.org/v1/", format: "openai", model: "large-chat" };
  expect(sent(page)).toEqual([["service", service]]);
  await eventually(() => held(SWITCH)).toBe(false);
  // Left again with nothing changed, it sends nothing.
  (await box("Model")).focus();
  await userEvent.tab();
  await settled(page);
  expect(sent(page)).toHaveLength(1);

  keyBox().focus();
  await userEvent.keyboard(KEY);
  await press(SWITCH);
  await eventually(() => sent(page).slice(1)).toEqual([
    ["key", { address: ADDRESS, key: KEY }],
    ["enable", { address: ADDRESS }],
  ]);
  await eventually(pageShown).toBe("talk");
  // The button that was pressed is gone, and the focus stays in the column.
  await eventually(() => within("[data-words]")[0] === document.activeElement).toBe(true);
});

test("test_ver153_c_an_address_changed_again_holds_the_switch_until_its_own_answer", async () => {
  stated(page, OFF);
  await opened(page);
  await typed("Address", "https://models.example.org/v1");
  await typed("Model", "large-chat");
  await userEvent.tab();
  await eventually(shownAddress).toBe(ADDRESS);
  await typed("Address", "https://other.example.org/v1");
  expect(held(SWITCH)).toBe(true);
  expect(shownAddress()).toBe("");
  await userEvent.tab();
  await userEvent.tab();
  await userEvent.tab();
  await userEvent.tab();
  await userEvent.tab();
  await eventually(shownAddress).toBe("https://other.example.org/v1/chat/completions");
  await eventually(() => held(SWITCH)).toBe(false);
});

test.each([
  ["service", 1],
  ["key", 2],
])("test_ver153_c_nothing_is_sent_after_a_refusal_of_the_%s", async (refused, writes) => {
  stated(page, OFF);
  await opened(page);
  const refuse = (): never => {
    throw { refusal: "The disk is full." };
  };
  page.answers[`write/assistant/${refused}`] = refuse;
  await typed("Address", "https://models.example.org/v1");
  await typed("Model", "large-chat");
  await userEvent.tab();
  if (refused === "key") {
    await eventually(shownAddress).toBe(ADDRESS);
    keyBox().focus();
    await userEvent.keyboard(KEY);
    await press(SWITCH);
  }
  await eventually(() => within("[role='alert']").map((each) => each.textContent)).toEqual(["The disk is full."]);
  await settled(page);
  expect(sent(page).map(([name]) => name)).toHaveLength(writes);
  expect(state().on).toBe(false);
  expect(pageShown()).toBe("service");
});

test("test_ver153_c_the_page_before_the_switch_says_what_goes_where_what_stays_and_what_it_may_cost", async () => {
  stated(page, { on: false, conversation: null });
  await opened(page);
  for (const words of [
    `Sent to ${HOST}`,
    "Everything that you write to the assistant",
    "names, settings, results and names of files",
    "The whole conversation again with each request",
    "Structure files, whole fields and the names of folders outside the project are never sent.",
    "Conversations are kept until you delete them.",
    "A deletion or a solve waits for you.",
    "The service may bill you for each request.",
    "Not yet tried on the twelve test tasks. Check its answers.",
  ])
    expect(said()).toContain(words);
  expect(shownAddress()).toBe(ADDRESS);
  await press(SWITCH);
  await eventually(() => sent(page)).toEqual([["enable", { address: ADDRESS }]]);
});

test("test_ver153_c_a_changed_address_shows_both_and_asks_again_with_no_box_for_words", async () => {
  await opened(page);
  await press("Service and conversations");
  await press("Change…");
  await typed("Address", "http://localhost:11434/v1");
  page.answers["write/assistant/service"] = () => {
    page.answers["assistant/state"] = {
      ...state(),
      service: { address: "http://localhost:11434/v1", format: "openai", model: "large-chat" },
      address: "http://localhost:11434/v1/chat/completions",
      before: ADDRESS,
      on: false,
      conversation: null,
    };
    return state();
  };
  keyBox().focus();
  await userEvent.keyboard(KEY);
  await press("Use this service");
  await eventually(() => said()).toContain("The address changed");
  expect(said()).toContain(`Before${ADDRESS}`);
  expect(said()).toContain("Nowhttp://localhost:11434/v1/chat/completions");
  expect(within("[data-words]")).toEqual([]);
  // The key typed for the new address stays in its box until that address is switched on.
  expect(sent(page).map(([name]) => name)).toEqual(["service"]);
  expect(keyBox().value).toBe(KEY);
  await press("Switch on for this address");
  const address = "http://localhost:11434/v1/chat/completions";
  await eventually(() => sent(page).slice(1)).toEqual([
    ["key", { address, key: KEY }],
    ["enable", { address }],
  ]);
});

test("test_ver153_c_a_service_that_is_on_changes_at_a_press_alone_and_cancel_gives_it_back", {
  tags: ["ci"],
}, async () => {
  stated(page, { running: true, key: "pasted" });
  await opened(page);
  await press("Service and conversations");
  await press("Change…");
  const address = await box("Address");
  await eventually(() => document.activeElement === address).toBe(true);
  // The key held for the old address is said to stay behind before the press that changes it.
  await typed("Address", "https://other.example.org/v1");
  expect(shownAddress()).toBe("");
  expect(said()).toContain("Next, you see the complete address and switch the assistant on for it.");
  expect(said()).toContain("The key held is for the address before.");
  for (let count = 0; count < 9; count += 1) await userEvent.tab();
  await settled(page);
  expect(sent(page)).toEqual([]);
  expect(said()).toContain("The answer on its way stops.");
  await press("Cancel");
  await eventually(shownAddress).toBe(ADDRESS);
  await press("Change…");
  expect((await box("Address")).value).toBe("https://models.example.org/v1");
  expect(said()).not.toContain("The answer on its way stops.");
  await typed("Model", "small-chat");
  await userEvent.keyboard("{Escape}");
  await eventually(shownAddress).toBe(ADDRESS);
  expect(sent(page)).toEqual([]);

  await press("Change…");
  await typed("Model", "small-chat");
  keyBox().focus();
  await userEvent.keyboard(KEY);
  await press("Use this service");
  await eventually(() => sent(page)).toEqual([
    ["service", { address: "https://models.example.org/v1", format: "openai", model: "small-chat" }],
    ["key", { address: ADDRESS, key: KEY }],
  ]);
  await eventually(() => said()).toContain("On for this project");
});

test("test_ver153_b_a_key_that_was_sent_is_in_no_box_state_or_storage_of_the_page", async () => {
  stated(page, { on: false });
  await opened(page);
  keyBox().focus();
  await userEvent.keyboard(KEY);
  expect([keyBox().type, keyBox().autocomplete, keyBox().closest("form")]).toEqual(["password", "off", null]);
  await press(SWITCH);
  await eventually(pageShown).toBe("talk");
  await settled(page);
  const { store } = await import("../../src/frame/store");
  const kept = [store.get(), page.state(), { ...window.sessionStorage }, { ...window.localStorage }];
  expect(JSON.stringify(kept)).not.toContain(KEY);
  const values = all<HTMLInputElement>("input, textarea").map(({ value }) => value);
  expect(values.join()).not.toContain(KEY);
  expect(document.documentElement.outerHTML).not.toContain(KEY);
});

test("test_ver153_c_forget_key_and_switch_off_send_themselves_and_the_page_says_where_the_key_comes_from", async () => {
  stated(page, { key: "variable" });
  await opened(page);
  await press("Service and conversations");
  await eventually(() => said()).toContain("From NANOPNP_ASSISTANT_KEY.");
  await press("Forget key");
  await eventually(() => said()).toContain("None is sent.");
  expect(held("Forget key")).toBe(true);
  await press("Switch off");
  await eventually(() => said()).toContain(SWITCH);
  expect(sent(page)).toEqual([
    ["forget-key", {}],
    ["disable", {}],
  ]);
});

const ASKED = "[role='alertdialog']";
const listed = (): (string | undefined)[] => within("[data-conversation]").map((each) => each.dataset.conversation);

test("test_ver153_e_a_conversation_is_deleted_only_after_a_question_that_no_setting_switches_off", async () => {
  // The setting *Ask before resetting or quitting* switched off.
  const settings = page.answers["frame/settings"] as { id: string; value: unknown }[];
  page.answers["frame/settings"] = settings.map((each) => (each.id === "confirm" ? { ...each, value: false } : each));
  page.changed("frame:settings");
  await opened(page);
  await press("Service and conversations");
  const many = (page.answers["assistant/conversations"] as KeptList).conversations.length;
  await eventually(listed).toHaveLength(many);
  const remove = `${COLUMN} [data-conversation='${OLDER}'] [aria-label^='Delete conversation']`;
  await pressed(remove);
  await found(ASKED);
  await button("Cancel", ASKED);
  await eventually(() => all(ASKED)).toEqual([]);
  expect(sent(page)).toEqual([]);
  await pressed(remove);
  await found(ASKED);
  await button("Delete", ASKED);
  await eventually(listed).not.toContain(OLDER);
  expect(sent(page)).toEqual([["forget", { conversation: OLDER }]]);
  expect(listed()).toContain(CURRENT);
});

test("test_ver153_e_an_earlier_conversation_names_its_own_model_and_its_day", async () => {
  const key = Object.keys(page.answers).find((each) => /^assistant\/conversation\?/.test(each) && each.includes(OLDER));
  const talk = page.answers[key ?? ""] as Talk;
  page.answers[key ?? ""] = { ...talk, model: "older-chat" };
  await opened(page);
  await press("Service and conversations");
  // The list says which of them goes on.
  await eventually(() =>
    within("[data-conversation]:has(.np-KeptAt)")
      .filter((each) => first(".np-KeptAt", each).textContent?.endsWith("(goes on)"))
      .map((each) => each.dataset.conversation),
  ).toEqual([CURRENT]);
  await pressed(() => found(`${COLUMN} [data-conversation='${OLDER}'] .np-KeptName`));
  await eventually(() => within(".np-AssistantModel").map((each) => each.textContent)).toEqual(["older-chat"]);
  expect(first(`${COLUMN} .np-SayFoot`).textContent).toMatch(/^\d+ \w+, \d\d:\d\d\. Read only\./);
});

test("test_ver153_h_each_page_of_the_column_calls_the_assistant_a_preview", async () => {
  await opened(page);
  const preview = (): string[] => within(".np-AssistantHead .np-Preview").map((each) => each.textContent ?? "");
  expect([pageShown(), preview()]).toEqual(["talk", ["Preview"]]);
  await press("Service and conversations");
  await eventually(() => [pageShown(), preview()]).toEqual(["service", ["Preview"]]);
  await pressed(() => found(`${COLUMN} [data-conversation='${OLDER}'] .np-KeptName`));
  await eventually(() => [pageShown(), preview()]).toEqual(["kept", ["Preview"]]);
  await press("Back to the conversations");
  await press("Back to the conversation");
  await eventually(pageShown).toBe("talk");
  stated(page, { on: false });
  await eventually(() => [pageShown(), preview()]).toEqual(["service", ["Preview"]]);
});
