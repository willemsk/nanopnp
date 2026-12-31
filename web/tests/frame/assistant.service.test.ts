// VER-153 (b), (c), (e) and (h), on the page's side: the assistant's service, its switch and its key in
// the settings, and the kept conversations and the way to the settings in the column, over the recorded project `assistant/assisted`.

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
  SETUP,
  said,
  sent,
  serving,
  settingUp,
  setupSaid,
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
  const label = await named<HTMLLabelElement>(`${SETUP} label`, name);
  return first<HTMLInputElement>(`#${CSS.escape(label.htmlFor)}`);
}
async function typed(name: string, text: string): Promise<void> {
  const input = await box(name);
  input.focus();
  input.select();
  await userEvent.keyboard(`{Backspace}${text.replace(/[{[]/g, "$&$&")}`);
}
const keyBox = (): HTMLInputElement => first<HTMLInputElement>(`${SETUP} [data-key-box]`);
const press = (name: string): Promise<void> => button(name, SETUP);
const inColumn = (name: string): Promise<void> => button(name, COLUMN);
const inSetup = (selector: string): HTMLElement[] => all(`${SETUP} ${selector}`);
const held = (name: string): boolean =>
  inSetup("button")
    .find((each) => each.textContent?.trim() === name)
    ?.hasAttribute("disabled") ?? false;
const shownAddress = (): string =>
  inSetup("[data-address]")[0]?.textContent?.replace("Requests go to", "").trim() ?? "";

const SWITCH = "Switch on for this project";
const KEY = "sk-planted-0123456789";

test("test_ver153_c_the_switch_is_held_until_the_complete_address_stands_and_sends_the_key_then_itself", async () => {
  stated(page, OFF);
  await settingUp(page);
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
  // The settings close, and the column opens on the talk with the focus in its box for words.
  await eventually(pageShown).toBe("talk");
  expect(all(SETUP)).toEqual([]);
  await eventually(() => within("[data-words]")[0] === document.activeElement).toBe(true);
});

test("test_ver153_c_an_address_changed_again_holds_the_switch_until_its_own_answer", async () => {
  stated(page, OFF);
  await settingUp(page);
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
  await settingUp(page);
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
  await eventually(() => inSetup("[role='alert']").map((each) => each.textContent)).toEqual(["The disk is full."]);
  await settled(page);
  expect(sent(page).map(([name]) => name)).toHaveLength(writes);
  expect(state().on).toBe(false);
  expect(all(SETUP)).toHaveLength(1);
  // It is said at the box that it is about, and hides no address.
  const wrong = inSetup("input[aria-invalid='true']");
  expect(wrong).toEqual([refused === "key" ? keyBox() : await box("Address")]);
  expect(shownAddress()).toBe(refused === "key" ? ADDRESS : "");
});

test("test_ver153_c_a_service_whose_save_failed_is_sent_again_as_its_boxes_are_left_again", async () => {
  stated(page, OFF);
  await settingUp(page);
  const save = page.answers["write/assistant/service"];
  page.answers["write/assistant/service"] = () => {
    throw { refusal: "The project is locked." };
  };
  await typed("Address", "https://models.example.org/v1");
  await typed("Model", "large-chat");
  await userEvent.tab();
  await eventually(() => inSetup("[role='alert']")).toHaveLength(1);
  page.answers["write/assistant/service"] = save;
  (await box("Model")).focus();
  await userEvent.tab();
  await eventually(shownAddress).toBe(ADDRESS);
  await eventually(() => held(SWITCH)).toBe(false);
  expect(inSetup("[role='alert']")).toEqual([]);
});

test("test_ver153_c_the_page_before_the_switch_says_what_goes_where_what_stays_and_what_it_may_cost", async () => {
  stated(page, { on: false, conversation: null });
  await settingUp(page);
  for (const words of [
    `Sent to ${HOST}`,
    "Your messages, and the assistant's instructions and list of actions",
    "names, settings, results and file names",
    "The full conversation so far, with every request",
    "Never sent: structure files, full field data, and names of folders outside the project.",
    "Conversations are stored until you delete them.",
    "Deletions and solves need your approval.",
    "The service may bill you for each request.",
    "Not yet tested on our twelve trial tasks. Check its answers.",
  ])
    expect(setupSaid()).toContain(words);
  expect(shownAddress()).toBe(ADDRESS);
  await press(SWITCH);
  await eventually(() => sent(page)).toEqual([["enable", { address: ADDRESS }]]);
});

