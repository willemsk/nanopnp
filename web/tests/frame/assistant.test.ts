// VER-153 (e), (f) and (g), on the page's side: the assistant's talk with its cards, the one telling of a request, and
// the dot of a column that is folded, over the recorded project `assistant/assisted`.

import { beforeAll, beforeEach, expect, onTestFinished, test } from "vitest";
import { userEvent, page as window_ } from "vitest/browser";
import type { RequestsView } from "../../src/frame/asked";
import type { Entry, Solving, Standing, Talk } from "../../src/frame/assistant/held";
import { type OpenPage, openPage } from "../page";
import { COLUMN, OLDER, opened, SETUP, said, sent, serving, stated, taking, talked, within } from "./assistant";
import { all, button, eventually, first, found, named, pressed, settled } from "./frame";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("assistant/assisted");
});
beforeEach(async () => {
  await page.fresh();
  serving(page);
});

type Of<K extends Entry["kind"]> = Extract<Entry, { kind: K }>;
const at = "2026-12-31T08:00:00Z";
const recorded = <K extends Entry["kind"]>(kind: K): Of<K> =>
  (page.answers["assistant/conversation"] as Talk).entries.find((each) => each.kind === kind) as Of<K>;
const press = (name: string): Promise<void> => button(name, COLUMN);
const buttons = (): (string | undefined)[] => within(".np-Card button").map((each) => each.textContent?.trim());
const can = (name: string): boolean[] =>
  within("button")
    .filter((each) => each.textContent?.trim() === name)
    .map((each) => !each.hasAttribute("disabled"));
const words = (): HTMLTextAreaElement => first<HTMLTextAreaElement>(`${COLUMN} [data-words]`);

// -- (e) The cards -------------------------------------------------------------------------------------------------

test("test_ver153_e_undo_is_offered_for_the_last_edit_alone_and_sends_the_step_that_its_card_shows", async () => {
  await opened(page);
  const edit = recorded("edit");
  page.answers["frame/history"] = { undo: "Comparison comparison-1 added", redo: null };
  page.changed("frame:history");
  const cases: [Standing, boolean[], string][] = [
    ["last", [true], "Changed"],
    ["later", [false], "Undo “Comparison comparison-1 added” first."],
    ["gone", [false], "Undo is no longer available. Change the value back by hand."],
    ["undone", [], "Undone"],
    [null, [false], "Changed"],
  ];
  for (const [stands, offered, says] of cases) {
    talked(page, () => [{ ...edit, step: "step-of-the-card", stands }]);
    await eventually(() => first(`${COLUMN} .np-Card`).dataset.stands).toBe(stands ?? undefined);
    await eventually(() => can("Undo")).toEqual(offered);
    expect(said()).toContain(says);
    expect(said()).toContain("10 mV → is now 75 mV");
  }
  // An edit that left no step has nothing to undo.
  talked(page, () => [{ ...edit, step: null, stands: null }]);
  await eventually(() => can("Undo")).toEqual([]);

  talked(page, () => [{ ...edit, step: "step-of-the-card", stands: "last" }]);
  await eventually(() => can("Undo")).toEqual([true]);
  await press("Undo");
  await eventually(() => sent(page)).toEqual([["undo", { step: "step-of-the-card" }]]);
  // Its button goes, and the card has the focus that the button had.
  talked(page, () => [{ ...edit, step: "step-of-the-card", stands: "undone" }]);
  await eventually(() => document.activeElement === first(`${COLUMN} .np-Card`)).toBe(true);
});

test("test_ver153_e_an_undo_that_is_refused_says_why_on_its_card", async () => {
  await opened(page);
  page.answers["write/assistant/undo"] = () => {
    throw { refusal: "This edit is not the last step any more." };
  };
  talked(page, () => [{ ...recorded("edit"), step: "a", stands: "last" }]);
  await eventually(() => can("Undo")).toEqual([true]);
  await press("Undo");
  await eventually(() => within(".np-Card [role='alert']").map((each) => each.textContent)).toEqual([
    "This edit is not the last step any more.",
  ]);
});

