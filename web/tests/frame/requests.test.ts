// VER-145 (f): the dialog and the bottom panel's tab of an assistant's requests, on the recorded answers of a project
// in which three wait: the notice and the folded line's count, each request's words, the key that Approve sends, a
// refusal in its place, and the budget's two boxes.

import { beforeAll, beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { userEvent } from "vitest/browser";
import type { RequestsView, RequestView } from "../../src/frame/asked";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually, first, named, settled } from "./frame";

const DIALOG = "[role='dialog']";
const QUESTION = "[role='alertdialog']";
const PANEL = "[data-region='bottom']";
const [SWEEP, AGAIN, RUN] = [1, 2, 3].map((number) => String(number).padStart(16, "0"));
const DAY_MS = 86_400_000;

let page: OpenPage;
/** The key of the run that waits, as the server recorded it. */
let KEY: string | null;
beforeAll(async () => {
  page = await openPage("project/asked");
  KEY = asked(RUN).key;
});
beforeEach(() => page.fresh());

const given = (): RequestsView => page.answers["frame/requests"] as RequestsView;
const asked = (id: string): RequestView => given().requests.find((each) => each.id === id) as RequestView;
const at = (id: string): string => `${DIALOG} [data-request='${id}']`;
const shown = (): (string | undefined)[] => all(`${DIALOG} [data-request]`).map((each) => each.dataset.request);
const notices = (): (string | null)[] => all(".np-Notice .np-NoticeText").map((each) => each.textContent);
const approve = (id: string): Promise<HTMLButtonElement> => named(`${at(id)} button`, "Approve");
/** What the dialog says of the last answer given in it. */
const said = (): string | null => first(`${DIALOG} .np-Said`).textContent;
/** What the element of `selector` says, and what describes it. */
const described = (element: HTMLElement): string =>
  (element.getAttribute("aria-describedby") ?? "")
    .split(" ")
    .map((id) => document.getElementById(id)?.textContent ?? "")
    .join(" ");

const row = (id: string): string => `${PANEL} tr[data-request='${id}']`;
const rows = (): (string | undefined)[] => all(`${PANEL} tr[data-request]`).map((each) => each.dataset.request);
const cells = (id: string): (string | null)[] => all(`${row(id)} :is(th, td)`).map((each) => each.textContent);
/** The names of the folded line's buttons. */
const line = (): (string | null)[] => all(`${PANEL} .np-StatusLine button`).map((each) => each.textContent);

async function tabOpened(): Promise<void> {
  await page.execute("app:show-requests");
  await eventually(rows).toEqual(given().requests.map(({ id }) => id));
  await settled(page);
}

async function opened(): Promise<void> {
  await page.execute("app:requests");
  await eventually(shown).toEqual(given().requests.map(({ id }) => id));
  await settled(page);
}

/** The server's answers after `id` is answered: it waits no more. */
function gone(id: string): void {
  page.answers["frame/requests"] = { ...given(), requests: given().requests.filter((each) => each.id !== id) };
  page.changed("frame:requests");
}

async function typed(label: string, value: string, within = DIALOG): Promise<void> {
  const box = (await named(`${within} .np-Label`, label)).nextElementSibling;
  await userEvent.fill(box as HTMLInputElement, value);
}
const box = async (label: string): Promise<string> =>
  ((await named(`${DIALOG} .np-Label`, label)).nextElementSibling as HTMLInputElement).value;

test("test_ver145_f_a_notice_tells_of_a_new_request_and_its_link_opens_the_dialog", async () => {
  const [one] = given().requests;
  const only = { ...one, id: "a".repeat(16), what: "mesh-check", study: "tube-a" } as RequestView;
  page.answers["frame/requests"] = { ...given(), requests: [only] };
  page.changed("frame:requests");
  await eventually(notices).toEqual(["An assistant requests a mesh check of tube-a."]);

  // One notice stands for all: a second request takes its place.
  page.answers["frame/requests"] = { ...given(), requests: [only, { ...only, id: "b".repeat(16) }] };
  page.changed("frame:requests");
  await eventually(notices).toEqual(["2 assistant requests need your approval."]);
  await button("Answer", ".np-Notice");
  await eventually(shown).toEqual(["a".repeat(16), "b".repeat(16)]);

  page.answers["frame/requests"] = { ...given(), requests: [] };
  page.changed("frame:requests");
  await eventually(notices).toEqual([]);
  await eventually(() => first(DIALOG).textContent).toContain("No pending requests.");
});

