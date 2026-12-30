// The dialog of an assistant's requests: each that waits, with what it builds as the server works it
// out, its *Approve* and its *Decline*, and the budget that an approved solve is taken from.

import { useId, useRef, useState } from "react";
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

/** One request, its refusal said in place; `answered` hears that it was approved or declined. */
function Waiting({ request, answered }: { request: RequestView; answered: () => void }) {
  const id = useId();
  const [refusal, setRefusal] = useState<string | null>(null);
  const [acting, setActing] = useState<"approve-request" | "decline-request" | null>(null);
  const at = new Date(request.at);
  const title = titleOf(request);
  const held = request.working ? "The workbench is working out what it builds." : request.blocked;
  const act = (name: "approve-request" | "decline-request", values: Record<string, unknown>): void => {
    if (acting !== null) return;
    setActing(name);
    setRefusal(null);
    void store
      .write(name, { id: request.id, ...values })
      .then(() => {
        if (name === "approve-request")
          notices.notify("frame", `Approved: ${title}. It is in the queue.`, {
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
  return (
    <li className="np-Request" data-request={request.id} aria-labelledby={`${id}-title`}>
      <h3 className="np-RequestTitle" id={`${id}-title`}>
        {title}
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
      {refusal && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
      <div className="np-DialogActions">
        {held !== null && (
          <p className="np-Muted np-Why" id={`${id}-why`}>
            {held}
          </p>
        )}
        <PendingButton
          className="np-Button"
          aria-describedby={`${id}-title`}
          isPending={acting === "decline-request"}
          onPress={() => act("decline-request", {})}
        >
          Decline
        </PendingButton>
        <PendingButton
          className="np-Button np-Primary"
          aria-describedby={held === null ? `${id}-title` : `${id}-title ${id}-why`}
          isDisabled={held !== null || request.key === null}
          isPending={acting === "approve-request"}
          onPress={() => act("approve-request", { key: request.key })}
        >
          Approve
        </PendingButton>
      </div>
    </li>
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
      {refusal && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
    </form>
  );
}

export function Requests() {
  const { requests } = useFrame();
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
            <Waiting key={request.id} request={request} answered={() => title.current?.focus()} />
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
