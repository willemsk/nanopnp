// What the assistant did and what waits for the user's press, each a card or a line of the talk (FR-57). An edit is done
// already and has its *Undo*; a deletion and a solve wait. Every word that says how something stands is the server's.

import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { Button } from "react-aria-components";
import { endedWords, titleOf } from "../asked";
import { Icon } from "../icons";
import { Value } from "../Math";
import { PendingButton } from "../PendingButton";
import { Buttons, leftOf, Over, Refusal, timeOf, useAnswer, usesOf } from "../Requests";
import { store, useFrame } from "../store";
import { begin, type Entry, type Solving, send, type WaitingDeletion } from "./held";
import { setUp } from "./open";
import { go, showSweep } from "./Said";

type Of<K extends Entry["kind"]> = Extract<Entry, { kind: K }>;

/** Run one write at a time, and hold why the last was refused. */
function useWrite(): { refusal: string | null; acting: boolean; run: (work: () => Promise<string | null>) => void } {
  const [refusal, setRefusal] = useState<string | null>(null);
  const [acting, setActing] = useState(false);
  const run = (work: () => Promise<string | null>): void => {
    if (acting) return;
    setActing(true);
    setRefusal(null);
    void work()
      .then(setRefusal)
      .finally(() => setActing(false));
  };
  return { refusal, acting, run };
}

type Tone = "ok" | "warn" | "err" | "waits";

/** A card: its icon, its title and how it stands, then what `children` say of it. */
function Card({
  icon,
  title,
  id,
  stands,
  tone,
  mark,
  children,
  ...data
}: {
  icon: string;
  title: string;
  id: string;
  stands: string;
  tone?: Tone;
  mark?: string;
  children?: ReactNode;
} & Record<`data-${string}`, string | undefined>) {
  return (
    <section className="np-Card" aria-labelledby={id} tabIndex={-1} data-tone={tone} {...data}>
      <div className="np-CardTop">
        <Icon name={icon} size={14} />
        <h3 id={id} title={title}>
          {title}
        </h3>
        <span className="np-CardState" data-state="">
          {mark !== undefined && <Icon name={mark} size={12} />}
          {stands}
        </span>
      </div>
      {children}
    </section>
  );
}

/** A line of the talk that no card stands for. */
const Line = ({ icon, tone, id, children }: { icon: string; tone?: Tone; id?: string; children: ReactNode }) => (
  <p className="np-TalkLine" data-tone={tone} id={id}>
    <Icon name={icon} size={14} />
    <span>{children}</span>
  </p>
);

/** What was done, and for a comparison the button that adds it to the results of Analysis (RUL-15.05-4). */
export function StepLine({ entry: { said, runs } }: { entry: Of<"step"> }) {
  const id = useId();
  const line = (
    <Line icon="copied" tone="ok" id={id}>
      {said}
    </Line>
  );
  if (runs === null) return line;
  return (
    <div className="np-TalkStep">
      {line}
      <Button
        className="np-Button"
        aria-describedby={id}
        onPress={() => go("analysis:compare-runs", { first: runs[0], second: runs[1] })}
      >
        Compare in Analysis
      </Button>
    </div>
  );
}

