// VER-153 (i), on the page's side: the view *Sent data* over the recorded project `assistant/assisted`: each request
// and each piece of it, what was left out, the exact text copied, and a conversation that goes on or is deleted.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { clipboard } from "../browser";
import { COLUMN, CURRENT, HOST, OLDER, opened, stated } from "../frame/assistant";
import { all, button, eventually, first, named, pressed, settled } from "../frame/frame";
import { type OpenPage, openPage } from "../page";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("assistant/assisted");
});
beforeEach(() => page.fresh());

interface Sent {
  requests: { failed: string | null }[];
  words: string;
}
interface Body {
  text: string;
  pieces: { who: string; text: string; actions: string[]; names: string[]; characters: number }[];
  instead: string[];
}
const VIEW = ".np-sent";
const body = (id: string, request: number): string => `assistant/sent-body?id=${id}&request=${request}`;
const recorded = <T>(key: string): T => page.answers[key] as T;
const rows = (): HTMLElement[] => all(`${VIEW} tbody tr`);
const pieces = (): HTMLElement[] => all(`${VIEW} details`);
const texts = (): (string | null)[] => all(`${VIEW} details > pre`).map((each) => each.textContent);

async function shown(id = CURRENT): Promise<void> {
  const { workspace } = await import("../../src/platform/workspace");
  workspace.open("assistant:sent", { conversation: id });
  await eventually(() => rows().length).toBeGreaterThan(0);
  await page.quiet();
}
async function open(request: number): Promise<void> {
  await pressed(`${VIEW} tr[data-request='${request}'] button`);
  await page.quiet();
}

test("test_ver153_i_each_request_and_each_piece_is_listed_in_order_and_whole", async () => {
  await opened(page);
  await button("Sent data (8)", COLUMN);
  const { requests, words } = recorded<Sent>(`assistant/sent?id=${CURRENT}`);
  await eventually(() => rows().length).toBe(requests.length);
  const summary = first(`${VIEW} .np-sent-summary`).textContent;
  expect(summary).toContain(words);
  expect(summary).toContain(`${requests.length} requests to https://${HOST}/v1/chat/completions, without a key.`);
  for (const request of [0, 2]) {
    if (request > 0) await open(request);
    const held = recorded<Body>(body(CURRENT, request));
    await eventually(texts).toEqual(held.pieces.map(({ text }) => text));
    expect(pieces().map((each) => each.dataset.who)).toEqual(held.pieces.map(({ who }) => who));
  }
  const heads = all(`${VIEW} summary`).map((each) => (each.textContent ?? "").replace(/[\d,]+ characters?$/, ""));
  expect(heads.slice(0, 5)).toEqual([
    "Instructions",
    "Actions (33)",
    "You",
    "large-chat: 2 actions",
    "Read projectlist_project",
  ]);
});

test("test_ver153_i_copy_puts_the_exact_text_of_the_open_request_on_the_clipboard", async () => {
  const copied = clipboard();
  await shown();
  await open(1);
  await button("Copy the exact text of this request", VIEW);
  const { text } = recorded<Body>(body(CURRENT, 1));
  await eventually(() => copied.text.length).toBe(text.length);
  expect(copied.text === text).toBe(true);
});

test("test_ver153_i_what_stands_in_the_place_of_something_left_out_is_underlined_wherever_it_is", async () => {
  const held = structuredClone(recorded<Body>(body(CURRENT, 0)));
  const [project, folder, short, leftOut] = held.instead;
  held.pieces = [
    { who: "user", actions: [], names: [], characters: 9, text: `Look in ${project}, ${folder} and ${short}x.pdb` },
    {
      who: "answer",
      actions: ["read_item"],
      names: ["Read item"],
      characters: 9,
      text: `${leftOut}a file\n${project}`,
    },
    { who: "model", actions: [], names: [], characters: 9, text: "Nothing here." },
  ];
  page.answers[body(CURRENT, 0)] = held;
  await shown();
  const marked = pieces().map((piece) => all("pre u", piece).map((each) => each.textContent));
  expect(marked).toEqual([[project, folder, short], [leftOut, project], []]);
  expect(texts()).toEqual(held.pieces.map(({ text }) => text));
});