test("test_ver145_f_a_notice_that_stays_counts_again_in_its_place_as_a_request_is_answered", async () => {
  page.changed("frame:requests");
  await eventually(notices).toEqual(["3 assistant requests need your approval."]);
  const notice = first(".np-Notice");
  await page.execute("app:show-log");
  const told = () => all(`${PANEL} .np-LogPane *`).filter((each) => /assistant/.test(each.textContent ?? "")).length;
  await eventually(told).toBeGreaterThan(0);
  const before = told();
  gone(AGAIN);
  await eventually(notices).toEqual(["2 assistant requests need your approval."]);
  gone(SWEEP);
  await eventually(notices).toEqual(["An assistant requests a run of tube-100mV."]);
  // The same notice, in the log's tab too: a new one for each answer would be told again each time.
  expect(first(".np-Notice")).toBe(notice);
  await eventually(() => first(PANEL).textContent).toContain("An assistant requests a run of tube-100mV.");
  expect(told()).toBe(before);
});

test("test_ver145_f_a_solve_that_the_budget_stopped_is_told_once_with_why", async () => {
  const why = "The run of tube-100mV was stopped, because the time of the budget is used up.";
  page.answers["frame/requests"] = { ...given(), requests: [], stopped: [{ id: RUN, said: why }] };
  page.changed("frame:requests");
  await eventually(notices).toEqual([why]);
  await button("Close the notice", ".np-Notice");
  page.changed("frame:requests");
  await settled(page);
  expect(notices()).toEqual([]);
});

test("test_ver145_f_a_notice_closed_stays_closed_until_another_request_comes", async () => {
  const [one] = given().requests;
  page.answers["frame/requests"] = { ...given(), requests: [{ ...one, id: "c".repeat(16) }] };
  page.changed("frame:requests");
  await eventually(() => notices().length).toBe(1);
  await button("Close the notice", ".np-Notice");
  await eventually(notices).toEqual([]);
  // The time that a solve spends names the topic every 2 s.
  page.changed("frame:requests");
  await settled(page);
  expect(notices()).toEqual([]);
  page.answers["frame/requests"] = { ...given(), requests: [...given().requests, { ...one, id: "d".repeat(16) }] };
  page.changed("frame:requests");
  await eventually(() => notices().length).toBe(1);
});

test("test_ver145_f_each_request_says_who_asked_when_and_what_it_builds", async () => {
  asked(SWEEP).at = new Date(Date.now() - 9 * DAY_MS - 1000).toISOString();
  Object.assign(asked(SWEEP), { time: "12 min" });
  Object.assign(asked(RUN), { time: null, actor: "the assistant in nanopnp, large-chat" });
  await opened();
  const said = (id: string): string => first(at(id)).textContent ?? "";
  expect(all(`${DIALOG} [data-request] h3`).map((each) => each.textContent)).toEqual([
    "Sweep of tube-iv",
    "Repeated run of charged-tube",
    "Run of tube-100mV",
  ]);
  for (const id of [SWEEP, AGAIN, RUN]) {
    // The page's own assistant is named with its AI model, any other program as it calls itself.
    const by = id === RUN ? "the assistant (AI model large-chat)" : asked(id).actor;
    expect(said(id)).toContain(`Requested by ${by}`);
    expect(said(id)).toContain(asked(id).forecast);
  }
  expect(said(SWEEP)).toContain("9 days ago");
  expect(first(`${at(SWEEP)} time`).title).not.toBe("");
  expect(said(SWEEP)).toContain("Estimated time: 12 min, based on earlier runs. Uses 12 solves of the budget.");
  expect(said(AGAIN)).toContain((asked(AGAIN).run as string).split("/")[2]);
  expect(said(RUN)).toContain("No time estimate available. Uses 1 solve of the budget.");
});