test("test_ver153_c_a_changed_address_shows_both_and_asks_again_with_no_box_for_words", async () => {
  await settingUp(page);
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
  await eventually(setupSaid).toContain("The address changed");
  expect(setupSaid()).toContain(`Before${ADDRESS}`);
  expect(setupSaid()).toContain("Nowhttp://localhost:11434/v1/chat/completions");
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
  await settingUp(page);
  await press("Change…");
  const address = await box("Address");
  await eventually(() => document.activeElement === address).toBe(true);
  // The key held for the old address is said to stay behind before the press that changes it.
  await typed("Address", "https://other.example.org/v1");
  expect(shownAddress()).toBe("");
  expect(setupSaid()).toContain("Next, you confirm the full address and switch the assistant on.");
  expect(setupSaid()).toContain("Your current key is for the previous address.");
  for (let count = 0; count < 9; count += 1) await userEvent.tab();
  await settled(page);
  expect(sent(page)).toEqual([]);
  expect(setupSaid()).toContain("This stops the answer in progress.");
  await press("Cancel");
  await eventually(shownAddress).toBe(ADDRESS);
  await press("Change…");
  expect((await box("Address")).value).toBe("https://models.example.org/v1");
  expect(setupSaid()).not.toContain("This stops the answer in progress.");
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
  await eventually(setupSaid).toContain("On for this project");
});

