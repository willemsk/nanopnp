// The kept conversations in the assistant's column (FR-57), a card each, and the page that stands in the talk's place
// while the assistant is off: it leads to the settings, where the service is set and switched on (RUL-15.05-9).

import { useEffect, useState } from "react";
import { Button } from "react-aria-components";
import { workspace } from "../../platform/workspace";
import { Icon } from "../icons";
import { store, useFrame } from "../store";
import { type AssistantState, dated, type KeptTalk, nameOf, readKept, send, show } from "./held";
import { setUp } from "./open";
import { Tip } from "./Tip";

/** Ask before a conversation is deleted, whatever the setting on questions says, since no undo brings it back. */
function forget(talk: KeptTalk, failed: (refusal: string) => void): void {
  store.set({
    dialog: "confirm",
    asking: {
      title: "Delete this conversation?",
      text: `“${nameOf(talk.words)}” and its list of sent data will be deleted. This cannot be undone.`,
      action: "Delete",
      always: true,
      run: async () => {
        const refusal = await send("forget", { conversation: talk.id });
        if (refusal !== null) failed(refusal);
      },
    },
  });
}

/** The kept conversations, the newest first, a card each. A press anywhere on a card but its two buttons opens
 * it; `empty` says where there is none. */
function Conversations({ empty = false }: { empty?: boolean }) {
  const { kept } = useFrame();
  const [refusal, setRefusal] = useState<string | null>(null);
  useEffect(() => {
    void readKept().catch((error: unknown) => console.error("the conversations were not read", error));
  }, []);
  const listed = kept?.conversations ?? [];
  if (listed.length === 0) return empty ? <p className="np-Muted">No conversations yet.</p> : null;
  return (
    <section className="np-ServiceGroup">
      <h3>Conversations</h3>
      <ul className="np-KeptTalks">
        {listed.map((talk) => (
          <li key={talk.id} data-conversation={talk.id} data-current={talk.current ? "" : undefined}>
            <Button
              className="np-KeptName"
              data-user-words=""
              onPress={() => show(talk.current ? { page: "talk" } : { page: "kept", id: talk.id })}
            >
              <span title={talk.words}>{talk.words}</span>
            </Button>
            {talk.current && <span className="np-KeptNow">Current</span>}
            <span className="np-KeptAt">
              <time dateTime={talk.at}>{dated(talk.at)}</time> · <span title={talk.model}>{talk.model}</span>
            </span>
            <span className="np-KeptDoes">
              <Button
                className="np-Link"
                aria-label={`Sent data of ${nameOf(talk.words)}`}
                onPress={() => workspace.open("assistant:sent", { conversation: talk.id })}
              >
                Sent data
              </Button>
              <Tip says="Delete conversation">
                <Button
                  className="np-Button np-Quiet np-IconButton"
                  aria-label={`Delete conversation ${nameOf(talk.words)}`}
                  onPress={() => forget(talk, setRefusal)}
                >
                  <Icon name="delete" size={14} />
                </Button>
              </Tip>
            </span>
          </li>
        ))}
      </ul>
      {refusal !== null && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
      <p className="np-Muted">
        Stored on this computer, outside the project. Deleting a conversation also deletes its list of sent data.
      </p>
    </section>
  );
}

/** The page of the kept conversations. */
export const ConversationsPage = () => (
  <div className="np-AssistantPage">
    <Conversations empty />
  </div>
);

/** What the column shows while the assistant is off: why, the way to the settings, and the kept conversations. */
export function OffPage({ state: { service, before = null } }: { state: AssistantState }) {
  const moved = before !== null;
  return (
    <div className="np-AssistantPage">
      <p className="np-ServiceState" data-moved={moved ? "" : undefined}>
        {moved && <Icon name="warning" size={16} />}
        {service === null ? "Not set up" : moved ? "The address changed" : "Off for this project"}
      </p>
      {service === null && (
        <p>The assistant can read your runs and edit your studies. It uses a model service that you choose.</p>
      )}
      <p>
        {moved
          ? "Nothing is sent to the new address until you switch the assistant on in Settings."
          : "Nothing is sent until you switch the assistant on in Settings."}
      </p>
      <div className="np-ServiceActions">
        <Button className="np-Button np-Primary" data-setup="" onPress={() => setUp()}>
          {service === null ? "Set up in Settings…" : "Switch on in Settings…"}
        </Button>
      </div>
      <Conversations />
    </div>
  );
}
