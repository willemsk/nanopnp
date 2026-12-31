// What the page holds of the assistant (FR-57), read from the server's side of the plugin `assistant` into the frame's
// state, and the writes that the column sends. The page computes nothing of it and keeps no key: every word and number
// here is the server's.

import { server } from "../../platform/server";
import { reasonOf } from "../../platform/words";
import type { BudgetView, RequestView } from "../asked";
import { folds, latest, ofLaidOut, Stale, store } from "../store";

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

export interface EditedValue {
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
  current: boolean;
}

export interface KeptList {
  conversations: KeptTalk[];
}

/** The page that the column shows: the talk, the service with the kept conversations, or one of these. */
export type Showing = { page: "talk" } | { page: "service"; change?: boolean } | { page: "kept"; id: string };

/** The host of an address, as *Sent to* and *Goes to* name it. */
export function hostOf(address: string | null | undefined): string {
  try {
    return new URL(address ?? "").host;
  } catch {
    return "";
  }
}

export const readState = (): Promise<void> =>
  latest<AssistantState>("state", (assistant) => store.set({ assistant }), { owner: OWNER, key: "assistant/state" });

/** Read the current conversation; its key is its own, since `page` is of the same read. */
export const readTalk = (): Promise<void> =>
  latest<Talk>("conversation", (talk) => store.set({ talk }), { owner: OWNER, key: "assistant/talk" });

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
    if (shown()) store.set({ showing: { page: "service" }, page: null });
    throw error;
  }
}

/** Read what the open column shows again. */
export async function readShown(): Promise<void> {
  const { frame, showing } = store.get();
  if (folds(frame).assistant) return;
  await Promise.all([readTalk(), readKept(), ...(showing.page === "kept" ? [readPage(showing.id)] : [])]);
}

const logged = (work: Promise<unknown>, what: string): void =>
  void work.catch((error: unknown) => console.error(`${what} was not read`, error));

/** Show a page of the column, and read it. */
export function show(showing: Showing): void {
  store.set({ showing, ...(showing.page === "kept" ? { page: null } : {}) });
  logged(readShown(), "the assistant's page");
}

/** Read the assistant's state once, and again on its topic; read the conversation while the column is open. */
export async function startAssistant(): Promise<void> {
  server.on(`${OWNER}:state`, () => logged(readState(), "the assistant's state"));
  for (const topic of [`${OWNER}:conversation`, "frame:history", "frame:requests"])
    server.on(topic, () => logged(readShown(), "the assistant's conversation"));
  await readState();
}

/**
 * Send a write of the assistant's for the project that this page laid out, and read the state again. A refusal is
 * returned in words, null for none; that of another project's page is told in a notice as well.
 */
export async function send(name: string, values: Record<string, unknown> = {}): Promise<string | null> {
  try {
    await ofLaidOut((root) => server.write(OWNER, name, { ...values, root }));
  } catch (error) {
    if (!(error instanceof Stale)) logged(readState(), "the assistant's state");
    return reasonOf(error);
  }
  await Promise.all([readState(), readShown()]).catch((error: unknown) =>
    console.error("the assistant was not read", error),
  );
  return null;
}
