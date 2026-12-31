// The talk of the assistant's column (FR-57): what the user said, what the assistant answered and what it did, in the
// order in which it came; under it the box for words, which stands only while the assistant is on. An answer appears
// whole, and after a solve the assistant goes on at the user's word alone (RUL-15.05-1).

import { useLayoutEffect, useRef, useState } from "react";
import { Button } from "react-aria-components";
import { workspace } from "../../platform/workspace";
import { Icon } from "../icons";
import { PendingButton } from "../PendingButton";
import { Refusal } from "../Requests";
import { store, useFrame } from "../store";
import { DeletedCard, DeletionCard, EditCard, EndedLine, RefusalLine, SolveCard, StepLine, useBrought } from "./Cards";
import { type AssistantState, type Entry, hostOf, send, type Talk } from "./held";
import { Said } from "./Said";

type GoOn = ((words: string) => void) | null;

/** What an empty talk offers to ask, which a press puts into the box and does not send. */
const QUESTIONS = ["Which studies have no run?", "Compare the last two runs.", "How far can I trust the newest run?"];

const toBox = (): void => document.querySelector<HTMLElement>("[data-region='assistant'] [data-words]")?.focus();

/** The user's words of an entry, null for any other. */
const wordsOf = (entry: Entry): string | null => (entry.kind === "words" ? entry.text : null);

function Drawn({ entry, at, entries, goOn }: { entry: Entry; at: number; entries: Entry[]; goOn: GoOn }) {
  switch (entry.kind) {
    case "words":
      return <p className="np-TalkYou">{entry.text}</p>;
    case "spoken":
      return <Said parts={entry.parts} />;
    case "step":
      return <StepLine entry={entry} />;
    case "edit":
      return <EditCard entry={entry} />;
    case "deletion":
      return <DeletedCard entry={entry} />;
    case "refusal":
      return <RefusalLine entry={entry} />;
    case "solve": {
      // Once the user has let it go on after this solve, it is not offered again.
      const since = entries.slice(at + 1).some((each) => wordsOf(each)?.endsWith("has ended. Go on."));
      return <SolveCard entry={entry} goOn={since ? null : goOn} />;
    }
    case "ended": {
      const last =
        entries
          .slice(0, at)
          .map(wordsOf)
          .findLast((words) => words !== null) ?? null;
      return <EndedLine entry={entry} last={last} goOn={at === entries.length - 1 ? goOn : null} />;
    }
  }
}

/** The link to the list of what a conversation sent. */
function SentData({ talk }: { talk: Talk }) {
  const { id, sent = 0 } = talk;
  if (id === null || sent === 0) return null;
  return (
    <Button className="np-Link" onPress={() => workspace.open("assistant:sent", { conversation: id })}>
      {`Sent data (${sent})`}
    </Button>
  );
}

/**
 * A conversation's entries, with `children` after them. They stay at their end as more come, unless the user has
 * scrolled up to read.
 */
function Entries({ talk, goOn, children }: { talk: Talk; goOn: GoOn; children?: React.ReactNode }) {
  const box = useRef<HTMLDivElement>(null);
  const atEnd = useRef(true);
  useLayoutEffect(() => {
    if (box.current !== null && atEnd.current) box.current.scrollTop = box.current.scrollHeight;
  });
  return (
    <div
      className="np-Talk"
      role="log"
      aria-label="Conversation"
      // biome-ignore lint/a11y/noNoninteractiveTabindex: a box that scrolls is reached by the keys
      tabIndex={0}
      ref={box}
      onScroll={({ currentTarget: { scrollTop, scrollHeight, clientHeight } }) => {
        atEnd.current = scrollHeight - scrollTop - clientHeight < 8;
      }}
    >
      {talk.entries.map((entry, at) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: an entry keeps its place, as more follow it
        <Drawn key={at} entry={entry} at={at} entries={talk.entries} goOn={goOn} />
      ))}
      {children}
    </div>
  );
}