test("test_ver145_f_approve_sends_the_key_that_the_page_showed_and_the_request_goes", async () => {
  await opened();
  page.answers["write/frame/approve-request"] = () => {
    gone(RUN);
    return null;
  };
  await button("Approve", at(RUN));
  await eventually(shown).toEqual([SWEEP, AGAIN]);
  expect(page.writes).toEqual([
    { name: "frame/approve-request", values: { root: "/project", id: RUN, key: KEY }, files: {} },
  ]);
  // The pressed button went with its request, and the focus goes to the dialog's title.
  await eventually(() => document.activeElement?.textContent).toBe("Assistant's requests");
  // The dialog covers the notices, so it says itself that the press did something, and shows the queue.
  await eventually(said).toBe("Approved: Run of tube-100mV. Added to the queue.Show the queue");
  expect(first(`${DIALOG} .np-Said`).getAttribute("role")).toBe("status");
  expect(notices().filter((each) => each?.startsWith("Approved"))).toEqual([]);
  await button("Show the queue", DIALOG);
  await eventually(() => all(DIALOG)).toEqual([]);
  await eventually(() => first(`${PANEL} [role='tab'][aria-selected='true']`).textContent).toBe("Queue");
});

test("test_ver145_f_the_buttons_wait_until_the_list_is_read_again", async () => {
  await opened();
  let read = (): void => {};
  page.answers["write/frame/approve-request"] = () => {
    const after = { ...given(), requests: [asked(SWEEP), asked(AGAIN)] };
    page.answers["frame/requests"] = () => new Promise((done) => (read = () => done(after)));
    return null;
  };
  await button("Approve", at(RUN));
  await eventually(() => page.asked.filter((each) => each === "frame/requests").length).toBeGreaterThan(1);
  // Pressed again now, it would be refused as answered already.
  expect((await approve(RUN)).dataset.pending).toBe("true");
  read();
  await eventually(shown).toEqual([SWEEP, AGAIN]);
});

test("test_ver145_f_a_refusal_of_a_request_that_is_gone_is_said_where_it_can_be_read", async () => {
  const refusal = "This request is closed.";
  const answeredElsewhere = (id: string) => () => {
    page.answers["frame/requests"] = { ...given(), requests: given().requests.filter((each) => each.id !== id) };
    throw { refusal };
  };
  await opened();
  page.answers["write/frame/approve-request"] = answeredElsewhere(RUN);
  await button("Approve", at(RUN));
  await eventually(shown).toEqual([SWEEP, AGAIN]);
  await eventually(said).toBe(refusal);
  await eventually(() => document.activeElement?.textContent).toBe("Assistant's requests");
  await button("Close", DIALOG);
  await page.execute("app:show-requests");
  await eventually(rows).toEqual([SWEEP, AGAIN]);
  await settled(page);
  page.answers["write/frame/decline-request"] = answeredElsewhere(AGAIN);
  await button("Decline", row(AGAIN));
  await eventually(rows).toEqual([SWEEP]);
  await eventually(notices).toContain(refusal);
  await eventually(() => document.activeElement).toBe(await named(`${row(SWEEP)} button`, "Details…"));
});

test("test_ver145_f_a_request_longer_than_the_time_left_says_so_and_can_be_approved", async () => {
  const over = "That time is more than the 10 min left. The budget will stop it.";
  Object.assign(asked(RUN), { over });
  await opened();
  expect(first(at(RUN)).textContent).toContain(over);
  expect((await approve(RUN)).disabled).toBe(false);
  expect(described(await approve(RUN))).toContain(over);
  await button("Close", DIALOG);
  await tabOpened();
  expect(cells(RUN)[2]).toContain(over);
  const press = await named<HTMLButtonElement>(`${row(RUN)} button`, "Approve");
  expect([press.disabled, described(press).endsWith(over)]).toEqual([false, true]);
});