const WAITING = {
  id: "d".repeat(16),
  title: "Delete the study “tube-100mV”?",
  said: "Deletes the study file and its sweep settings. Its 2 runs are kept.",
};

test.each([
  ["Delete", true],
  ["Keep", false],
])("test_ver153_e_a_deletion_that_waits_is_answered_by_one_press_of_%s", async (name, yes) => {
  let answer: () => void = () => undefined;
  page.answers["write/assistant/answer"] = () =>
    new Promise((done) => {
      answer = () => done(true);
    });
  stated(page, { running: true, waiting: WAITING });
  await opened(page);
  const card = await found(`${COLUMN} [data-deletion='${WAITING.id}']`);
  expect(card.textContent).toContain(WAITING.title);
  expect(card.textContent).toContain(WAITING.said);
  expect(sent(page)).toEqual([]);
  const given = await named(`${COLUMN} button`, name);
  await pressed(() => given);
  // Neither button sends again while the first answer is on its way.
  given.click();
  (await named(`${COLUMN} button`, yes ? "Keep" : "Delete")).click();
  await eventually(() => sent(page)).toEqual([["answer", { id: WAITING.id, yes }]]);
  stated(page, { running: true, waiting: null });
  answer();
  await eventually(() => within("[data-deletion]")).toEqual([]);
  expect(sent(page)).toHaveLength(1);
});

test("test_ver153_e_a_refused_value_is_said_with_the_values_that_its_setting_takes", async () => {
  await opened(page);
  await eventually(said).toContain(
    "Could not set the model of study tube-100mV to npp, which is not a physics model. " +
      "Use epnp-ns, pb, pb-linear, pnp, pnp-ns or poisson.",
  );
  // One with a space stands between quotation marks in the message.
  const refusal = { ...recorded("refusal"), label: "Model", item: "study/tube-100mV", value: "pnp ns" };
  const message = "Model is “pnp ns”, which is not a physics model. Use pnp-ns.";
  talked(page, () => [{ ...refusal, message }]);
  await eventually(said).toContain(
    "Could not set the model of study tube-100mV to “pnp ns”, which is not a physics model. Use pnp-ns.",
  );
});

const STATES: [Solving["state"], string, string[]][] = [
  ["waiting", "Needs approval", ["Details…", "Decline", "Approve"]],
  ["queued", "Queued", []],
  ["running", "Running", []],
  ["declined", "Declined", []],
  ["finished", "Solved", ["Open run", "Continue"]],
  ["failed", "Failed", ["Open run"]],
  ["stopped", "Stopped", ["Show the budget"]],
  ["gone", "Closed", []],
];

test("test_ver153_e_a_solve_says_how_it_stands_and_continue_stands_on_a_solved_one_alone", async () => {
  await opened(page);
  const solve = recorded("solve");
  for (const [state, title, offered] of STATES) {
    const stands: Solving =
      state === "waiting"
        ? (solve.stands as Solving)
        : {
            state,
            said: `The server says ${state}.`,
            request: null,
            budget: null,
            run: offered.includes("Open run") ? "runs/tube-iv/000000000003" : null,
            sweep: null,
          };
    talked(page, () => [{ ...solve, stands }]);
    await eventually(() => within(".np-Card").map((each) => each.dataset.solving)).toEqual([state]);
    expect(first(`${COLUMN} [data-state]`).textContent).toBe(title);
    expect(buttons()).toEqual(offered);
    if (["finished", "failed", "stopped", "gone"].includes(state)) expect(said()).toContain(stands.said);
  }
  // That it is solved is in the title, so the card says only what *Continue* does.
  talked(page, () => [
    { ...solve, stands: { ...(solve.stands as Solving), state: "finished", said: "Solved.", request: null } },
  ]);
  await eventually(said).toContain("Continue sends one more request, so the assistant can read the run.");
  expect(said()).not.toContain("Solved.");
});

