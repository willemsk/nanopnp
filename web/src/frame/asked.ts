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
  working: boolean;
}

/** The two limits on an assistant's solves, and what is left of each. */
export interface BudgetView {
  time_limit: string;
  solves: number;
  spent: string;
  spent_solves: number;
  left: string;
  left_solves: number;
}

export interface RequestsView {
  budget: BudgetView | null;
  requests: RequestView[];
}

const KINDS: Record<RequestView["what"], string> = {
  study: "Run",
  sweep: "Sweep",
  "mesh-check": "Mesh check",
  rebuild: "Repeated run",
};

/** What a request asks for, as its title says it: `Sweep of tube-iv`. */
export const titleOf = ({ what, study }: RequestView): string => `${KINDS[what]} of ${study}`;

/** The notice shown, and the requests that a notice has told of: one closed is told of no more. */
let shown: { id: number; text: string } | null = null;
let told: ReadonlySet<string> = new Set();
notices.onWithdrawn((id) => {
  if (shown?.id === id) shown = null;
});

/** Say in one notice which requests wait: again for a new one, and no more once none waits. */
export function tellOf(requests: RequestView[]): void {
  const fresh = requests.some(({ id }) => !told.has(id));
  told = new Set(requests.map(({ id }) => id));
  const text =
    requests.length === 1
      ? `An assistant asks for a solve: ${titleOf(requests[0])}.`
      : `${requests.length} requests of an assistant wait for your answer.`;
  if (shown?.text === text && !fresh) return;
  const again = requests.length > 0 && (fresh || shown !== null);
  if (shown !== null) notices.withdraw(shown.id);
  if (again) shown = { id: notices.notify("frame", text, { label: "Answer", command: "app:requests" }, true).id, text };
}
