// What the page holds of the assistant (FR-57), read from the server's side of the plugin `assistant` into the frame's
// state, and the writes that the column sends. The page computes nothing of it and keeps no key: every word and number
// here is the server's.

import { notices } from "../../platform/notices";
import { server } from "../../platform/server";
import { state as tab } from "../../platform/state";
import { reasonOf } from "../../platform/words";
import { type BudgetView, type RequestView, tellOf } from "../asked";
import { type FrameState, folds, latest, ofLaidOut, Stale, store } from "../store";

const OWNER = "assistant";

export interface Service {
  address: string;
  format: string;
  model: string;
}

/** A deletion that waits for the user's press, with the question in words. */
export interface WaitingDeletion {
  id: string;
  title: string;
  said: string;
}

export interface AssistantState {
  root: string | null;
  service: Service | null;
  on: boolean;
  /** The complete address that a request goes to, or would go to; null where no service is set. */
  address?: string | null;
  /** The complete address that the assistant was on for until its service changed. */
  before?: string | null;
  /** Where the key for that address comes from; null for none. */
  key?: "pasted" | "variable" | null;
  running?: boolean;
  waiting?: WaitingDeletion | null;
  /** The current conversation, null where the next words begin one, and how much it shows. */
  conversation?: string | null;
  entries?: number;
  /** The ids of its requests to solve. */
  solves?: string[];
}

/** What holds a linked number. */
export interface Source {
  kind: "run" | "sweep" | "item" | "results";
  names: string[];
  path: string | null;
}

/** A piece of the assistant's text: plain, a number linked to its source, or one marked as not from the project. */
export interface Part {
  kind: "text" | "linked" | "marked";
  text: string;
  of: Source | null;
  /** Whether the project holds another value by now. */
  changed: boolean;
  /** The number with its unit, and with every figure that is stored. */
  shown?: string;
  stored?: string;
  /** What the number is, such as *Current*; null where the server cannot say. */
  name?: string | null;
}

/** How a solve stands that the assistant asked for. */
export interface Solving {
  state: "waiting" | "queued" | "running" | "declined" | "finished" | "failed" | "stopped" | "gone";
  said: string;
  request: RequestView | null;
  budget: BudgetView | null;
  run: string | null;
  sweep: string | null;
}

/** How the step of an edit stands in the project's history; null where it made none. */
export type Standing = "last" | "later" | "undone" | "gone" | null;

interface EditedValue {
  path: string;
  label: string;
  before: string | null;
  after: string | null;
}

interface OfCall {
  action: string;
  at: string;
}

export type Entry =
  | { kind: "words"; at: string; text: string }
  | { kind: "spoken"; at: string; parts: Part[] }
  | (OfCall & { kind: "step"; said: string; runs: string[] | null })
  | (OfCall & {
      kind: "edit";
      title: string;
      step: string | null;
      item: string | null;
      path: string | null;
      values: EditedValue[];
      problems: string[];
      message: string | null;
      stands: Standing;
    })
  | (OfCall & {
      kind: "deletion";
      title: string;
      step: string | null;
      items: string[];
      message: string | null;
      stands: Standing;
    })
  | (OfCall & {
      kind: "solve";
      request: string;
      study: string;
      what: RequestView["what"];
      stands: Solving | null;
    })
  | (OfCall & {
      kind: "refusal";
      message: string;
      item: string | null;
      label: string | null;
      value: string | null;
    })
  | { kind: "ended"; at: string; reason: string; text: string };

export interface Talk {
  root: string | null;
  id: string | null;
  address?: string | null;
  model?: string | null;
  /** How many requests it sent. */
  sent?: number;
  entries: Entry[];
}

export interface KeptTalk {
  id: string;
  at: string;
  /** Its first words. */
  words: string;
  model: string;
  current: boolean;
}

export interface KeptList {
  conversations: KeptTalk[];
}

/** Why the assistant's state, or its conversation, was not read when last asked for; null where it was. */
export interface Unheard {
  assistant: string | null;
  talk: string | null;
}

/** A conversation, and how much of it was shown. */
export interface Seen {
  conversation: string | null;
  entries: number;
}

/** The page that the column shows: the talk, the kept conversations, or one of these. */
export type Showing = { page: "talk" } | { page: "conversations" } | { page: "kept"; id: string };