test("test_ver153_b_a_key_that_was_sent_is_in_no_box_state_or_storage_of_the_page", async () => {
  stated(page, { on: false });
  await settingUp(page);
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
  await settingUp(page);
  await eventually(setupSaid).toContain("From NANOPNP_ASSISTANT_KEY.");
  await press("Forget key");
  await eventually(setupSaid).toContain("No key is sent.");
  expect(held("Forget key")).toBe(true);
  await press("Switch off");
  await eventually(setupSaid).toContain(SWITCH);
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
  await inColumn("Conversations");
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

test("test_ver153_e_the_question_before_a_deletion_cuts_a_long_first_message", async () => {
  const list = page.answers["assistant/conversations"] as KeptList;
  const words = `First line\n${"word ".repeat(2000)}`;
  page.answers["assistant/conversations"] = {
    conversations: list.conversations.map((each) => (each.id === OLDER ? { ...each, words } : each)),
  };
  await opened(page);
  await inColumn("Conversations");
  await pressed(`${COLUMN} [data-conversation='${OLDER}'] [aria-label^='Delete conversation']`);
  const asked = (await found(ASKED)).textContent ?? "";
  expect(asked).toContain("“First line word");
  expect(asked).toContain("…” and its list of sent data will be deleted.");
  expect(asked.length).toBeLessThan(250);
  await button("Cancel", ASKED);
});

test("test_ver153_e_the_kept_conversations_are_read_on_the_pages_that_show_them_alone", async () => {
  await opened(page);
  page.asked.length = 0;
  page.changed("assistant:conversation");
  await eventually(() => page.asked).toContain("assistant/conversation");
  await settled(page);
  expect(page.asked).not.toContain("assistant/conversations");
  await inColumn("Conversations");
  await eventually(listed).toContain(OLDER);
  page.asked.length = 0;
  page.changed("assistant:conversation");
  await eventually(() => page.asked).toContain("assistant/conversations");
});

test("test_ver153_e_an_earlier_conversation_names_its_own_model_and_its_day", async () => {
  const key = Object.keys(page.answers).find((each) => /^assistant\/conversation\?/.test(each) && each.includes(OLDER));
  const talk = page.answers[key ?? ""] as Talk;
  page.answers[key ?? ""] = { ...talk, model: "older-chat" };
  await opened(page);
  await inColumn("Conversations");
  // One card says that it is the current one, and each names its day and its model.
  await eventually(() =>
    within("[data-conversation]:has(.np-KeptNow)").map((each) => each.dataset.conversation),
  ).toEqual([CURRENT]);
  for (const card of within("[data-conversation]"))
    expect(first(".np-KeptAt", card).textContent).toMatch(/^\d+ \w+, \d\d:\d\d · large-chat$/);
  await pressed(() => found(`${COLUMN} [data-conversation='${OLDER}'] .np-KeptName`));
  await eventually(() => within(".np-AssistantModel").map((each) => each.textContent)).toEqual(["older-chat"]);
  expect(first(`${COLUMN} .np-SayFoot`).textContent).toMatch(/^\d+ \w+, \d\d:\d\d\. Read only\./);
});

test("test_ver153_e_a_press_anywhere_on_a_conversations_card_opens_it_but_for_its_two_buttons", async () => {
  await opened(page);
  await inColumn("Conversations");
  const card = await found(`${COLUMN} [data-conversation='${OLDER}']`);
  card.scrollIntoView({ block: "center" });
  const hit = (x: number, y: number): string | undefined =>
    document.elementFromPoint(x, y)?.closest<HTMLElement>("button")?.className;
  const box = card.getBoundingClientRect();
  // Its empty corners, and the day under its name.
  for (const [x, y] of [
    [box.left + 4, box.top + 4],
    [box.right - 4, box.top + 4],
    [box.left + 20, box.bottom - 8],
  ] as const)
    expect(hit(x, y)).toBe("np-KeptName");
  for (const does of card.querySelectorAll<HTMLElement>(".np-KeptDoes button")) {
    const at = does.getBoundingClientRect();
    expect(hit(at.x + at.width / 2, at.y + at.height / 2)).toBe(does.className);
  }
  await userEvent.click(card, { position: { x: 20, y: box.height - 8 } });
  await eventually(pageShown).toBe("kept");
});

test("test_ver153_h_each_page_of_the_column_calls_the_assistant_a_preview", async () => {
  await opened(page);
  const preview = (): string[] => within(".np-AssistantHead .np-Preview").map((each) => each.textContent ?? "");
  expect([pageShown(), preview()]).toEqual(["talk", ["Preview"]]);
  await inColumn("Conversations");
  await eventually(() => [pageShown(), preview()]).toEqual(["conversations", ["Preview"]]);
  await pressed(() => found(`${COLUMN} [data-conversation='${OLDER}'] .np-KeptName`));
  await eventually(() => [pageShown(), preview()]).toEqual(["kept", ["Preview"]]);
  await inColumn("Back to the conversations");
  await inColumn("Back to the conversation");
  await eventually(pageShown).toBe("talk");
  stated(page, { on: false });
  await eventually(() => [pageShown(), preview()]).toEqual(["off", ["Preview"]]);
  await settingUp(page);
  expect(all(".np-SettingsSection .np-Preview").map((each) => each.textContent)).toEqual(["Preview"]);
});

test.each([
  ["not set", OFF, "Not set up", "Set up in Settings…"],
  ["set", { on: false }, "Off for this project", "Switch on in Settings…"],
  ["changed", { on: false, before: "https://other.example.org/v1" }, "The address changed", "Switch on in Settings…"],
] as const)(
  "test_ver153_c_the_column_of_a_service_that_is_%s_has_no_box_for_words_and_leads_to_the_settings",
  async (_, change, why, way) => {
    stated(page, change);
    await opened(page);
    expect(pageShown()).toBe("off");
    expect(within(":is([data-words], [data-key-box], input)")).toEqual([]);
    expect(said()).toContain(why);
    expect(within("[data-conversation]").length).toBeGreaterThan(0);
    await eventually(() => document.activeElement?.textContent).toBe(way);
    await inColumn(way);
    await found(SETUP);
    // The settings show this section alone, with the focus on its first control.
    await eventually(() => document.activeElement?.closest(SETUP) !== null).toBe(true);
    expect(all(".np-SettingsSection h3").map((each) => each.textContent)).toEqual(["AssistantPreview"]);
    await page.quiet();
    expect(sent(page)).toEqual([]);
  },
);

test("test_ver153_c_the_gear_and_the_search_of_the_settings_find_the_section", async () => {
  await opened(page);
  await inColumn("Assistant settings");
  await found(SETUP);
  const { store } = await import("../../src/frame/store");
  const heads = (): (string | null)[] => all(".np-SettingsSection h3").map((each) => each.textContent);
  page.answers["frame/store"] = null;
  // Unlike the search that the gear opens them with, an empty one lists it among the other sections.
  store.set({ dialog: null, opening: "" });
  await eventually(() => all(SETUP)).toEqual([]);
  await page.execute("app:settings");
  await eventually(heads).toContain("AssistantPreview");
  expect(heads().length).toBeGreaterThan(3);
  store.set({ dialog: null });
  await page.execute("app:settings", { search: "model format" });
  await eventually(heads).toEqual(["AssistantPreview"]);
});

test("test_ver153_b_a_key_that_was_typed_and_not_sent_goes_as_the_settings_close", async () => {
  stated(page, { on: false });
  await settingUp(page);
  keyBox().focus();
  await userEvent.keyboard(KEY);
  await userEvent.keyboard("{Escape}");
  await eventually(() => all(SETUP)).toEqual([]);
  await settled(page);
  expect(sent(page)).toEqual([]);
  expect(document.documentElement.outerHTML).not.toContain(KEY);
  await settingUp(page);
  expect(keyBox().value).toBe("");
});