test.each([
  ["study", "The run of tube-iv has ended. Go on."],
  ["sweep", "The sweep of tube-iv has ended. Go on."],
  ["mesh-check", "The mesh check of tube-iv has ended. Go on."],
  ["rebuild", "The repeated run of tube-iv has ended. Go on."],
] as const)("test_ver153_e_continue_sends_that_the_%s_has_ended_as_the_users_words", async (what, text) => {
  await opened(page);
  const stands: Solving = {
    state: "finished",
    said: "Solved.",
    request: null,
    budget: null,
    run: null,
    sweep: null,
  };
  const solve: Entry = { ...recorded("solve"), what, stands };
  talked(page, () => [solve]);
  await eventually(() => can("Continue")).toEqual([true]);
  await press("Continue");
  await eventually(() => sent(page)).toEqual([["send", { text }]]);
  // Once said, it is not offered again; nor is it while a turn runs.
  talked(page, () => [solve, { kind: "words", at, text }]);
  await eventually(() => can("Continue")).toEqual([]);
  talked(page, () => [solve]);
  await eventually(() => can("Continue")).toEqual([true]);
  stated(page, { running: true });
  await eventually(() => can("Continue")).toEqual([]);
});

test("test_ver153_e_of_two_solved_ones_continue_on_the_first_leaves_the_seconds", async () => {
  await opened(page);
  const stands: Solving = { state: "finished", said: "Solved.", request: null, budget: null, run: null, sweep: null };
  const [one, other]: Of<"solve">[] = ["tube-a", "tube-b"].map((study) => ({ ...recorded("solve"), study, stands }));
  talked(page, () => [one, other, { kind: "words", at, text: "The run of tube-a has ended. Go on." }]);
  await eventually(() => can("Continue")).toEqual([true]);
  await press("Continue");
  await eventually(() => sent(page)).toEqual([["send", { text: "The run of tube-b has ended. Go on." }]]);
});

test("test_ver153_e_continue_pressed_twice_sends_once_and_its_refusal_goes_as_a_turn_runs", async () => {
  await opened(page);
  let refuse: () => void = () => undefined;
  page.answers["write/assistant/send"] = () =>
    new Promise((_, fail) => {
      refuse = () => fail({ refusal: "The project is locked." });
    });
  talked(page, () => [{ kind: "ended", at, reason: "limit", text: "The limit." }]);
  const again = await named(`${COLUMN} .np-TalkLine button`, "Continue");
  again.click();
  again.click();
  await eventually(() => sent(page)).toEqual([["send", { text: "Go on." }]]);
  refuse();
  const alerts = (): (string | null)[] => within("[role='alert']").map((each) => each.textContent);
  await eventually(alerts).toEqual(["The project is locked."]);
  expect(sent(page)).toHaveLength(1);
  stated(page, { running: true });
  await eventually(alerts).toEqual([]);
});

test("test_ver153_e_an_action_that_changed_nothing_and_a_read_that_failed_are_said_as_such", async () => {
  await opened(page);
  const same = { path: "a", label: "Bias", before: "10 mV", after: "10 mV" };
  const refused = {
    ...recorded("refusal"),
    item: "study/tube",
    label: "Gap",
    value: null,
    message: "None is defined.",
  };
  talked(page, () => [
    { ...recorded("edit"), title: "No change", step: null, stands: null, values: [same] },
    { ...refused, action: "read_item" },
    { ...refused, action: "reset_value" },
  ]);
  await eventually(() => within("[data-state]").map((each) => each.textContent)).toEqual(["Not changed"]);
  expect(first(`${COLUMN} .np-Card`).dataset.tone).toBeUndefined();
  expect(within(".np-TalkLine").map((each) => each.textContent)).toEqual([
    "Could not read the gap of study tube. None is defined.",
    "Could not change the gap of study tube. None is defined.",
  ]);
});

