// The talk of the assistant's column (FR-57): what the user said, what the assistant answered and what it did, in the
// order in which it came.

import type { Entry, Talk } from "./held";
import { Said } from "./Said";

function Drawn({ entry }: { entry: Entry }) {
  if (entry.kind === "words") return <p className="np-TalkYou">{entry.text}</p>;
  if (entry.kind === "spoken") return <Said parts={entry.parts} />;
  return null;
}

/** The entries of a conversation; nothing while it is read. */
export function Entries({ talk }: { talk: Talk | null }) {
  return (
    <div className="np-Talk" role="log" aria-label="Conversation">
      {talk?.entries.map((entry, index) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: an entry keeps its place, as more follow it
        <Drawn key={index} entry={entry} />
      ))}
    </div>
  );
}
