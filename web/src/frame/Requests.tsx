// An assistant's requests, in a dialog and in a tab of the bottom panel (WB-164): each that waits, with what it builds
// as the server works it out, its *Approve* and its *Decline*, and the budget that an approved solve is taken from.
// The dialog says each request whole; the tab gives it a row, whose *Details…* opens the dialog at it.

import { useEffect, useId, useRef, useState } from "react";
import { Button, Dialog, Heading, Input, Label, TextField } from "react-aria-components";
import { commands } from "../platform/commands";
import { notices } from "../platform/notices";
import { reasonOf } from "../platform/words";
import { type BudgetView, type RequestView, requester, titleOf } from "./asked";
import { Info } from "./Info";
import { PendingButton } from "./PendingButton";
import { type Said, Stale, store, useFrame } from "./store";

const AGO = new Intl.RelativeTimeFormat("en", { numeric: "always" });
const SPANS = [
  ["day", 86_400],
  ["hour", 3600],
  ["minute", 60],
] as const;

/** How long ago `at` was, in words: `9 days ago`. */
function ago(at: Date): string {
  const seconds = (Date.now() - at.getTime()) / 1000;
  const span = SPANS.find(([, size]) => seconds >= size);
  return span === undefined ? "just now" : AGO.format(-Math.floor(seconds / span[1]), span[0]);
}

/** Draw what calls it again each minute, so that how long ago a request was made stays true. */
function useMinutes(): void {
  const [, tick] = useState(0);
  useEffect(() => {
    const timer = window.setInterval(() => tick((minutes) => minutes + 1), 60_000);
    return () => window.clearInterval(timer);
  }, []);
}