test("test_ver153_e_a_new_conversation_that_is_refused_says_why", async () => {
  await opened(page);
  page.answers["write/assistant/new"] = () => {
    throw { refusal: "The project is locked." };
  };
  await press("New conversation");
  await eventually(notices).toEqual(["The project is locked."]);
});

test("test_ver153_e_approve_and_decline_send_what_the_dialog_sends_and_bring_no_notice", async () => {
  await opened(page);
  const { requests } = page.answers["frame/requests"] as RequestsView;
  const { id, key } = requests[0];
  const answers = (): unknown[] =>
    page.writes.filter(({ name }) => name.endsWith("-request")).map(({ name, values }) => [name, values]);
  await press("Approve");
  await eventually(answers).toEqual([["frame/approve-request", { id, key, root: "/project" }]]);
  await eventually(() => can("Decline")).toEqual([true]);
  await press("Decline");
  await eventually(answers).toHaveLength(2);
  expect(answers()[1]).toEqual(["frame/decline-request", { id, root: "/project" }]);
  await settled(page);
  expect(notices()).toEqual([]);
});

test("test_ver153_e_without_a_budget_approve_is_held_and_the_card_leads_to_it", async () => {
  await opened(page);
  const solve = recorded("solve");
  const stands = solve.stands as Solving;
  const request = { ...(stands.request as NonNullable<Solving["request"]>), blocked: "No budget is set." };
  talked(page, () => [{ ...solve, stands: { ...stands, budget: null, request } }]);
  await eventually(() => can("Approve")).toEqual([false]);
  expect(can("Decline")).toEqual([true]);
  await press("Set budget");
  await eventually(() => page.state().dialog).toBe("requests");
});

test("test_ver153_e_the_line_of_a_comparison_leads_to_it_in_analysis_in_its_order", async () => {
  await opened(page);
  const step = (page.answers["assistant/conversation"] as Talk).entries.find(
    (each): each is Of<"step"> => each.kind === "step" && each.runs !== null,
  );
  const [first, second] = step?.runs ?? [];
  expect(first).not.toBe(second);
  const ran: unknown[] = [];
  await taking(["analysis:compare-runs"], (_, args) => {
    ran.push(args);
    throw { refusal: "It holds no run record." };
  });
  await press("Compare in Analysis");
  await eventually(() => ran).toEqual([{ first, second }]);
  // Why it cannot be shown is said, and not lost.
  await eventually(notices).toEqual(["It holds no run record."]);
});

test("test_ver153_e_of_two_reads_of_the_talk_the_earlier_one_answered_last_changes_nothing", async () => {
  await opened(page);
  const talk = structuredClone(page.answers["assistant/conversation"]) as Talk;
  const saying = (text: string): Talk => ({ ...talk, entries: [{ kind: "words", at, text }] });
  const held: ((talk: Talk) => void)[] = [];
  page.answers["assistant/conversation"] = () => new Promise<Talk>((done) => held.push(done));
  page.changed("assistant:conversation");
  await eventually(() => held.length).toBe(1);
  page.changed("assistant:conversation");
  await eventually(() => held.length).toBe(2);
  held[1](saying("The later answer"));
  await eventually(said).toContain("The later answer");
  held[0](saying("The earlier answer"));
  await settled(page);
  expect(said()).toContain("The later answer");
  expect(said()).not.toContain("The earlier answer");
});

// -- The box for words ---------------------------------------------------------------------------------------------

test("test_ver153_e_enter_sends_the_words_shift_enter_begins_a_line_and_a_refusal_keeps_them", async () => {
  await opened(page);
  await eventually(() => document.activeElement).toBe(words());
  await userEvent.keyboard("Which one?{Shift>}{Enter}{/Shift}Say why.");
  expect(sent(page)).toEqual([]);
  page.answers["write/assistant/send"] = () => {
    throw { refusal: "The message holds a structure file, so it was not sent." };
  };
  await userEvent.keyboard("{Enter}");
  await eventually(() => sent(page)).toEqual([["send", { text: "Which one?\nSay why." }]]);
  await eventually(() => within(".np-Say [role='alert']").map((each) => each.textContent)).toEqual([
    "The message holds a structure file, so it was not sent.",
  ]);
  expect(words().value).toBe("Which one?\nSay why.");
  page.answers["write/assistant/send"] = () => true;
  await userEvent.keyboard("{Enter}");
  await eventually(() => words().value).toBe("");
});

