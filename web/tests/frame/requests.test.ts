// VER-145 (f): the dialog of an assistant's requests on the recorded answers of a project in which three wait: the
// notice, each request's words, the key that Approve sends, a refusal in its place, and the budget's two boxes.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { userEvent } from "vitest/browser";
import type { RequestsView, RequestView } from "../../src/frame/asked";
import { type OpenPage, openPage } from "../page";
import { all, button, eventually, first, named, settled } from "./frame";

const DIALOG = "[role='dialog']";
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
/** What the element of `selector` says, and what describes it. */
const described = (element: HTMLElement): string =>
  (element.getAttribute("aria-describedby") ?? "")
    .split(" ")
    .map((id) => document.getElementById(id)?.textContent ?? "")
    .join(" ");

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

async function typed(label: string, value: string): Promise<void> {
  const box = (await named(`${DIALOG} .np-Label`, label)).nextElementSibling;
  await userEvent.fill(box as HTMLInputElement, value);
}
const box = async (label: string): Promise<string> =>
  ((await named(`${DIALOG} .np-Label`, label)).nextElementSibling as HTMLInputElement).value;

test("test_ver145_f_a_notice_tells_of_a_new_request_and_its_link_opens_the_dialog", async () => {
  const [one] = given().requests;
  const only = { ...one, id: "a".repeat(16), what: "mesh-check", study: "tube-a" } as RequestView;
  page.answers["frame/requests"] = { ...given(), requests: [only] };
  page.changed("frame:requests");
  await eventually(notices).toEqual(["An assistant asks for a solve: Mesh check of tube-a."]);

  // One notice stands for all: a second request takes its place.
  page.answers["frame/requests"] = { ...given(), requests: [only, { ...only, id: "b".repeat(16) }] };
  page.changed("frame:requests");
  await eventually(notices).toEqual(["2 requests of an assistant wait for your answer."]);
  await button("Answer", ".np-Notice");
  await eventually(shown).toEqual(["a".repeat(16), "b".repeat(16)]);

  page.answers["frame/requests"] = { ...given(), requests: [] };
  page.changed("frame:requests");
  await eventually(notices).toEqual([]);
  await eventually(() => first(DIALOG).textContent).toContain("No request waits.");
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
  Object.assign(asked(RUN), { time: null });
  await opened();
  const said = (id: string): string => first(at(id)).textContent ?? "";
  expect(all(`${DIALOG} [data-request] h3`).map((each) => each.textContent)).toEqual([
    "Sweep of tube-iv",
    "Repeated run of charged-tube",
    "Run of tube-100mV",
  ]);
  for (const id of [SWEEP, AGAIN, RUN]) {
    expect(said(id)).toContain(`Asked by ${asked(id).actor}`);
    expect(said(id)).toContain(asked(id).forecast);
  }
  expect(said(SWEEP)).toContain("9 days ago, on ");
  expect(said(SWEEP)).toContain("Time by earlier runs: 12 min. It counts as 12 solves.");
  expect(said(AGAIN)).toContain((asked(AGAIN).run as string).split("/")[2]);
  expect(said(RUN)).toContain("There is no estimate of the time. It counts as 1 solve.");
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
  // The pressed button went with its request, and the focus stays in the dialog.
  expect(document.activeElement?.closest(DIALOG)).not.toBeNull();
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
  expect(page.writes.map(({ name, values }) => [name, values])).toEqual([
    ["frame/decline-request", { root: "/project", id: SWEEP }],
  ]);
});

test("test_ver145_f_a_request_still_worked_out_is_not_approved", async () => {
  Object.assign(asked(RUN), { working: true, points: null, builds: null, reuses: null, forecast: null, key: null });
  await opened();
  expect((await approve(RUN)).disabled).toBe(true);
  expect(first(at(RUN)).textContent).toContain("The workbench is working out what it builds.");
});

test("test_ver145_f_a_refusal_stands_at_its_request_with_the_new_forecast", async () => {
  await opened();
  page.answers["write/frame/approve-request"] = () => {
    Object.assign(asked(RUN), { key: "new", forecast: "It builds mesh." });
    throw { refusal: "The study has changed since this page showed the request." };
  };
  await button("Approve", at(RUN));
  await eventually(() => all(`${at(RUN)} [role='alert']`).map((each) => each.textContent)).toEqual([
    "The study has changed since this page showed the request.",
  ]);
  await eventually(() => first(at(RUN)).textContent).toContain("It builds mesh.");
  expect(all(`${at(AGAIN)} [role='alert']`)).toEqual([]);
  // The next press agrees to what stands there now.
  page.answers["write/frame/approve-request"] = null;
  await button("Approve", at(RUN));
  await eventually(() => page.writes.map(({ values }) => values.key)).toEqual([KEY, "new"]);
});

test("test_ver145_f_the_dialog_reads_again_as_a_study_or_a_model_changes", async () => {
  await opened();
  for (const topic of ["study:study", "molecular:model", "continuum:model", "physics:model", "frame:store"]) {
    page.asked.length = 0;
    page.changed(topic);
    await eventually(() => page.asked, topic).toContain("frame/requests");
    await settled(page);
  }
});

test("test_ver145_f_the_two_limits_are_set_with_no_request_waiting", async () => {
  page.answers["frame/requests"] = { budget: null, requests: [] };
  await page.execute("app:requests");
  await eventually(() => first(`${DIALOG} [data-budget-left]`).textContent).toBe(
    "No budget is set, so no solve of an assistant starts.",
  );
  await settled(page);
  await typed("Time limit", "90min");
  await typed("Number of solves", "4");
  // What is typed stays as the dialog is drawn again, every 2 s while a solve runs.
  page.changed("frame:requests");
  await settled(page);
  expect([await box("Time limit"), await box("Number of solves")]).toEqual(["90min", "4"]);
  page.answers["write/frame/agent-budget"] = () => {
    const set = { time_limit: "1.5h", solves: 4, spent: "0 s", spent_solves: 0, left: "1 h 30 min", left_solves: 4 };
    page.answers["frame/requests"] = { budget: set, requests: [] };
    return null;
  };
  await button("Set budget", DIALOG);
  await eventually(() => first(`${DIALOG} [data-budget-left]`).textContent).toBe(
    "Left: 1 h 30 min of 1.5h, and 4 of 4 solves.",
  );
  await eventually(() => box("Time limit")).toBe("1.5h");
  await button("Clear", DIALOG);
  await eventually(() => page.writes.map(({ values }) => values)).toEqual([
    { root: "/project", time_limit: "90min", solves: "4" },
    { root: "/project", time_limit: null, solves: null },
  ]);
});

test("test_ver145_f_a_limit_refused_says_why_and_stays_typed", async () => {
  await opened();
  page.answers["write/frame/agent-budget"] = () => {
    throw { refusal: "'soon' is not a time." };
  };
  await typed("Time limit", "soon");
  await button("Set budget", DIALOG);
  await eventually(() => all(`${DIALOG} form [role='alert']`).map((each) => each.textContent)).toEqual([
    "'soon' is not a time.",
  ]);
  expect(await box("Time limit")).toBe("soon");
});