/** The box for the user's words: Enter sends them, and Shift+Enter begins a line. */
function Say({ state, talk }: { state: AssistantState; talk: Talk }) {
  const { draft } = useFrame();
  const [refusal, setRefusal] = useState<string | null>(null);
  const [acting, setActing] = useState(false);
  const running = state.running === true;
  const empty = draft.trim() === "";
  const give = (): void => {
    if (running || acting || empty) return;
    setActing(true);
    setRefusal(null);
    void send("send", { text: draft })
      .then((refused) => {
        setRefusal(refused);
        // What was typed since stays.
        if (refused === null && store.get().draft === draft) store.set({ draft: "" });
      })
      .finally(() => setActing(false));
  };
  return (
    <div className="np-Say">
      <Refusal text={refusal} />
      <div className="np-SayBox">
        <textarea
          className="np-Input np-Words"
          data-words=""
          aria-label="Message to the assistant"
          rows={1}
          placeholder={running ? "Write your next question" : "Ask about this project"}
          value={draft}
          onChange={(event) => store.set({ draft: event.target.value })}
          onKeyDown={(event) => {
            // An input method takes Enter for its own while it composes a letter.
            if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) return;
            event.preventDefault();
            give();
          }}
        />
        {running ? (
          <Button className="np-Button" onPress={() => void send("stop").then(setRefusal)}>
            <Icon name="stop" size={12} className="np-Icon np-StopIcon" />
            Stop
          </Button>
        ) : (
          <PendingButton
            className="np-Button np-Primary np-IconButton"
            aria-label="Send"
            isDisabled={empty}
            isPending={acting}
            onPress={give}
          >
            <Icon name="send" size={14} />
          </PendingButton>
        )}
      </div>
      <div className="np-SayFoot">
        <span>Goes to {hostOf(state.address)}</span>
        <SentData talk={talk} />
      </div>
    </div>
  );
}

const NONE: Talk = { root: null, id: null, entries: [] };

/** The talk that goes on, with what waits in it and the box for words. */
export function TalkPage({ state, talk }: { state: AssistantState; talk: Talk | null }) {
  const [refusal, setRefusal] = useState<string | null>(null);
  const waiting = state.waiting ?? null;
  const running = state.running === true;
  useBrought(waiting?.id ?? null);
  const goOn = (words: string): void => void send("send", { text: words }).then(setRefusal);
  const shown = talk ?? NONE;
  return (
    <>
      <Entries talk={shown} goOn={running ? null : goOn}>
        {talk !== null && shown.entries.length === 0 && !running && (
          <div className="np-TalkEmpty">
            <p>Ask about the studies, models and runs of this project. For example:</p>
            <ul>
              {QUESTIONS.map((question) => (
                <li key={question}>
                  <Button
                    className="np-Link"
                    data-user-words=""
                    onPress={() => {
                      store.set({ draft: question });
                      toBox();
                    }}
                  >
                    {question}
                  </Button>
                </li>
              ))}
            </ul>
          </div>
        )}
        {waiting !== null && <DeletionCard key={waiting.id} waiting={waiting} />}
        {running && waiting === null && (
          <p className="np-TalkLine" data-busy="">
            <span>Waiting for {hostOf(state.address)}…</span>
          </p>
        )}
        <Refusal text={refusal} />
      </Entries>
      <Say state={state} talk={shown} />
    </>
  );
}

/** A kept conversation, which is read and does not go on. */
export function KeptPage({ talk }: { talk: Talk | null }) {
  const shown = talk ?? NONE;
  return (
    <>
      <Entries talk={shown} goOn={null} />
      {talk !== null && (
        <div className="np-Say">
          <div className="np-SayFoot">
            <span>An earlier conversation, to read.</span>
            <SentData talk={shown} />
          </div>
        </div>
      )}
    </>
  );
}
