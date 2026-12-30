// An assistant's requests, in a dialog and in a tab of the bottom panel (WB-164): each that waits, with what it builds
// as the server works it out, its *Approve* and its *Decline*, and the budget that an approved solve is taken from.
// The dialog says each request whole; the tab gives it a row, whose *Details…* opens the dialog at it.

import { useEffect, useId, useRef, useState } from "react";
import { Button, Dialog, Heading, Input, Label, TextField } from "react-aria-components";
import { notices } from "../platform/notices";
import { reasonOf } from "../platform/words";
import { type BudgetView, type RequestView, titleOf } from "./asked";
import { Info } from "./Info";
import { PendingButton } from "./PendingButton";
import { store, useFrame } from "./store";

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

const dated = (at: Date): string =>
  at.toLocaleString("en-GB", { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" });

const counted = (solves: number): string => (solves === 1 ? "1 solve" : `${solves} solves`);

/** How long a request takes, by the server's estimate. */
function timeOf({ builds, time }: RequestView): string {
  if (time === null) return "There is no estimate of the time.";
  return Object.keys(builds ?? {}).length === 0 ? "It takes little time." : `Time by earlier runs: ${time}.`;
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

/** What the user answers `request` with; `answered` hears that it was approved or declined. */
function useAnswer(request: RequestView, answered: () => void): Answer {
  const [refusal, setRefusal] = useState<string | null>(null);
  const [acting, setActing] = useState<Answering | null>(null);
  const give = (name: Answering): void => {
    if (acting !== null) return;
    setActing(name);
    setRefusal(null);
    void store
      .write(name, name === "approve-request" ? { id: request.id, key: request.key } : { id: request.id })
      .then(() => {
        if (name === "approve-request")
          notices.notify("frame", `Approved: ${titleOf(request)}. It is in the queue.`, {
            label: "Show the queue",
            command: "app:show-queue",
          });
        answered();
      })
      // The refusal may tell of a study that moved, or of a request that waits no more: the list is read again.
      .catch((error: unknown) => {
        setRefusal(reasonOf(error));
        return store.requests();
      })
      .catch((error: unknown) => console.error("the requests were not read", error))
      .finally(() => setActing(null));
  };
  const held = request.working ? "The workbench is working out what it builds." : request.blocked;
  return { refusal, acting, held, give };
}

/** *Decline* and *Approve*, described by the element `title` names, and by `why` where it cannot be approved. */
function Buttons({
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
        aria-describedby={held === null ? title : `${title} ${why}`}
        isDisabled={held !== null || request.key === null}
        isPending={acting === "approve-request"}
        onPress={() => give("approve-request")}
      >
        Approve
      </PendingButton>
    </>
  );
}

const Refusal = ({ text }: { text: string | null }) =>
  text !== null && (
    <p className="np-Refusal" role="alert">
      {text}
    </p>
  );

/** One request in the dialog, said whole; one that *Details…* opened takes the focus, which brings it into view. */
function Waiting({ request, opened, answered }: { request: RequestView; opened: boolean; answered: () => void }) {
  const id = useId();
  const answer = useAnswer(request, answered);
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
        Asked by {request.actor}, <time dateTime={request.at}>{`${ago(at)}, on ${dated(at)}`}</time>
      </p>
      {request.run !== null && <p>The stored solve of the run {request.run.split("/").pop()} was removed.</p>}
      {request.points !== null && (
        <p>
          {request.forecast} {timeOf(request)} It counts as {counted(request.points)}.
        </p>
      )}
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
  const answer = useAnswer(request, answered);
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
        <Refusal text={answer.refusal} />
      </td>
      <td>{known && shortTime(request)}</td>
      <td className="np-Num">{request.points}</td>
      <td>
        <div className="np-RowActions">
          <Button
            className="np-Button np-Quiet"
            aria-describedby={`${id}-title`}
            onPress={() => store.set({ dialog: "requests", opening: request.id })}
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
function Budget({ budget }: { budget: BudgetView | null }) {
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
          An assistant's solves stop once the time is used up. A budget that is set again has nothing spent.
        </Info>
      </div>
      <p data-budget-left>
        {budget === null
          ? "No budget is set, so no solve of an assistant starts."
          : `Left: ${budget.left} of ${budget.time_limit}, and ${budget.left_solves} of ${counted(budget.solves)}.`}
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
        <Button className="np-Button" isDisabled={budget === null || acting} onPress={() => set(null, null)}>
          Clear
        </Button>
      </div>
      <Refusal text={refusal} />
    </form>
  );
}

/** The dialog of the requests. */
export function Requests() {
  const { requests, opening } = useFrame();
  const title = useRef<HTMLHeadingElement>(null);
  const waiting = requests?.requests ?? [];
  return (
    <Dialog className="np-Dialog" aria-labelledby="np-requests-title">
      <Heading slot="title" id="np-requests-title" className="np-DialogTitle" ref={title} tabIndex={-1}>
        Requests of an assistant
      </Heading>
      {requests !== null && waiting.length === 0 && <p className="np-Muted">No request waits.</p>}
      {waiting.length > 0 && (
        <ul className="np-Requests">
          {waiting.map((request) => (
            // The request answered goes with its buttons, so the focus goes to the title.
            <Waiting
              key={request.id}
              request={request}
              opened={request.id === opening}
              answered={() => title.current?.focus()}
            />
          ))}
        </ul>
      )}
      {requests !== null && <Budget budget={requests.budget} />}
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
  // A budget set in a terminal names no topic, so it is read as the tab opens.
  useEffect(() => {
    void store.requests().catch((error: unknown) => console.error("the requests were not read", error));
  }, []);
  if (project?.root == null) return <p className="np-Empty">No project is open.</p>;
  if (requests === null) return null;
  // The row answered goes with its buttons, so the focus goes to the tab (WCAG 2.2 2.4.3).
  const answered = (): void =>
    host.current?.closest(".np-Bottom")?.querySelector<HTMLElement>('[role="tab"][aria-selected="true"]')?.focus();
  return (
    <div className="np-RequestsTab" ref={host}>
      {requests.requests.length === 0 ? (
        <p className="np-Empty">No request waits.</p>
      ) : (
        <table className="np-Table">
          <thead>
            <tr>
              <th scope="col">Request</th>
              <th scope="col">Asked</th>
              <th scope="col">Builds</th>
              <th scope="col">Time</th>
              <th scope="col">Solves</th>
              <th scope="col">
                <span className="sr-only">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {requests.requests.map((request) => (
              <WaitingRow key={request.id} request={request} answered={answered} />
            ))}
          </tbody>
        </table>
      )}
      <Budget budget={requests.budget} />
    </div>
  );
}