test("test_ver153_e_while_a_turn_runs_words_are_written_and_not_sent_and_stop_ends_it", async () => {
  stated(page, { running: true });
  await opened(page);
  await eventually(said).toContain("Waiting for models.example.org");
  words().focus();
  await userEvent.keyboard("Next?{Enter}");
  await settled(page);
  expect(sent(page)).toEqual([]);
  expect(words().value).toBe("Next?");
  // What was written stays as the column folds.
  await page.execute("app:toggle-assistant");
  await opened(page);
  expect(words().value).toBe("Next?");
  await press("Stop");
  await eventually(() => sent(page)).toEqual([["stop", {}]]);
});

test("test_ver153_e_a_question_offered_to_an_empty_talk_goes_into_the_box_and_is_not_sent", async () => {
  await opened(page);
  talked(page, () => [], { id: null, sent: 0 });
  await press("Which studies have no run?");
  await eventually(() => words().value).toBe("Which studies have no run?");
  await eventually(() => document.activeElement).toBe(words());
  expect(sent(page)).toEqual([]);
});

test.each([
  ["unreached", "Ask again", [["send", { text: "The question." }]]],
  ["error", "Ask again", [["send", { text: "The question." }]]],
  ["limit", "Continue", [["send", { text: "Go on." }]]],
  ["full", "New conversation", [["new", {}]]],
  ["cut", null, []],
  ["stopped", null, []],
  ["declined", null, []],
])("test_ver153_e_an_answer_that_ended_with_%s_says_so_and_gives_the_next_step", async (reason, step, sends) => {
  await opened(page);
  const text = "What the server says of it.";
  talked(page, () => [
    { kind: "words", at, text: "The question." },
    { kind: "ended", at, reason, text },
  ]);
  await eventually(said).toContain(text);
  expect(within(".np-TalkLine button").map((each) => each.textContent)).toEqual(step === null ? [] : [step]);
  if (step !== null) await pressed(`${COLUMN} .np-TalkLine button`);
  await eventually(() => sent(page)).toEqual(sends);
});

test("test_ver153_e_a_refused_key_leads_to_the_keys_box", async () => {
  await opened(page);
  talked(page, () => [{ kind: "ended", at, reason: "key", text: "models.example.org refused the key." }]);
  await press("Paste another key");
  await found(SETUP);
  await eventually(() => (document.activeElement as HTMLElement).dataset.keyBox).toBe("");
});

// -- (f) One telling of a request ----------------------------------------------------------------------------------

const notices = (): (string | null)[] => all(".np-Notice .np-NoticeText").map((each) => each.textContent);
const ASKS = "An assistant requests a run of tube-iv.";

test.each([
  ["the column folded", () => page.execute("app:toggle-assistant")],
  ["the kept conversations shown", () => press("Conversations")],
  [
    "another conversation shown",
    async () => {
      const { show } = await import("../../src/frame/assistant/held");
      show({ page: "kept", id: OLDER });
    },
  ],
])("test_ver153_f_a_request_whose_card_is_in_sight_brings_its_notice_once_with_%s", async (_, away) => {
  // The page tells of the request that it found as it opened: it is taken as one that comes now.
  const { requests, ...more } = structuredClone(page.answers["frame/requests"]) as RequestsView;
  page.answers["frame/requests"] = { ...more, requests: [] };
  page.changed("frame:requests");
  await eventually(notices).toEqual([]);
  await opened(page);
  page.answers["frame/requests"] = { ...more, requests };
  page.changed("frame:requests");
  await settled(page);
  expect(within("[data-solve]")).toHaveLength(1);
  expect(notices()).toEqual([]);
  await away();
  await eventually(notices).toEqual([ASKS]);
  page.changed("frame:requests");
  await settled(page);
  expect(notices()).toEqual([ASKS]);
});

