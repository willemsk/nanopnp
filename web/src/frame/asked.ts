// The requests of an assistant, as the server's `frame/requests` answers them, and the notice that says one waits.

import { notices } from "../platform/notices";

/** One request that waits, with what the server worked out of it: null where nothing is known yet. */
export interface RequestView {
  id: string;
  /** When it was asked for, an ISO time with its zone. */
  at: string;
  /** The assistant's program. */
  actor: string;
  study: string;
  what: "study" | "sweep" | "mesh-check" | "rebuild";
  /** The run a rebuild solves again, by its path in the project. */
  run: string | null;
  /** How many solves it counts. */
  points: number | null;
  builds: Record<string, number> | null;
  reuses: Record<string, number> | null;
  /** The two in a sentence. */
  forecast: string | null;
  /** Its time in words, null where no earlier run says it. */
  time: string | null;
  /** What a yes holds for, which *Approve* sends back. */
  key: string | null;
  /** Why it cannot be approved now. */
  blocked: string | null;
  /** What to expect where it can be, and its time is likely to be more than the time left. */
  over: string | null;
  working: boolean;
}

/** The two limits on an assistant's solves, and what is left of each. */
export interface BudgetView {
  /** The time as the user types it, `2h`. */
  time_limit: string;
  /** The same in words, `2 h`. */
  limit: string;
  solves: number;
  spent: string;
  spent_solves: number;
  left: string;
  left_solves: number;
  /** Whether a program solves on it now, which clearing it stops. */
  solving: boolean;
}

export interface RequestsView {
  budget: BudgetView | null;
  requests: RequestView[];
  /** The approved requests whose solves the budget stopped, by id, each with that and why in words. */
  stopped: { id: string; said: string }[];
}

const KINDS: Record<RequestView["what"], string> = {
  study: "Run",
  sweep: "Sweep",
  "mesh-check": "Mesh check",
  rebuild: "Repeated run",
};

/** Who the page's own assistant is, before the name of its model, as a request records it. */
const PAGES_OWN = /^the assistant in (?:nanopnp|the workbench), /;

/** Who made a request, in words: the page's own assistant with its AI model, and any other program as it calls itself. */
export const requester = (actor: string): string =>
  PAGES_OWN.test(actor) ? `the assistant (AI model ${actor.replace(PAGES_OWN, "")})` : actor;

/** What a request asks for, as its title says it: `Sweep of tube-iv`. */
export const titleOf = ({ what, study }: Pick<RequestView, "what" | "study">): string => `${KINDS[what]} of ${study}`;

/** The user's words that let the assistant go on once a solve has ended: `The sweep of tube-iv has ended. Go on.` */
export const endedWords = (request: Pick<RequestView, "what" | "study">): string => {
  const title = titleOf(request);
  return `The ${title.charAt(0).toLowerCase()}${title.slice(1)} has ended. Go on.`;
};

const ASKED: Record<RequestView["what"], string> = {
  study: "a run",
  sweep: "a sweep",
  "mesh-check": "a mesh check",
  rebuild: "a repeated run",
};

/** The notice shown, and the requests that a notice has told of: one closed is told of no more. */
let shown: { id: number; text: string } | null = null;
let told: ReadonlySet<string> = new Set();
/** The requests whose stop is known, null before the first read: the log tells of those before it. */
let stops: ReadonlySet<string> | null = null;
notices.onWithdrawn((id) => {
  if (shown?.id === id) shown = null;
});

/**
 * Say in one notice which requests wait: again for a new one, in other words where one was answered, and no more once
 * none waits. A request of `inSight`, whose card the assistant's column shows, counts as not told of and is named by no
 * notice, so that it brings one as soon as its card is out of sight. Say of each request whose solves the budget
 * stopped since the last read that it did, and why.
 */
export function tellOf({ requests: every, stopped }: RequestsView, inSight: ReadonlySet<string> = new Set()): void {
  for (const { id, said } of stopped) {
    if (stops === null || stops.has(id)) continue;
    notices.notify("frame", said, { label: "Show the budget", command: "app:requests" });
  }
  stops = new Set(stopped.map(({ id }) => id));
  const requests = every.filter(({ id }) => !inSight.has(id));
  const fresh = requests.some(({ id }) => !told.has(id));
  told = new Set(requests.map(({ id }) => id));
  const text =
    requests.length === 1
      ? `An assistant requests ${ASKED[requests[0].what]} of ${requests[0].study}.`
      : `${requests.length} assistant requests need your approval.`;
  if (requests.length > 0 && !fresh) {
    if (shown === null || shown.text === text) return;
    shown = { id: shown.id, text };
    notices.reword(shown.id, text);
    return;
  }
  if (shown !== null) notices.withdraw(shown.id);
  if (fresh) shown = { id: notices.notify("frame", text, { label: "Answer", command: "app:requests" }, true).id, text };
}