test("test_ver145_f_requests_that_cannot_be_read_say_why_and_are_read_again", async () => {
  const kept = given();
  let read = (): void => {};
  page.answers["frame/requests"] = () => new Promise((_, fail) => (read = () => fail({ refusal: "It is held." })));
  const { store } = await import("../../src/frame/store");
  store.set({ requests: null });
  void page.execute("app:requests").catch(() => undefined);
  await eventually(() => first(DIALOG).textContent).toContain("Loading requests…");
  read();
  await eventually(() => first(`${DIALOG} [role='alert']`).textContent).toBe(
    "Could not load the requests. It is held.",
  );
  page.answers["frame/requests"] = kept;
  await button("Try again", DIALOG);
  await eventually(shown).toEqual([SWEEP, AGAIN, RUN]);
  expect(all(`${DIALOG} [role='alert']`)).toEqual([]);
  await button("Close", DIALOG);
  // A list read before stays, and is not passed off as the list of now.
  await tabOpened();
  page.answers["frame/requests"] = () => {
    throw { refusal: "It is held." };
  };
  page.changed("frame:requests");
  await eventually(() => all(`${PANEL} .np-Unread`).length).toBe(1);
  expect(rows()).toEqual([SWEEP, AGAIN, RUN]);
});

test("test_ver145_f_an_older_read_that_fails_late_says_nothing_against_the_list_read_since", async () => {
  await opened();
  const kept = given();
  let fail = (): void => {};
  page.answers["frame/requests"] = () => new Promise((_, no) => (fail = () => no({ refusal: "It is held." })));
  page.asked.length = 0;
  page.changed("frame:requests");
  await eventually(() => page.asked).toContain("frame/requests");
  page.answers["frame/requests"] = { ...kept, requests: [kept.requests[2]] };
  page.changed("frame:requests");
  await eventually(shown).toEqual([RUN]);
  fail();
  await settled(page);
  expect(all(`${DIALOG} [role='alert']`)).toEqual([]);
});

test("test_ver145_f_how_long_ago_a_request_was_made_moves_on_by_itself", async () => {
  asked(RUN).at = new Date(Date.now() - 8 * 60_000 - 5000).toISOString();
  vi.useFakeTimers({ toFake: ["setInterval", "clearInterval", "Date"], now: Date.now() });
  onTestFinished(() => void vi.useRealTimers());
  await opened();
  expect(first(at(RUN)).textContent).toContain("8 minutes ago");
  vi.advanceTimersByTime(60_000);
  await eventually(() => first(at(RUN)).textContent).toContain("9 minutes ago");
});

test("test_ver145_f_a_request_that_cannot_be_approved_says_why_and_can_be_declined", async () => {
  await opened();
  expect((await approve(SWEEP)).disabled).toBe(true);
  expect(described(await approve(SWEEP))).toContain(asked(SWEEP).blocked);
  expect((await approve(RUN)).disabled).toBe(false);
  page.answers["write/frame/decline-request"] = () => {
    gone(SWEEP);
    return null;
  };
  await button("Decline", at(SWEEP));
  await eventually(shown).toEqual([AGAIN, RUN]);
  await eventually(said).toBe("Declined: Sweep of tube-iv.");
  expect(page.writes.map(({ name, values }) => [name, values])).toEqual([
    ["frame/decline-request", { root: "/project", id: SWEEP }],
  ]);
});

test("test_ver145_f_a_request_still_worked_out_is_not_approved", async () => {
  Object.assign(asked(RUN), { working: true, points: null, builds: null, reuses: null, forecast: null, key: null });
  await opened();
  expect((await approve(RUN)).disabled).toBe(true);
  expect(first(at(RUN)).textContent).toContain("Checking what this request computes…");
});

test("test_ver145_f_a_refusal_stands_at_its_request_with_the_new_forecast", async () => {
  await opened();
  page.answers["write/frame/approve-request"] = () => {
    Object.assign(asked(RUN), { key: "new", forecast: "Computes: mesh." });
    throw { refusal: "The study has changed since this page showed the request." };
  };
  await button("Approve", at(RUN));
  await eventually(() => all(`${at(RUN)} [role='alert']`).map((each) => each.textContent)).toEqual([
    "The study has changed since this page showed the request.",
  ]);
  await eventually(() => first(at(RUN)).textContent).toContain("Computes: mesh.");
  expect(all(`${at(AGAIN)} [role='alert']`)).toEqual([]);
  // The next press agrees to what stands there now.
  page.answers["write/frame/approve-request"] = null;
  await button("Approve", at(RUN));
  await eventually(() => page.writes.map(({ values }) => values.key)).toEqual([KEY, "new"]);
});