/** An item in words: `study tube-iv`, `continuum model tube`. */
const itemWords = (item: string): string => item.replace(/^study\//, "study ").replace(/^(\w+)\//, "$1 model ");

/** A label inside a sentence: `the model`, and `the pH` as it is. */
const inSentence = (label: string): string =>
  /^.[A-Z]/.test(label) ? label : `${label.charAt(0).toLowerCase()}${label.slice(1)}`;

/** A call that was refused or failed, with what it would have read, or the value that it would have set. */
export function RefusalLine({ entry: { action, label, item, value, message } }: { entry: Of<"refusal"> }) {
  const what = label !== null && item !== null ? `the ${inSentence(label)} of ${itemWords(item)}` : null;
  // "Model is npp" after "Could not set the model to npp" read as though the value was set after all. The message puts
  // a value that is empty or has a space between quotation marks.
  const named = [value, `“${value}”`].find(
    (each) =>
      what !== null && value !== null && [", ", ". "].some((end) => message.startsWith(`${label} is ${each}${end}`)),
  );
  return (
    <Line icon="close" tone="err">
      {what !== null &&
        (value !== null
          ? `Could not set ${what} to ${named ?? `${value}. `}`
          : `Could not ${action.startsWith("read_") ? "read" : "change"} ${what}. `)}
      {named === undefined ? message : message.slice(`${label} is ${named}`.length)}
    </Line>
  );
}

/** Why a step cannot be undone now: a later one is named as the menu Edit names it, for it may have no card. */
function whyHeld({ kind, stands }: Of<"edit"> | Of<"deletion">, next: string | null): string | undefined {
  if (stands === "later")
    return next === null ? "Undo the later change first." : `Undo “${next.replace(/^Assistant: /, "")}” first.`;
  if (stands !== "gone") return undefined;
  return kind === "edit"
    ? "Undo is no longer available. Change the value back by hand."
    : "Undo is no longer available.";
}

/** *Undo* of the step that a card shows, held but for the last one, among `beside`, and under them why it is held. */
function Actions({
  entry,
  title,
  values,
  beside,
}: {
  entry: Of<"edit"> | Of<"deletion">;
  title: string;
  values?: ReactNode;
  beside?: ReactNode;
}) {
  const id = useId();
  const { history } = useFrame();
  const { refusal, acting, run } = useWrite();
  // What is undone has nothing to show or to undo.
  const buttons = entry.stands !== "undone" && (Boolean(beside) || entry.step !== null);
  const why = entry.step === null ? undefined : whyHeld(entry, history.undo);
  return (
    <>
      {(values || buttons) && (
        <div className="np-CardLow">
          {values}
          {buttons && (
            <div className="np-CardActions">
              {beside}
              {entry.step !== null && (
                <PendingButton
                  className="np-Button"
                  aria-describedby={why === undefined ? title : `${title} ${id}`}
                  isDisabled={entry.stands !== "last"}
                  isPending={acting}
                  onPress={() => run(() => send("undo", { step: entry.step }))}
                >
                  <Icon name="undo" size={12} />
                  Undo
                </PendingButton>
              )}
            </div>
          )}
        </div>
      )}
      {why !== undefined && (
        <p className="np-Muted np-CardWhy" id={id}>
          {why}
        </p>
      )}
      <Refusal text={refusal} />
    </>
  );
}

const KIND_ICONS = ["molecular", "continuum", "physics", "study"];
const iconOf = (item: string | null): string => {
  const [kind] = (item ?? "").split("/");
  return KIND_ICONS.includes(kind) ? kind : "definition";
};

/** An edit, which is done: each value before and after it, its problems, and its undo; or one that changed nothing. */
export function EditCard({ entry }: { entry: Of<"edit"> }) {
  const id = useId();
  const { values, problems, item, stands } = entry;
  const path = entry.path ?? (values.length > 0 ? values[0].path : null);
  const undone = stands === "undone";
  const wrong = !undone && problems.length > 0;
  const changed = entry.step !== null;
  return (
    <Card
      icon={iconOf(item)}
      title={entry.title}
      id={id}
      stands={
        undone
          ? "Undone"
          : wrong
            ? problems.length === 1
              ? "1 problem"
              : `${problems.length} problems`
            : changed
              ? "Changed"
              : "Not changed"
      }
      tone={undone ? undefined : wrong ? "warn" : changed ? "ok" : undefined}
      mark={undone ? undefined : wrong ? "warning" : changed ? "copied" : undefined}
      data-edit={entry.step ?? ""}
      data-stands={stands ?? undefined}
    >
      <Actions
        entry={entry}
        title={id}
        values={
          values.length > 0 && (
            <dl className="np-CardValues">
              {values.map((value) => (
                <div key={value.path}>
                  <dt className={values.length === 1 ? "sr-only" : undefined}>{value.label}</dt>
                  <dd>
                    <span className="np-Muted">
                      <Value text={value.before ?? "not set"} />
                    </span>{" "}
                    <span aria-hidden="true">→</span>
                    <span className="sr-only"> is now </span> <Value text={value.after ?? "not set"} />
                  </dd>
                </div>
              ))}
            </dl>
          )
        }
        beside={
          item !== null && (
            <Button
              className="np-Button"
              aria-describedby={id}
              onPress={() => (path === null ? go("app:show-item", { item }) : go("app:show-field", { item, path }))}
            >
              {path === null ? "Show" : "Show value"}
            </Button>
          )
        }
      />
      {!undone &&
        problems.map((problem) => (
          <p className="np-CardProblem" key={problem}>
            <Icon name="warning" size={14} />
            <span>{unbroken(problem)}</span>
          </p>
        ))}
      {entry.message !== null && <Refusal text={entry.message} />}
    </Card>
  );
}

/** A deletion that the user said yes to. */
export function DeletedCard({ entry }: { entry: Of<"deletion"> }) {
  const id = useId();
  const undone = entry.stands === "undone";
  return (
    <Card
      icon="delete"
      title={entry.title}
      id={id}
      stands={undone ? "Undone" : "Deleted"}
      data-edit={entry.step ?? ""}
      data-stands={entry.stands ?? undefined}
    >
      {entry.message !== null && <Refusal text={entry.message} />}
      {!undone && entry.step !== null && <Actions entry={entry} title={id} />}
    </Card>
  );
}

/** A deletion that waits, and holds the answer until the user has pressed. */
export function DeletionCard({ waiting }: { waiting: WaitingDeletion }) {
  const id = useId();
  const { refusal, acting, run } = useWrite();
  const [yes, setYes] = useState(false);
  const answer = (given: boolean): void => {
    setYes(given);
    run(() => send("answer", { id: waiting.id, yes: given }));
  };
  return (
    <Card icon="delete" title={waiting.title} id={id} stands="Needs approval" tone="waits" data-deletion={waiting.id}>
      <p id={`${id}-said`}>{waiting.said}</p>
      <Refusal text={refusal} />
      <div className="np-CardActions">
        <PendingButton
          className="np-Button"
          aria-describedby={id}
          isPending={acting && !yes}
          isDisabled={acting && yes}
          onPress={() => answer(false)}
        >
          Keep
        </PendingButton>
        <PendingButton
          className="np-Button np-Danger"
          aria-describedby={`${id} ${id}-said`}
          isPending={acting && yes}
          isDisabled={acting && !yes}
          onPress={() => answer(true)}
        >
          Delete
        </PendingButton>
      </div>
    </Card>
  );
}

const STATES: Record<Solving["state"], [string, Tone?, string?]> = {
  waiting: ["Needs approval", "waits"],
  queued: ["Queued"],
  running: ["Running"],
  declined: ["Declined"],
  finished: ["Solved", "ok", "copied"],
  failed: ["Failed", "err", "close"],
  stopped: ["Stopped", "warn", "warning"],
  gone: ["Closed"],
};
/** The states of which the title says all. */
const SAID_BY_TITLE = new Set<Solving["state"]>(["queued", "running", "declined"]);
/** What the server says of a solve that is solved and has no more to say. */
const SOLVED = "Solved.";
/** What the assistant reads once a solve has ended, by its kind. */
const READS: Record<Of<"solve">["what"], string> = {
  study: "the run",
  sweep: "the sweep",
  "mesh-check": "the mesh check",
  rebuild: "the repeated run",
};

/** What a request that waits builds and takes, and its answer: what the dialog of the requests says and sends. */
function Waits({ stands, title }: { stands: Solving; title: string }) {
  const id = useId();
  const { request, budget } = stands;
  // The card itself says what came of the answer, and takes the focus of the buttons that go.
  const row = useRef<HTMLDivElement>(null);
  const answer = useAnswer(request ?? NOTHING, "card", () => row.current?.closest<HTMLElement>(".np-Card")?.focus());
  if (request === null) return <p>{stands.said}</p>;
  const { held } = answer;
  return (
    <>
      {request.points !== null && (
        <p>
          {unbroken(`${request.forecast} ${timeOf(request)}`)} {usesOf(request.points)}
        </p>
      )}
      {budget !== null && <p>{unbroken(leftOf(budget))}</p>}
      {held !== null && (
        <p className="np-CardProblem" id={`${id}-why`}>
          <Icon name="warning" size={14} />
          <span>
            {held}{" "}
            {budget === null && !request.working && (
              <Button className="np-Link" onPress={() => go("app:requests")}>
                Set budget
              </Button>
            )}
          </span>
        </p>
      )}
      {held === null && request.over !== null && <Over text={request.over} id={`${id}-why`} />}
      <Refusal text={answer.refusal} />
      <div className="np-CardActions" ref={row}>
        <Button
          className="np-Button"
          aria-describedby={title}
          onPress={() => store.set({ dialog: "requests", opening: request.id, said: null })}
        >
          Details…
        </Button>
        <Buttons request={request} answer={answer} title={title} why={`${id}-why`} />
      </div>
    </>
  );
}

/** A text whose numbers keep their units, and a bound its number, on one line, as a narrow column breaks it. */
const unbroken = (text: string): string =>
  text
    .replace(/([<>≤≥]) (?=[-−\d])/g, "$1\u00a0")
    .replace(/(\d) (?=(?:s|min|h|nm|mV|V|nA|nS|M|K|%)(?![\w]))/g, "$1\u00a0");

const NOTHING = {
  id: "",
  at: "",
  actor: "",
  study: "",
  what: "study" as const,
  run: null,
  points: null,
  builds: null,
  reuses: null,
  forecast: null,
  time: null,
  key: null,
  blocked: null,
  over: null,
  working: false,
};

/** A solve that the assistant asked for. `goOn` sends that it has ended, where that may be sent and was not yet. */
export function SolveCard({ entry, goOn }: { entry: Of<"solve">; goOn: ((words: string) => void) | null }) {
  const id = useId();
  const stands = entry.stands;
  const state = stands?.state ?? "gone";
  const [label, tone, mark] = STATES[state];
  const { run = null, sweep = null, said = "This request is closed." } = stands ?? {};
  const words = endedWords(entry);
  const goes = state === "finished" && goOn !== null;
  const told = [
    SAID_BY_TITLE.has(state) || (state === "finished" && said === SOLVED) ? "" : said,
    goes ? `Continue sends one more request, so the assistant can read ${READS[entry.what]}.` : "",
  ]
    .filter((each) => each !== "")
    .join(" ");
  return (
    <Card
      icon={entry.what === "sweep" ? "sweep" : "run"}
      title={titleOf(entry)}
      id={id}
      stands={label}
      tone={tone}
      mark={mark}
      data-solve={entry.request}
      data-solving={state}
    >
      {stands !== null && state === "waiting" ? <Waits stands={stands} title={id} /> : told !== "" && <p>{told}</p>}
      {(run !== null || sweep !== null || goes || state === "stopped") && (
        <div className="np-CardActions">
          {run !== null && (
            <Button className="np-Button" aria-describedby={id} onPress={() => go("analysis:show-run", { run })}>
              Open run
            </Button>
          )}
          {sweep !== null && (
            <Button className="np-Button" aria-describedby={id} onPress={() => showSweep(entry.study)}>
              Open sweep
            </Button>
          )}
          {state === "stopped" && (
            <Button className="np-Button" aria-describedby={id} onPress={() => go("app:requests")}>
              Show the budget
            </Button>
          )}
          {goes && (
            <Button className="np-Button np-Primary" aria-describedby={id} onPress={() => goOn(words)}>
              Continue
            </Button>
          )}
        </div>
      )}
    </Card>
  );
}

/** Why an answer ended before its last word, and the next step where it is the last of the talk. */
export function EndedLine({
  entry,
  last,
  goOn,
}: {
  entry: Of<"ended">;
  /** The user's last words, which *Ask again* sends again. */
  last: string | null;
  goOn: ((words: string) => void) | null;
}) {
  const next: Record<string, [string, () => unknown] | undefined> = {
    key: ["Paste another key", () => setUp(true)],
    unreached: last === null ? undefined : ["Ask again", () => goOn?.(last)],
    error: last === null ? undefined : ["Ask again", () => goOn?.(last)],
    full: ["New conversation", begin],
    limit: ["Continue", () => goOn?.("Go on.")],
  };
  const link = goOn === null ? undefined : next[entry.reason];
  const calm = entry.reason === "stopped" || entry.reason === "limit";
  return (
    <Line icon={entry.reason === "stopped" ? "stop" : calm ? "info" : "close"} tone={calm ? undefined : "err"}>
      {entry.text}
      {link !== undefined && (
        <>
          {" "}
          <Button className="np-Link" onPress={() => void link[1]()}>
            {link[0]}
          </Button>
        </>
      )}
    </Line>
  );
}

/** Bring a card that waits into sight as it comes, whatever the user had scrolled to: it holds the answer. */
export function useBrought(id: string | null): void {
  useEffect(() => {
    if (id === null) return;
    document.querySelector(`[data-deletion="${CSS.escape(id)}"]`)?.scrollIntoView({ block: "nearest" });
  }, [id]);
}
