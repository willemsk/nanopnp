// The talk of the assistant's column (FR-57): what the user said, what the assistant answered and what it did, in the
// order in which it came; under it the box for words, which stands only while the assistant is on. An answer appears
// whole, and after a solve the assistant goes on at the user's word alone (RUL-15.05-1).

import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Button } from "react-aria-components";
import { workspace } from "../../platform/workspace";
import { endedWords } from "../asked";
import { Icon } from "../icons";
import { PendingButton } from "../PendingButton";
import { Refusal } from "../Requests";
import { store, useFrame } from "../store";
import { DeletedCard, DeletionCard, EditCard, EndedLine, RefusalLine, SolveCard, StepLine, useBrought } from "./Cards";
import { type AssistantState, dated, type Entry, hostOf, send, type Talk } from "./held";
import { Said } from "./Said";
import { Tip } from "./Tip";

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
      const words = endedWords(entry);
      const since = entries.slice(at + 1).some((each) => wordsOf(each) === words);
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

/** How much of a card has to show for it to be in sight. */
const SHOWN_PX = 24;

/** The cards of a box that wait for a press and are scrolled out of it, in their order. */
function awayFrom(box: HTMLElement): HTMLElement[] {
  const { top, bottom } = box.getBoundingClientRect();
  return [...box.querySelectorAll<HTMLElement>("[data-solving='waiting'], [data-deletion]")].filter((card) => {
    const at = card.getBoundingClientRect();
    return at.bottom < top + SHOWN_PX || at.top > bottom - SHOWN_PX;
  });
}

/** Which cards wait out of sight: the first by its title, and how many more there are; empty for none. */
const awayWords = ([card, ...more]: HTMLElement[]): string => {
  if (card === undefined) return "";
  const title = card.querySelector("h3")?.textContent ?? "";
  return more.length === 0 ? `${title} needs approval.` : `${title} and ${more.length} more need approval.`;
};

/**
 * A conversation's entries, with `children` after them. They stay at their end as more come, unless the user has
 * scrolled up to read. In the talk that goes on, whose cards bring no notice, a line under them says which card waits
 * while it is scrolled away, and leads to it.
 */
function Entries({
  talk,
  goOn,
  live = false,
  children,
}: {
  talk: Talk;
  goOn: GoOn;
  live?: boolean;
  children?: React.ReactNode;
}) {
  const box = useRef<HTMLDivElement>(null);
  const atEnd = useRef(true);
  const [away, setAway] = useState("");
  const look = useCallback(() => {
    if (live && box.current !== null) setAway(awayWords(awayFrom(box.current)));
  }, [live]);
  useLayoutEffect(() => {
    if (box.current !== null && atEnd.current) box.current.scrollTop = box.current.scrollHeight;
    look();
  });
  useEffect(() => {
    if (box.current === null) return;
    const sized = new ResizeObserver(look);
    sized.observe(box.current);
    return () => sized.disconnect();
  }, [look]);
  const toCard = (): void => {
    const [card] = box.current === null ? [] : awayFrom(box.current);
    if (card === undefined) return;
    atEnd.current = false;
    card.scrollIntoView({ block: "center" });
    card.focus({ preventScroll: true });
  };
  return (
    <>
      <div
        className="np-Talk"
        role="log"
        aria-label="Conversation"
        // biome-ignore lint/a11y/noNoninteractiveTabindex: a box that scrolls is reached by the keys
        tabIndex={0}
        ref={box}
        onScroll={({ currentTarget: { scrollTop, scrollHeight, clientHeight } }) => {
          atEnd.current = scrollHeight - scrollTop - clientHeight < 8;
          look();
        }}
      >
        {talk.entries.map((entry, at) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: an entry keeps its place, as more follow it
          <Drawn key={at} entry={entry} at={at} entries={talk.entries} goOn={goOn} />
        ))}
        {children}
      </div>
      {away !== "" && (
        <p className="np-TalkAway" data-away="">
          <span>{away}</span>
          <Button className="np-Link" onPress={toCard}>
            Show
          </Button>
        </p>
      )}
    </>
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
          <Tip says="Send" chord="Enter">
            <PendingButton
              className="np-Button np-Primary np-IconButton"
              aria-label="Send"
              isDisabled={empty}
              isPending={acting}
              onPress={give}
            >
              <Icon name="send" size={14} />
            </PendingButton>
          </Tip>
        )}
      </div>
      <div className="np-SayFoot">
        <span>Sent to {hostOf(state.address)}</span>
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
  const sending = useRef(false);
  const goOn = (words: string): void => {
    // A second press would be refused, as the first one's turn runs.
    if (sending.current) return;
    sending.current = true;
    setRefusal(null);
    void send("send", { text: words })
      .then(setRefusal)
      .finally(() => {
        sending.current = false;
      });
  };
  const shown = talk ?? NONE;
  // Why words were refused is over once a turn runs, or another conversation is current.
  // biome-ignore lint/correctness/useExhaustiveDependencies: the two are what ends it
  useEffect(() => setRefusal(null), [running, shown.id]);
  return (
    <>
      <Entries talk={shown} goOn={running ? null : goOn} live>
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
  const { kept } = useFrame();
  const shown = talk ?? NONE;
  const at = kept?.conversations.find(({ id }) => id === shown.id)?.at;
  return (
    <>
      <Entries talk={shown} goOn={null} />
      {talk !== null && (
        <div className="np-Say">
          <div className="np-SayFoot">
            <span>{at === undefined ? "Read only." : `${dated(at)}. Read only.`}</span>
            <SentData talk={shown} />
          </div>
        </div>
      )}
    </>
  );
}