const dated = (at: Date): string =>
  at.toLocaleString("en-GB", { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" });

const counted = (solves: number): string => (solves === 1 ? "1 solve" : `${solves} solves`);

/** What a request takes from the budget, in a sentence. */
export const usesOf = (points: number): string => `Uses ${counted(points)} of the budget.`;

/** How long a request takes, by the server's estimate. */
export function timeOf({ builds, time }: RequestView): string {
  if (time === null) return "No time estimate available.";
  return Object.keys(builds ?? {}).length === 0
    ? "Takes only a moment."
    : `Estimated time: ${time}, based on earlier runs.`;
}

/**
 * Where a request is answered: the dialog says what came of it in a line of its own and the tab in a notice. The card in
 * the assistant's talk says nothing of an answer that was taken, because the card itself changes.
 */
type Place = "dialog" | "tab" | "card";

/** Say what came of an answer given in `place`; the open dialog covers the notices. */
function say(place: Place, said: Said): void {
  if (place === "card") return;
  if (place === "dialog" && store.get().dialog === "requests") store.set({ said });
  else notices.notify("frame", said.text, said.link);
}

type Answering = "approve-request" | "decline-request";

interface Answer {
  /** Why the last answer was refused. */
  refusal: string | null;
  /** The answer that is on its way. */
  acting: Answering | null;
  /** Why it cannot be approved now. */
  held: string | null;
  give: (name: Answering) => void;
}

/** What the user answers `request` with in `place`; `answered` hears that it waits no more, once its item is gone. */
export function useAnswer(request: RequestView, place: Place, answered: () => void): Answer {
  const [refusal, setRefusal] = useState<string | null>(null);
  const [acting, setActing] = useState<Answering | null>(null);
  const give = (name: Answering): void => {
    if (acting !== null) return;
    setActing(name);
    setRefusal(null);
    store.set({ said: null });
    const approves = name === "approve-request";
    const work = async (): Promise<void> => {
      const refused = await store
        .write(name, approves ? { id: request.id, key: request.key } : { id: request.id })
        .then(
          () => null,
          (error: unknown) => ({ error }),
        );
      // The buttons wait for the list as it now is. A refusal may tell of a study that moved, whose new forecast then
      // stands beside it, or of a request that waits no more.
      const read = await store.requests().then(
        () => true,
        () => false,
      );
      const waits = !read || store.get().requests?.requests.some(({ id }) => id === request.id);
      if (refused === null) {
        say(
          place,
          approves
            ? {
                text: `Approved: ${titleOf(request)}. Added to the queue.`,
                link: { label: "Show the queue", command: "app:show-queue" },
              }
            : { text: `Declined: ${titleOf(request)}.` },
        );
        answered();
      } else if (waits) {
        setRefusal(reasonOf(refused.error));
      } else {
        // Its item is gone with the place where a refusal stands; a stale page's own notice says why already.
        if (!(refused.error instanceof Stale)) say(place, { text: reasonOf(refused.error), refused: true });
        answered();
      }
    };
    void work().finally(() => setActing(null));
  };
  const held = request.working ? "Checking what this request computes…" : request.blocked;
  return { refusal, acting, held, give };
}

/** What remains of the budget, in a sentence. */
export const leftOf = ({ left, limit, left_solves, solves }: BudgetView): string =>
  `Remaining budget: ${left} of ${limit}, ${left_solves} of ${counted(solves)}.`;

/** *Decline* and *Approve*, described by the element `title` names, and by `why` where it cannot be approved. */
export function Buttons({
  request,
  answer,
  title,
  why,
}: {
  request: RequestView;
  answer: Answer;
  title: string;
  why: string;
}) {
  const { acting, held, give } = answer;
  const noted = held !== null || request.over !== null;
  return (
    <>
      <PendingButton
        className="np-Button"
        aria-describedby={title}
        isPending={acting === "decline-request"}
        onPress={() => give("decline-request")}
      >
        Decline
      </PendingButton>
      <PendingButton
        className="np-Button np-Primary"
        aria-describedby={noted ? `${title} ${why}` : title}
        isDisabled={held !== null || request.key === null}
        isPending={acting === "approve-request"}
        onPress={() => give("approve-request")}
      >
        Approve
      </PendingButton>
    </>
  );
}

export const Refusal = ({ text }: { text: string | null }) =>
  text !== null && (
    <p className="np-Refusal" role="alert">
      {text}
    </p>
  );

/** That a solve is likely to take longer than the time left. */
export const Over = ({ text, id }: { text: string; id: string }) => (
  <p className="np-Over" id={id}>
    <span aria-hidden="true">▲</span> {text}
  </p>
);

/** The requests on their way, or why they were not read, with a way to read them again; `back` takes the focus then. */
function Unread({ back }: { back: () => void }) {
  const { requests, unread } = useFrame();
  const [acting, setActing] = useState(false);
  if (unread === null) return requests === null && <p className="np-Muted">Loading requests…</p>;
  const again = (): void => {
    if (acting) return;
    setActing(true);
    // A read that fails again leaves its reason here.
    void store
      .requests()
      .then(back, () => undefined)
      .finally(() => setActing(false));
  };
  return (
    <div className="np-Unread">
      <p className="np-Refusal" role="alert">
        Could not load the requests. {unread}
      </p>
      <PendingButton className="np-Button" isPending={acting} onPress={again}>
        Try again
      </PendingButton>
    </div>
  );
}

/** One request in the dialog, said whole; one that *Details…* opened takes the focus, which brings it into view. */
function Waiting({ request, opened, answered }: { request: RequestView; opened: boolean; answered: () => void }) {
  const id = useId();
  const answer = useAnswer(request, "dialog", answered);
  const title = useRef<HTMLHeadingElement>(null);
  // biome-ignore lint/correctness/useExhaustiveDependencies: as the dialog opens alone
  useEffect(() => {
    if (opened) title.current?.focus();
  }, []);
  const at = new Date(request.at);
  return (
    <li className="np-Request" data-request={request.id} aria-labelledby={`${id}-title`}>
      <h3 className="np-RequestTitle" id={`${id}-title`} ref={title} tabIndex={-1}>
        {titleOf(request)}
      </h3>
      <p className="np-Muted">
        Requested by {requester(request.actor)},{" "}
        <time dateTime={request.at} title={dated(at)}>
          {ago(at)}
        </time>
      </p>
      {request.run !== null && <p>The stored solve of the run {request.run.split("/").pop()} was deleted.</p>}
      {request.points !== null && (
        <p>
          {request.forecast} {timeOf(request)} {usesOf(request.points)}
        </p>
      )}
      {answer.held === null && request.over !== null && <Over text={request.over} id={`${id}-why`} />}
      <Refusal text={answer.refusal} />
      <div className="np-DialogActions">
        {answer.held !== null && (
          <p className="np-Muted np-Why" id={`${id}-why`}>
            {answer.held}
          </p>
        )}
        <Buttons request={request} answer={answer} title={`${id}-title`} why={`${id}-why`} />
      </div>
    </li>
  );
}

const LISTED = new Intl.ListFormat("en-GB");

/** The stages that a request builds, by name. */
const builtBy = ({ builds }: RequestView): string => {
  const stages = Object.keys(builds ?? {});
  return stages.length === 0 ? "nothing" : LISTED.format(stages);
};

/** A request's time in a word or two, as its row says it. */
const shortTime = ({ builds, time }: RequestView): string => {
  if (time === null) return "no estimate";
  return Object.keys(builds ?? {}).length === 0 ? "little" : time;
};

/** One request as a row of the tab, with why it cannot be approved, or was not, under what it builds. */
function WaitingRow({ request, answered }: { request: RequestView; answered: () => void }) {
  const id = useId();
  const answer = useAnswer(request, "tab", answered);
  const at = new Date(request.at);
  const title = titleOf(request);
  const known = request.points !== null;
  return (
    <tr data-request={request.id}>
      <th scope="row" id={`${id}-title`}>
        {/* A long name stands on one line, whole in its tooltip (WB-84). */}
        <span className="np-Name" title={title}>
          {title}
        </span>
      </th>
      <td>
        <time dateTime={request.at} title={dated(at)}>
          {ago(at)}
        </time>
      </td>
      <td>
        {known && builtBy(request)}
        {answer.held !== null && (
          <p className="np-Muted" id={`${id}-why`}>
            {answer.held}
          </p>
        )}
        {answer.held === null && request.over !== null && <Over text={request.over} id={`${id}-why`} />}
        <Refusal text={answer.refusal} />
      </td>
      <td className="np-Took">{known && shortTime(request)}</td>
      <td className="np-Num">{request.points}</td>
      <td>
        <div className="np-RowActions">
          <Button
            className="np-Button np-Quiet"
            data-details
            aria-describedby={`${id}-title`}
            onPress={() => store.set({ dialog: "requests", opening: request.id, said: null })}
          >
            Details…
          </Button>
          <Buttons request={request} answer={answer} title={`${id}-title`} why={`${id}-why`} />
        </div>
      </td>
    </tr>
  );
}

/** The budget's two limits, set together or cleared: what is typed stays while the rest is read again. */
function Budget({ budget, place }: { budget: BudgetView | null; place: Place }) {
  const id = useId();
  const [typed, setTyped] = useState<{ time?: string; solves?: string }>({});
  const [refusal, setRefusal] = useState<string | null>(null);
  const [acting, setActing] = useState(false);
  const time = typed.time ?? budget?.time_limit ?? "";
  const solves = typed.solves ?? (budget === null ? "" : String(budget.solves));
  const set = (time_limit: string | null, count: string | null): void => {
    if (acting) return;
    setActing(true);
    setRefusal(null);
    void store
      .write("agent-budget", { time_limit, solves: count })
      .then(() => store.requests())
      .then(() => setTyped({}))
      .catch((error: unknown) => setRefusal(reasonOf(error)))
      .finally(() => setActing(false));
  };
  /** The question before a budget is cleared takes the dialog's place, which opens again after it. */
  const back = (): void => {
    if (place === "dialog") store.set({ dialog: "requests", opening: "" });
  };
  /** Clear the budget once the user said yes to it. */
  const cleared = async (): Promise<void> => {
    back();
    try {
      await store.write("agent-budget", { time_limit: null, solves: null });
    } catch (error) {
      if (!(error instanceof Stale)) say(place, { text: reasonOf(error), refused: true });
    }
    await store.requests().catch(() => undefined);
  };
  const clear = async (): Promise<void> => {
    if (acting) return;
    setActing(true);
    setRefusal(null);
    // What this page knows may be from before a solve started, or a budget cleared in a terminal. A read that fails
    // says so above, and clears nothing.
    const read = await store.requests().then(
      () => true,
      () => false,
    );
    setActing(false);
    const now = store.get().requests?.budget;
    if (!read || now == null) return;
    if (now.solving)
      store.askFirst({
        title: "Clear the budget?",
        text: "Stops the assistant's queued and running solves.",
        action: "Clear",
        run: cleared,
        cancel: back,
      });
    else set(null, null);
  };
  return (
    <form
      className="np-Budget"
      aria-labelledby={`${id}-title`}
      onSubmit={(event) => {
        event.preventDefault();
        set(time, solves);
      }}
    >
      <div className="np-LabelLine">
        <h3 className="np-RequestTitle" id={`${id}-title`}>
          Budget
        </h3>
        <Info name="Budget" id={`${id}-about`}>
          An assistant's solves stop when the time runs out. A new budget starts with nothing spent. Enter a time such
          as 90s, 30min or 2h.
        </Info>
      </div>
      {/* Said as the user changes it, and not as a solve spends it, every 2 s. */}
      <p data-budget-left role="status" aria-live={budget?.solving ? "off" : "polite"}>
        {budget === null ? "No budget is set, so an assistant cannot start a solve." : leftOf(budget)}
      </p>
      <div className="np-BudgetRow">
        <TextField value={time} onChange={(value) => setTyped({ ...typed, time: value })} className="np-Text">
          <Label className="np-Label">Time limit</Label>
          <Input className="np-Input" placeholder="90s, 30min or 2h" />
        </TextField>
        <TextField value={solves} onChange={(value) => setTyped({ ...typed, solves: value })} className="np-Text">
          <Label className="np-Label">Number of solves</Label>
          <Input className="np-Input np-Num" inputMode="numeric" placeholder="10" />
        </TextField>
        <PendingButton type="submit" className="np-Button" isPending={acting}>
          Set budget
        </PendingButton>
        <Button className="np-Button" isDisabled={budget === null || acting} onPress={() => void clear()}>
          Clear
        </Button>
      </div>
      <Refusal text={refusal} />
    </form>
  );
}

/** What the dialog's line leads to, which the dialog would cover. */
const SaidLink = ({ link }: { link: NonNullable<Said["link"]> }) => (
  <Button
    className="np-Link"
    onPress={() => {
      store.set({ dialog: null });
      void commands.execute(link.command).catch((error: unknown) => console.warn(error));
    }}
  >
    {link.label}
  </Button>
);

/** The dialog of the requests. */
export function Requests() {
  const { requests, opening, said } = useFrame();
  useMinutes();
  const title = useRef<HTMLHeadingElement>(null);
  const toTitle = (): void => title.current?.focus();
  const waiting = requests?.requests ?? [];
  return (
    <Dialog className="np-Dialog" aria-labelledby="np-requests-title">
      <Heading slot="title" id="np-requests-title" className="np-DialogTitle" ref={title} tabIndex={-1}>
        Assistant's requests
      </Heading>
      <div className="np-Said" role="status">
        {said !== null && (
          <p className={said.refused ? "np-Refusal" : undefined}>
            {said.text}
            {said.link && <SaidLink link={said.link} />}
          </p>
        )}
      </div>
      <Unread back={toTitle} />
      {requests !== null && waiting.length === 0 && <p className="np-Muted">No pending requests.</p>}
      {waiting.length > 0 && (
        <ul className="np-Requests">
          {waiting.map((request) => (
            // The request answered goes with its buttons, so the focus goes to the title.
            <Waiting key={request.id} request={request} opened={request.id === opening} answered={toTitle} />
          ))}
        </ul>
      )}
      {requests !== null && <Budget budget={requests.budget} place="dialog" />}
      <div className="np-DialogActions">
        <Button className="np-Button" onPress={() => store.set({ dialog: null })}>
          Close
        </Button>
      </div>
    </Dialog>
  );
}

/** The bottom panel's tab of the requests: a row for each, and the budget beside them. */
export function RequestsTab() {
  const { project, requests } = useFrame();
  const host = useRef<HTMLDivElement>(null);
  useMinutes();
  // A budget set in a terminal names no topic, so it is read as the tab opens.
  useEffect(() => {
    void store.requests().catch((error: unknown) => console.error("the requests were not read", error));
  }, []);
  if (project?.root == null) return <p className="np-Empty">No project is open.</p>;
  const toTab = (): void =>
    host.current?.closest(".np-Bottom")?.querySelector<HTMLElement>('[role="tab"][aria-selected="true"]')?.focus();
  if (requests === null)
    return (
      <div className="np-RequestsNone" ref={host}>
        <Unread back={toTab} />
      </div>
    );
  // The row answered goes with its buttons, so the focus goes to the next one's *Details…*, or to the last one's, and
  // to the tab where none is left (WCAG 2.2 2.4.3).
  const answered = (at: number): void => {
    const others = [...requests.requests.slice(at + 1), ...requests.requests.slice(0, at).reverse()];
    const next = others
      .map(({ id }) => host.current?.querySelector<HTMLElement>(`tr[data-request="${CSS.escape(id)}"] [data-details]`))
      .find((each) => each != null);
    if (next) next.focus();
    else toTab();
  };
  return (
    <div className="np-RequestsTab" ref={host}>
      <div>
        <Unread back={toTab} />
        {requests.requests.length === 0 ? (
          <p className="np-Empty">No pending requests.</p>
        ) : (
          <table className="np-Table">
            <thead>
              <tr>
                <th scope="col">Request</th>
                <th scope="col">Requested</th>
                <th scope="col">Computes</th>
                <th scope="col">Time</th>
                <th scope="col" className="np-Num">
                  Solves
                </th>
                <th scope="col">
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {requests.requests.map((request, at) => (
                <WaitingRow key={request.id} request={request} answered={() => answered(at)} />
              ))}
            </tbody>
          </table>
        )}
      </div>
      <Budget budget={requests.budget} place="tab" />
    </div>
  );
}