test("test_ver153_f_a_request_of_another_assistant_brings_its_notice_at_once", async () => {
  await opened(page);
  await eventually(notices).toEqual([]);
  const view = structuredClone(page.answers["frame/requests"]) as RequestsView;
  const other = { ...view.requests[0], id: "e".repeat(16), actor: "claude-code 2.1.0", study: "tube-100mV" };
  page.answers["frame/requests"] = { ...view, requests: [...view.requests, other] };
  page.changed("frame:requests");
  await eventually(notices).toEqual(["An assistant requests a run of tube-100mV."]);
});

test("test_ver153_f_a_request_that_comes_before_its_card_brings_no_notice_while_the_turn_runs", async () => {
  await opened(page);
  const view = structuredClone(page.answers["frame/requests"]) as RequestsView;
  stated(page, { running: true });
  await eventually(() => can("Stop")).toEqual([true]);
  page.answers["frame/requests"] = {
    ...view,
    requests: [...view.requests, { ...view.requests[0], id: "f".repeat(16) }],
  };
  page.changed("frame:requests");
  await settled(page);
  expect(notices()).toEqual([]);
  // One whose card never comes is told of once the turn has ended.
  stated(page, { running: false });
  await eventually(notices).toEqual([ASKS]);
});

test("test_ver153_f_a_card_that_waits_and_is_scrolled_away_is_told_of_under_the_talk_and_reached", async () => {
  await opened(page);
  const away = (): (string | null)[] => within("[data-away]").map((each) => each.textContent);
  const solve = recorded("solve");
  const many: Entry[] = Array.from({ length: 60 }, (_, line) => ({ kind: "words", at, text: `Line ${line}` }));
  talked(page, () => [solve, ...many]);
  await eventually(away).toEqual(["Run of tube-iv needs approval.Show"]);
  expect(notices()).toEqual([]);
  await press("Show");
  await eventually(away).toEqual([]);
  expect(document.activeElement).toBe(first(`${COLUMN} [data-solve]`));
  first(`${COLUMN} .np-Talk`).scrollTop = 1e6;
  await eventually(away).toHaveLength(1);
  // One that waits for nothing any more is not told of.
  talked(page, () => [{ ...solve, stands: { ...(solve.stands as Solving), state: "queued", request: null } }, ...many]);
  await eventually(away).toEqual([]);
});

test("test_ver153_h_under_the_views_a_long_talk_adds_no_ground_under_the_page", async () => {
  onTestFinished(() => window_.viewport(1280, 800));
  await window_.viewport(700, 800);
  await opened(page);
  const talk = first(`${COLUMN} .np-Talk`);
  await eventually(() => talk.scrollHeight).toBeGreaterThan(1.5 * talk.clientHeight);
  talk.scrollTop = 0;
  // Its words for a screen reader scroll with it, and the page ends at the frame's last line.
  await eventually(() => document.documentElement.scrollHeight).toBe(
    Math.round(first(".np-Frame").getBoundingClientRect().bottom + window.scrollY),
  );
});

test("test_ver153_f_where_the_talk_cannot_be_read_its_column_says_why_and_a_request_brings_its_notice", async () => {
  const { requests, ...more } = structuredClone(page.answers["frame/requests"]) as RequestsView;
  page.answers["frame/requests"] = { ...more, requests: [] };
  page.changed("frame:requests");
  await eventually(notices).toEqual([]);
  const talk = page.answers["assistant/conversation"];
  page.answers["assistant/conversation"] = () => {
    throw { refusal: "The project is locked." };
  };
  page.answers["frame/requests"] = { ...more, requests };
  await opened(page);
  page.changed("frame:requests");
  await eventually(said).toContain("Could not load the assistant. The project is locked.");
  await eventually(notices).toEqual([ASKS]);
  page.answers["assistant/conversation"] = talk;
  await press("Try again");
  await eventually(() => within("[data-solve]").length).toBe(1);
  expect(said()).not.toContain("Could not load");
});

