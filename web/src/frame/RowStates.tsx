// The states of the tools' rows (WB-41): read once a plugin from the tools' `served.states`, read again on each
// plugin's own topics, and drawn on the project tree's rows as a glyph, its word and a bar while a build runs. The
// properties pane's footer shows its tool's state from here, and reads none itself.

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { server } from "../platform/server";
import { toolbox } from "../platform/tools";
import type { Tool, ToolState } from "../workbench-api";

/** The glyph of each state a tool's row shows; a dash where the model's walk leaves the tool's stage out. */
export const GLYPHS: Record<ToolState["state"], string> = {
  none: "–",
  empty: "○",
  building: "●",
  built: "✓",
  stale: "↻",
  blocked: "✕",
};

/** The states by item, `<kind>/<name>`, then by tool id. */
export type States = Record<string, Record<string, ToolState>>;

// The states the tree last read, for the properties pane's footer.
let shownStates: States = {};
const statesHeard = new Set<() => void>();

/** A tool's state for an item as the tree last read it; undefined where no read gives one. */
export function useRowState(item: string | null, tool: string | undefined): ToolState | undefined {
  const states = useSyncExternalStore(
    (listener) => {
      statesHeard.add(listener);
      return () => void statesHeard.delete(listener);
    },
    () => shownStates,
  );
  return item === null || tool === undefined ? undefined : states[item]?.[tool];
}

/** The first of an item's tools whose form is not held, as the tree last read them, else the first. */
export function firstTool(item: string, tools: Tool[]): Tool | undefined {
  return tools.find((tool) => shownStates[item]?.[tool.id]?.held !== true) ?? tools[0];
}

/** Take a copy's states for its source's until the tree reads its own: a copy holds what its source does. */
export function copied(item: string, source: string): void {
  const states = shownStates[source];
  if (states !== undefined) shownStates = { ...shownStates, [item]: states };
}

/** A plugin's read of its tools' states, `<owner>\n<read>`, with the topics of its tools. */
type Read = [string, string[]];

function readsOf(tools: Tool[]): Read[] {
  const reads = new Map<string, Set<string>>();
  for (const tool of tools) {
    if (!tool.served?.states) continue;
    const read = `${toolbox.owner(tool.id) ?? tool.id.split(":")[0]}\n${tool.served.states}`;
    const topics = reads.get(read) ?? new Set<string>();
    reads.set(read, topics);
    for (const topic of tool.topics ?? []) topics.add(topic);
  }
  return [...reads].map(([read, topics]) => [read, [...topics]]);
}

function merged(found: Record<string, States>): States {
  const all: States = {};
  for (const states of Object.values(found)) {
    for (const [item, each] of Object.entries(states)) all[item] = { ...all[item], ...each };
  }
  return all;
}

/**
 * Each served tool's state for each item. One read a plugin answers every item's; it is read again on its own tools'
 * topics, and every read again as the project's `items` change. A read refused answers none.
 */
export function useToolStates(tools: Tool[], items: string[]): States {
  const [found, setFound] = useState<States>({});
  const [revision, setRevision] = useState(0);
  const answers = useRef<Record<string, States>>({});
  const asked = useRef(new Map<string, number>());
  const due = useRef(new Set<string>());
  const reads = readsOf(tools);
  const key = JSON.stringify(reads);
  const listed = items.join("\t");
  // biome-ignore lint/correctness/useExhaustiveDependencies: every read is due once the reads or the items change
  useEffect(() => {
    const wanted = JSON.parse(key) as Read[];
    answers.current = Object.fromEntries(
      Object.entries(answers.current).filter(([read]) => wanted.some(([each]) => each === read)),
    );
    due.current = new Set(wanted.map(([read]) => read));
    const stops = wanted.flatMap(([read, topics]) =>
      topics.map((topic) =>
        server.on(topic, () => {
          due.current.add(read);
          setRevision((n) => n + 1);
        }),
      ),
    );
    setRevision((n) => n + 1);
    return () => {
      for (const stop of stops) stop();
    };
  }, [key, listed]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a revision says that a read is due
  useEffect(() => {
    const reading = [...due.current];
    due.current.clear();
    for (const read of reading) {
      const count = (asked.current.get(read) ?? 0) + 1;
      asked.current.set(read, count);
      const [owner, name] = read.split("\n");
      server
        .read<States>(owner, name)
        .catch(() => ({}))
        .then((states) => {
          if (asked.current.get(read) !== count) return;
          answers.current = { ...answers.current, [read]: states };
          shownStates = merged(answers.current);
          setFound(shownStates);
          for (const listener of [...statesHeard]) listener();
        });
    }
  }, [revision]);
  return found;
}

/** Whether a tool's state has a mark: a tool that builds nothing, which has no word, has none. */
export const marked = (found: ToolState | undefined): found is ToolState =>
  found !== undefined && (found.state !== "none" || Boolean(found.word));

/**
 * A tool's state on its row: the glyph, the word for a reader, and a bar while it builds. The tooltip says the word, or
 * the state's reason where it has one.
 */
export function StateMark({ found }: { found: ToolState | undefined }) {
  if (!marked(found)) return null;
  return (
    <>
      <span className="np-ToolState" data-state={found.state} title={found.tip ?? found.word} aria-hidden="true">
        {GLYPHS[found.state]}
      </span>
      {found.word && <span className="sr-only">, {found.word}</span>}
      {found.state === "building" && <span className="np-ToolBar" aria-hidden="true" />}
    </>
  );
}