/** The host of an address, as *Sent to* names it. */
export function hostOf(address: string | null | undefined): string {
  try {
    return new URL(address ?? "").host;
  } catch {
    return "";
  }
}

const AT = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" });
/** When something was: `30 December, 14:02`. */
export const dated = (at: string): string => AT.format(new Date(at)).replace(" at ", ", ");

const NAME_MOST = 80;
/** A conversation's first words as its name in a sentence: on one line, and cut where they are long. */
export function nameOf(words: string): string {
  const line = words.replace(/\s+/g, " ").trim();
  return line.length <= NAME_MOST ? line : `${line.slice(0, NAME_MOST - 1).trimEnd()}…`;
}

/** Keep why a read of `part` failed, for the column to say, until one succeeds. */
async function noted(part: keyof Unheard, work: Promise<void>): Promise<void> {
  const say = (why: string | null): void => {
    const { unheard } = store.get();
    if (unheard[part] !== why) store.set({ unheard: { ...unheard, [part]: why } });
  };
  try {
    await work;
    say(null);
  } catch (error) {
    say(reasonOf(error));
    throw error;
  }
}

const readState = (): Promise<void> =>
  noted(
    "assistant",
    latest<AssistantState>("state", (assistant) => store.set({ assistant }), { owner: OWNER, key: "assistant/state" }),
  );

/** Read the current conversation; its key is its own, since `page` is of the same read. */
const readTalk = (): Promise<void> =>
  noted(
    "talk",
    latest<Talk>("conversation", (talk) => store.set({ talk }), { owner: OWNER, key: "assistant/talk" }),
  );

export const readKept = (): Promise<void> =>
  latest<KeptList>("conversations", (kept) => store.set({ kept }), { owner: OWNER, key: "assistant/kept" });

/** Read a kept conversation, the one that the column shows; one that is no longer kept gives its place to the list. */
async function readPage(id: string): Promise<void> {
  const shown = (): boolean => {
    const { showing } = store.get();
    return showing.page === "kept" && showing.id === id;
  };
  try {
    await latest<Talk>("conversation", (page) => shown() && store.set({ page }), {
      owner: OWNER,
      parameters: { id },
      key: "assistant/page",
    });
  } catch (error) {
    if (shown()) store.set({ showing: { page: "conversations" }, page: null });
    throw error;
  }
}

/** Read what the open column shows again: the kept conversations only on a page that shows them. */
export async function readShown(): Promise<void> {
  const { frame, showing, assistant, kept } = store.get();
  if (folds(frame).assistant) return;
  const listed = showing.page === "kept" ? kept === null : showing.page === "conversations" || assistant?.on !== true;
  await Promise.all([
    readTalk(),
    ...(listed ? [readKept()] : []),
    ...(showing.page === "kept" ? [readPage(showing.id)] : []),
  ]);
}

/** Read again what could not be read. */
export async function readAgain(): Promise<void> {
  await Promise.all([readState(), readShown()]);
}

/** Whether the column shows the talk that goes on: the assistant is on, and none of its other pages is shown. */
const talkInSight = ({ frame, showing, assistant }: FrameState): boolean =>
  !folds(frame).assistant && showing.page === "talk" && assistant?.on === true;

/** Who the page's own assistant is, before the name of its model, in a request that it leaves. */
const OWN = "the assistant in the workbench, ";

/**
 * The requests whose cards are in sight. While a turn runs, a request of the page's own assistant counts as one from
 * the moment that the page hears of it: its card follows with the next read of the talk.
 */
function cardsInSight(): ReadonlySet<string> {
  const { talk, assistant, requests } = store.get();
  // A talk that could not be read shows no card.
  if (!talkInSight(store.get()) || talk === null) return new Set();
  const cards = talk.entries.flatMap((entry) => (entry.kind === "solve" ? [entry.request] : []));
  const coming = assistant?.running === true ? (requests?.requests ?? []) : [];
  return new Set([...cards, ...coming.filter(({ actor }) => actor.startsWith(OWN)).map(({ id }) => id)]);
}