test("test_ver145_f_the_dialog_reads_again_as_a_study_or_a_model_changes", async () => {
  await opened();
  for (const topic of [
    "study:study",
    "study:run",
    "molecular:model",
    "continuum:model",
    "physics:model",
    "frame:store",
  ]) {
    page.asked.length = 0;
    page.changed(topic);
    await eventually(() => page.asked, topic).toContain("frame/requests");
    await settled(page);
  }
});

test("test_ver145_f_the_two_limits_are_set_with_no_request_waiting", async () => {
  page.answers["frame/requests"] = { budget: null, requests: [], stopped: [] };
  await page.execute("app:requests");
  await eventually(() => first(`${DIALOG} [data-budget-left]`).textContent).toBe(
    "No budget is set, so an assistant cannot start a solve.",
  );
  await settled(page);
  await typed("Time limit", "90min");
  await typed("Number of solves", "4");
  // What is typed stays as the dialog is drawn again, every 2 s while a solve runs.
  page.changed("frame:requests");
  await settled(page);
  expect([await box("Time limit"), await box("Number of solves")]).toEqual(["90min", "4"]);
  page.answers["write/frame/agent-budget"] = () => {
    const full = { spent: "0 s", spent_solves: 0, left: "1 h 30 min", left_solves: 4, solving: false };
    const budget = { time_limit: "1.5h", limit: "1 h 30 min", solves: 4, ...full };
    page.answers["frame/requests"] = { budget, requests: [], stopped: [] };
    return null;
  };
  await button("Set budget", DIALOG);
  await eventually(() => first(`${DIALOG} [data-budget-left]`).textContent).toBe(
    "Remaining budget: 1 h 30 min of 1 h 30 min, 4 of 4 solves.",
  );
  await eventually(() => box("Time limit")).toBe("1.5h");
  const left = first(`${DIALOG} [data-budget-left]`);
  expect([left.getAttribute("role"), left.getAttribute("aria-live")]).toEqual(["status", "polite"]);
  expect(first(`${DIALOG} form .np-InfoBox`).textContent).toContain("Enter a time such as 90s, 30min or 2h.");
  await button("Clear", DIALOG);
  await eventually(() => page.writes.map(({ values }) => values)).toEqual([
    { root: "/project", time_limit: "90min", solves: "4" },
    { root: "/project", time_limit: null, solves: null },
  ]);
});

test("test_ver145_f_a_budget_that_solves_run_on_is_cleared_only_after_a_question", async () => {
  const budget = (): NonNullable<RequestsView["budget"]> => given().budget as NonNullable<RequestsView["budget"]>;
  await opened();
  // The solve started after this page last read the budget, as an assistant's own server may start one.
  budget().solving = true;
  await button("Clear", DIALOG);
  await eventually(() => first(QUESTION).textContent).toContain("Stops the assistant's queued and running solves.");
  // Its line is not said aloud each time that a solve spends some of it.
  await button("Cancel", QUESTION);
  await eventually(shown).toEqual([SWEEP, AGAIN, RUN]);
  expect(first(`${DIALOG} [data-budget-left]`).getAttribute("aria-live")).toBe("off");
  expect(page.writes).toEqual([]);
  page.answers["write/frame/agent-budget"] = () => {
    page.answers["frame/requests"] = { ...given(), budget: null };
    return null;
  };
  await button("Clear", DIALOG);
  await eventually(() => first(QUESTION).textContent).toContain("Clear the budget?");
  await button("Clear", QUESTION);
  await eventually(shown).toEqual([SWEEP, AGAIN, RUN]);
  await eventually(() => first(`${DIALOG} [data-budget-left]`).textContent).toContain("No budget is set");
  expect(page.writes.map(({ values }) => values)).toEqual([{ root: "/project", time_limit: null, solves: null }]);
});