// -- (g) The dot ---------------------------------------------------------------------------------------------------

const toggle = (): HTMLElement => first("[data-assistant-button]");
/** What the button tells: its dot, its name and what a screen reader hears of it. */
const told = (): (string | null | undefined)[] => [
  toggle().dataset.told,
  toggle().getAttribute("aria-label"),
  first(".np-TitleEnd [role='status']").textContent,
];
const SILENT = [undefined, null, ""];
const WAITS = ["waits", "Assistant, approval needed", "The assistant needs your approval."];
const ANSWERED = ["answered", "Assistant, new answer", "The assistant has answered."];

/** The recorded conversation with nothing that waits in it. */
function answeredAll(): void {
  const view = page.answers["frame/requests"] as RequestsView;
  page.answers["frame/requests"] = { ...view, requests: [] };
  page.changed("frame:requests");
}

test("test_ver153_g_the_dot_stands_for_a_request_of_this_conversation_and_for_no_other_assistants", async () => {
  await eventually(told).toEqual(WAITS);
  // The request that waits is another assistant's.
  stated(page, { solves: [] });
  await eventually(told).toEqual(SILENT);
  stated(page, { solves: ["1".padStart(16, "0")] });
  await eventually(told).toEqual(WAITS);
  await opened(page);
  expect(told()).toEqual(SILENT);
});

test("test_ver153_g_the_dot_stands_for_a_deletion_that_waits", async () => {
  answeredAll();
  await eventually(told).toEqual(SILENT);
  stated(page, { running: true, waiting: WAITING });
  await eventually(told).toEqual(WAITS);
});

test("test_ver153_g_on_another_page_of_the_open_column_the_dot_stands_for_what_waits_and_an_answer_stays_unseen", async () => {
  answeredAll();
  await opened(page);
  await press("Conversations");
  await settled(page);
  expect(told()).toEqual(SILENT);
  stated(page, { running: true, waiting: WAITING });
  await eventually(told).toEqual(WAITS);
  await press("Back to the conversation");
  await eventually(told).toEqual(SILENT);
  // An answer that comes there is news once the column folds, until the talk has shown it.
  await press("Conversations");
  const { entries = 0 } = page.answers["assistant/state"] as { entries?: number };
  stated(page, { running: false, waiting: null, entries: entries + 1 });
  await settled(page);
  expect(told()).toEqual(SILENT);
  await page.execute("app:toggle-assistant");
  await eventually(told).toEqual(ANSWERED);
  await opened(page);
  await press("Back to the conversation");
  await page.execute("app:toggle-assistant");
  await settled(page);
  expect(told()).toEqual(SILENT);
});

test("test_ver153_g_the_dot_stands_for_an_answer_that_came_since_until_the_column_is_opened", async () => {
  answeredAll();
  // The answer that the tab found as it was opened is an old one.
  await eventually(told).toEqual(SILENT);
  const { entries = 0 } = page.answers["assistant/state"] as { entries?: number };
  stated(page, { running: true, entries: entries + 1 });
  await settled(page);
  expect(told()).toEqual(SILENT);
  stated(page, { running: false, entries: entries + 2 });
  await eventually(told).toEqual(ANSWERED);
  // No notice comes with it.
  expect(notices()).toEqual([]);
  await opened(page);
  expect(told()).toEqual(SILENT);
  await page.execute("app:toggle-assistant");
  await settled(page);
  expect(told()).toEqual(SILENT);
  // An answer that the open column showed is no news once it folds; one in another conversation is.
  stated(page, { conversation: "4".repeat(16), entries: 2 });
  await eventually(told).toEqual(ANSWERED);
});