/** Tell of the requests that wait as they change, and as a card comes in sight or goes out of it. */
function tellAsTheyMove(): void {
  let told: unknown[] = [];
  store.subscribe(() => {
    const { requests, talk, unheard } = store.get();
    // Until the open column has its talk, or has failed to read it, whose cards it holds is not known.
    if (requests === null || (talkInSight(store.get()) && talk === null && unheard.talk === null)) return;
    const inSight = cardsInSight();
    const now = [requests, [...inSight].sort().join()];
    if (now.every((each, at) => each === told[at])) return;
    told = now;
    tellOf(requests, inSight);
  });
}

/** The tab's own value that holds what of the conversation it last showed. */
const SEEN = "assistant-seen";

/**
 * Keep how much of the conversation the open column shows, which on a page other than the talk is nothing more. While
 * the assistant is off no page shows the talk, and nothing in it is news. A tab that kept nothing takes what it finds,
 * so that an old answer is not told of as a new one.
 */
export function keepSeen(): void {
  store.set({ seen: (tab.get("frame", SEEN) as Seen | undefined) ?? null });
  const keep = (): void => {
    const { assistant, seen, frame, showing } = store.get();
    if (assistant === null) return;
    if (seen !== null && (folds(frame).assistant || (assistant.on && showing.page !== "talk"))) return;
    const { conversation = null, entries = 0 } = assistant;
    if (seen !== null && seen.conversation === conversation && seen.entries === entries) return;
    const now = { conversation, entries };
    tab.set("frame", SEEN, now);
    store.set({ seen: now });
  };
  keep();
  store.subscribe(keep);
}

/**
 * What the button of the column tells of: `waits`, a deletion or a request of this conversation that waits for the
 * user's press while the talk is out of sight, also on another page of the open column; `answered`, while the column is
 * folded, an answer that it has not shown; null for neither (RUL-15.05-5).
 */
export function toldOnButton(state: FrameState): "waits" | "answered" | null {
  const { assistant, requests, seen, frame } = state;
  if (assistant === null || talkInSight(state)) return null;
  const { waiting = null, solves = [], running = false, conversation = null, entries = 0 } = assistant;
  if (waiting !== null || requests?.requests.some(({ id }) => solves.includes(id))) return "waits";
  if (!folds(frame).assistant || running || conversation === null || seen === null) return null;
  const shown = seen.conversation === conversation ? seen.entries : 0;
  return entries > shown ? "answered" : null;
}

const logged = (work: Promise<unknown>, what: string): void =>
  void work.catch((error: unknown) => console.error(`${what} was not read`, error));

/** Show a page of the column, and read it. */
export function show(showing: Showing): void {
  store.set({ showing, ...(showing.page === "kept" ? { page: null } : {}) });
  logged(readShown(), "the assistant's page");
}

/** Begin a new conversation, with the talk shown; a notice says why it was refused. */
export async function begin(): Promise<void> {
  const refused = await given("new");
  if (refused === null) store.set({ showing: { page: "talk" } });
  else if (!(refused.error instanceof Stale)) notices.notify("frame", reasonOf(refused.error));
}

/**
 * Read the assistant's state once, and again on its topic; read the conversation while the column is open. The page
 * starts all the same where the state cannot be read, and the column says why.
 */
export async function startAssistant(): Promise<void> {
  tellAsTheyMove();
  server.on(`${OWNER}:state`, () => logged(readState(), "the assistant's state"));
  for (const topic of [`${OWNER}:conversation`, "frame:history", "frame:requests"])
    server.on(topic, () => logged(readShown(), "the assistant's conversation"));
  await readState().catch((error: unknown) => console.error("the assistant's state was not read", error));
}

/** Send a write as {@link send} does, and return what refused it, null for nothing. */
async function given(name: string, values: Record<string, unknown> = {}): Promise<{ error: unknown } | null> {
  try {
    await ofLaidOut((root) => server.write(OWNER, name, { ...values, root }));
  } catch (error) {
    if (!(error instanceof Stale)) logged(readState(), "the assistant's state");
    return { error };
  }
  await readAgain().catch((error: unknown) => console.error("the assistant was not read", error));
  return null;
}

/**
 * Send a write of the assistant's for the project that this page laid out, and read the state again. A refusal is
 * returned in words, null for none; that of another project's page is told in a notice as well.
 */
export async function send(name: string, values: Record<string, unknown> = {}): Promise<string | null> {
  const refused = await given(name, values);
  return refused === null ? null : reasonOf(refused.error);
}