test("test_ver145_f_a_budget_not_cleared_after_the_question_says_why", async () => {
  Object.assign(given().budget as object, { solving: true });
  page.answers["write/frame/agent-budget"] = () => {
    throw { refusal: "The budget's file is held." };
  };
  await opened();
  await button("Clear", DIALOG);
  await eventually(() => first(QUESTION).textContent).toContain("Clear the budget?");
  await button("Clear", QUESTION);
  await eventually(shown).toEqual([SWEEP, AGAIN, RUN]);
  await eventually(said).toBe("The budget's file is held.");
});

test("test_ver145_f_a_limit_refused_says_why_and_stays_typed", async () => {
  await opened();
  page.answers["write/frame/agent-budget"] = () => {
    throw { refusal: "“soon” is not a time." };
  };
  await typed("Time limit", "soon");
  await button("Set budget", DIALOG);
  await eventually(() => all(`${DIALOG} form [role='alert']`).map((each) => each.textContent)).toEqual([
    "“soon” is not a time.",
  ]);
  expect(await box("Time limit")).toBe("soon");
});

test("test_ver145_f_the_folded_panels_line_counts_the_requests_and_opens_their_tab", async () => {
  await page.execute("app:show-requests");
  await button("Hide panel", PANEL);
  await eventually(line).toContain("3 requests");
  await button("3 requests", PANEL);
  await eventually(rows).toEqual([SWEEP, AGAIN, RUN]);
  await eventually(() => document.activeElement?.textContent).toBe("Requests3");
  // One is counted as one, and none is not counted.
  page.answers["frame/requests"] = { ...given(), requests: [asked(RUN)] };
  page.changed("frame:requests");
  await eventually(rows).toEqual([RUN]);
  await button("Hide panel", PANEL);
  await eventually(line).toContain("1 request");
  gone(RUN);
  await eventually(() => line().filter((each) => each?.includes("request"))).toEqual([]);
});

test("test_ver145_f_a_row_of_the_tab_says_what_when_and_how_much", async () => {
  asked(SWEEP).at = new Date(Date.now() - 9 * DAY_MS - 1000).toISOString();
  Object.assign(asked(SWEEP), { time: "12 min" });
  Object.assign(asked(AGAIN), { builds: {} });
  Object.assign(asked(RUN), { time: null });
  await tabOpened();
  expect(cells(SWEEP).slice(0, 5)).toEqual([
    "Sweep of tube-iv",
    "9 days ago",
    `case, solve, quantities and report${asked(SWEEP).blocked}`,
    "12 min",
    "12",
  ]);
  expect(cells(AGAIN).slice(2, 5)).toEqual(["nothing", "little", "1"]);
  expect(cells(RUN).slice(2, 5)).toEqual(["case, solve, quantities and report", "no estimate", "1"]);
});

test("test_ver145_f_the_tab_sends_the_key_that_it_showed_and_the_focus_stays_in_the_panel", async () => {
  await tabOpened();
  page.answers["write/frame/approve-request"] = () => {
    gone(RUN);
    return null;
  };
  await button("Approve", row(RUN));
  await eventually(rows).toEqual([SWEEP, AGAIN]);
  await eventually(notices).toContain("Approved: Run of tube-100mV. Added to the queue.");
  expect(page.writes).toEqual([
    { name: "frame/approve-request", values: { root: "/project", id: RUN, key: KEY }, files: {} },
  ]);
  // The last row went, so the focus goes to the one before it; never to its *Approve*.
  await eventually(() => document.activeElement).toBe(await named(`${row(AGAIN)} button`, "Details…"));
  page.writes.length = 0;
  page.answers["write/frame/decline-request"] = () => {
    gone(AGAIN);
    return null;
  };
  await button("Decline", row(AGAIN));
  await eventually(rows).toEqual([SWEEP]);
  expect(page.writes.map(({ name, values }) => [name, values])).toEqual([
    ["frame/decline-request", { root: "/project", id: AGAIN }],
  ]);
  await eventually(notices).toContain("Declined: Repeated run of charged-tube.");
  await eventually(() => document.activeElement).toBe(await named(`${row(SWEEP)} button`, "Details…"));
  page.answers["write/frame/decline-request"] = () => {
    gone(SWEEP);
    return null;
  };
  await button("Decline", row(SWEEP));
  await eventually(rows).toEqual([]);
  await eventually(() => document.activeElement?.getAttribute("role")).toBe("tab");
});