test("test_ver153_i_a_kept_conversation_is_read_by_its_id_with_the_assistant_off_too", async () => {
  stated(page, { on: false });
  await shown(OLDER);
  expect(page.asked.filter((each) => each.startsWith("assistant/sent"))).toEqual([
    `assistant/sent?id=${OLDER}`,
    body(OLDER, 0),
  ]);
  expect(rows()).toHaveLength(recorded<Sent>(`assistant/sent?id=${OLDER}`).requests.length);
});

test("test_ver153_i_a_request_more_joins_the_list_with_the_open_one_still_open", async () => {
  await shown();
  await open(1);
  const key = `assistant/sent?id=${CURRENT}`;
  const sent = structuredClone(recorded<Sent>(key));
  const before = pieces();
  page.answers[key] = { ...sent, requests: [...sent.requests, { ...sent.requests[0], failed: "unreached" }] };
  page.changed("assistant:conversation");
  await eventually(() => rows().length).toBe(sent.requests.length + 1);
  expect(rows().at(-1)?.textContent).toContain("no answer");
  expect(all(`${VIEW} [aria-current]`).map((each) => each.closest("tr")?.dataset.request)).toEqual(["1"]);
  // The pieces are the same elements, folded and scrolled as the user left them.
  expect(pieces()).toEqual(before);
});

test("test_ver153_i_a_deleted_conversation_leaves_the_refusals_line_and_none_of_its_text", async () => {
  await shown(OLDER);
  const REFUSAL = "This conversation was deleted or cannot be read.";
  const refuse = (): never => {
    throw { refusal: REFUSAL };
  };
  page.answers[`assistant/sent?id=${OLDER}`] = refuse;
  page.answers[body(OLDER, 0)] = refuse;
  page.changed("assistant:conversation");
  const { words } = recorded<Sent>(`assistant/sent?id=${CURRENT}`);
  const panel = (): string =>
    all("[data-view-id^='assistant:sent']")
      .map((each) => each.textContent)
      .join();
  await eventually(panel).toContain(REFUSAL);
  expect(all(`${VIEW} *`)).toEqual([]);
  // One opened after it was deleted, as a saved layout opens it, says the same.
  await page.execute("workspace:close-view");
  const { workspace } = await import("../../src/platform/workspace");
  workspace.open("assistant:sent", { conversation: OLDER });
  await eventually(panel).toContain(REFUSAL);
  expect(all(`${VIEW} *`)).toEqual([]);
  expect(panel()).not.toContain(words);
});

test("test_ver153_i_a_lost_connection_empties_nothing", async () => {
  await shown();
  const before = texts();
  const { server } = await import("../../src/platform/server");
  const { read } = server;
  let lost = 0;
  server.read = () => {
    lost += 1;
    return Promise.reject(new TypeError("Failed to fetch"));
  };
  try {
    page.changed("assistant:conversation");
    // The view's own read, and the column's none, since it is folded.
    await eventually(() => lost).toBe(1);
    await settled(page);
  } finally {
    server.read = read;
  }
  expect(texts()).toEqual(before);
});

test("test_ver153_i_a_request_that_cannot_be_read_leaves_the_mark_at_the_one_that_is_shown", async () => {
  await shown();
  const marks = (): (string | undefined)[] =>
    all(`${VIEW} [aria-current]`).map((each) => each.closest("tr")?.dataset.request);
  const before = texts();
  const { server } = await import("../../src/platform/server");
  const { read } = server;
  let lost = 0;
  server.read = () => {
    lost += 1;
    return Promise.reject(new TypeError("Failed to fetch"));
  };
  try {
    await pressed(`${VIEW} tr[data-request='2'] button`);
    await eventually(() => lost).toBe(1);
    // *Copy* copies the text that is shown, so a mark at another request would name the wrong one.
    await eventually(marks).toEqual(["0"]);
  } finally {
    server.read = read;
  }
  expect(texts()).toEqual(before);
  await open(2);
  expect(marks()).toEqual(["2"]);
});

test("test_ver153_i_an_action_that_the_page_does_not_offer_shows_its_raw_name", async () => {
  const held = structuredClone(recorded<Body>(body(CURRENT, 0)));
  held.pieces = [{ who: "answer", actions: ["make_coffee"], names: ["make_coffee"], characters: 2, text: "{}" }];
  page.answers[body(CURRENT, 0)] = held;
  await shown();
  await named(`${VIEW} .np-sent-name`, "make_coffee");
  expect(first(`${VIEW} summary code`).textContent).toBe("make_coffee");
});