test("test_ver145_f_a_row_says_why_it_cannot_be_approved_and_why_it_was_refused", async () => {
  Object.assign(asked(AGAIN), { working: true, points: null, builds: null, reuses: null, forecast: null, key: null });
  await tabOpened();
  const press = (id: string) => named<HTMLButtonElement>(`${row(id)} button`, "Approve");
  expect((await press(SWEEP)).disabled).toBe(true);
  expect(described(await press(SWEEP))).toBe(`Sweep of tube-iv ${asked(SWEEP).blocked}`);
  expect((await press(AGAIN)).disabled).toBe(true);
  expect(cells(AGAIN).slice(2, 5)).toEqual(["Checking what this request computes…", "", ""]);
  page.answers["write/frame/approve-request"] = () => {
    Object.assign(asked(RUN), { key: "new", builds: { mesh: 1 } });
    throw { refusal: "The study has changed since this page showed the request." };
  };
  await button("Approve", row(RUN));
  await eventually(() => cells(RUN)[2]).toBe("meshThe study has changed since this page showed the request.");
  expect(all(`${row(RUN)} [role='alert']`)).toHaveLength(1);
  expect(all(`${row(SWEEP)} [role='alert']`)).toEqual([]);
});

test("test_ver145_f_details_opens_the_dialog_at_its_request_and_the_focus_comes_back", async () => {
  await tabOpened();
  await button("Details…", row(AGAIN));
  await eventually(shown).toEqual([SWEEP, AGAIN, RUN]);
  await eventually(() => document.activeElement).toBe(first(`${at(AGAIN)} h3`));
  await button("Close", DIALOG);
  await eventually(() => document.activeElement).toBe(await named(`${row(AGAIN)} button`, "Details…"));
  // Answered in the dialog, the row is gone with its button: the focus goes to the panel's tab.
  await button("Details…", row(AGAIN));
  page.answers["write/frame/decline-request"] = () => {
    gone(AGAIN);
    return null;
  };
  await button("Decline", at(AGAIN));
  await eventually(shown).toEqual([SWEEP, RUN]);
  await button("Close", DIALOG);
  await eventually(() => document.activeElement?.textContent).toBe("Requests2");
});

test("test_ver145_f_the_tab_reads_again_while_it_is_open_alone", async () => {
  await tabOpened();
  const topics = ["study:study", "study:run", "molecular:model", "continuum:model", "physics:model", "frame:store"];
  for (const topic of topics) {
    page.asked.length = 0;
    page.changed(topic);
    await eventually(() => page.asked, topic).toContain("frame/requests");
    await settled(page);
  }
  await button("Hide panel", PANEL);
  await settled(page);
  page.asked.length = 0;
  for (const topic of topics) page.changed(topic);
  await settled(page);
  expect(page.asked).not.toContain("frame/requests");
});

test("test_ver145_f_the_tab_sets_the_two_limits_with_no_request_waiting", async () => {
  page.answers["frame/requests"] = { budget: null, requests: [], stopped: [] };
  await page.execute("app:show-requests");
  await eventually(() => first(`${PANEL} [data-budget-left]`).textContent).toBe(
    "No budget is set, so an assistant cannot start a solve.",
  );
  expect(first(PANEL).textContent).toContain("No pending requests.");
  await settled(page);
  await typed("Time limit", "90min", PANEL);
  await typed("Number of solves", "4", PANEL);
  await button("Set budget", PANEL);
  await eventually(() => page.writes.map(({ values }) => values)).toEqual([
    { root: "/project", time_limit: "90min", solves: "4" },
  ]);
});
