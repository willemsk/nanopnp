// The bottom panel: the queue, the log, the problems and the changed values, as tabs; folded, its one
// status line stays.

import { Button, Tab, TabList, TabPanel, Tabs } from "react-aria-components";
import { type FrameSizes, store, useFrame } from "./store";

const TABS: [FrameSizes["bottom_tab"], string][] = [
  ["queue", "Queue"],
  ["log", "Log"],
  ["problems", "Problems"],
  ["changes", "Changed values"],
];

const time = (seconds: number): string =>
  new Date(seconds * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });

function Queue() {
  const { queue } = useFrame();
  if (queue.entries.length === 0) return <p className="np-Empty">Nothing is queued.</p>;
  return (
    <table className="np-Table">
      <thead>
        <tr>
          <th scope="col">#</th>
          <th scope="col">Entry</th>
          <th scope="col">Status</th>
          <th scope="col">
            <span className="sr-only">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {queue.entries.map((entry) => (
          <tr key={entry.number} data-entry={entry.number}>
            <td className="np-Num">{entry.number}</td>
            <td>
              {entry.label}
              {entry.progress && <span className="np-Muted"> — {entry.progress}</span>}
            </td>
            <td data-status={entry.status}>{entry.status}</td>
            <td>
              {(entry.status === "waiting" || entry.status === "running") && (
                <Button
                  className="np-Button np-Quiet"
                  onPress={() => void store.write("drop", { entry: entry.number }).catch(() => undefined)}
                >
                  {entry.status === "waiting" ? "Drop" : "Stop"}
                  <span className="sr-only"> {entry.label}</span>
                </Button>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function Log() {
  const { log } = useFrame();
  if (log.length === 0) return <p className="np-Empty">The log is empty.</p>;
  return (
    <ol className="np-Log" aria-label="Log lines">
      {log.map((line) => (
        <li key={line.number}>
          <time className="np-Num np-Muted">{time(line.time)}</time> {line.text}
        </li>
      ))}
    </ol>
  );
}

function Problems() {
  const { problems } = useFrame();
  if (problems.length === 0) return <p className="np-Empty">No problems.</p>;
  return (
    <ul className="np-Problems" data-problems={problems.length}>
      {problems.map((problem) => (
        <li key={`${problem.item}:${problem.path}:${problem.message}`} data-item={problem.item ?? ""}>
          {problem.item && <strong>{problem.item}</strong>} {problem.path && <code>{problem.path}</code>}{" "}
          {problem.message}
        </li>
      ))}
    </ul>
  );
}

function Changes() {
  const { changes } = useFrame();
  if (changes.length === 0) return <p className="np-Empty">No value is changed from its default.</p>;
  return (
    <table className="np-Table">
      <thead>
        <tr>
          <th scope="col">Value</th>
          <th scope="col">Is</th>
          <th scope="col">Default or model's</th>
          <th scope="col">
            <span className="sr-only">Actions</span>
          </th>
        </tr>
      </thead>
      {changes.map((group) => (
        <tbody key={group.item}>
          <tr>
            <th scope="rowgroup" colSpan={4} className="np-GroupRow">
              {group.item}
            </th>
          </tr>
          {group.changes === null ? (
            <tr>
              <td colSpan={4} className="np-Muted">
                Not counted: it does not load. See Problems.
              </td>
            </tr>
          ) : (
            group.changes.map((change) => (
              <tr key={change.path}>
                <td>
                  <span aria-hidden="true">{change.kind === "override" ? "◇ " : "◆ "}</span>
                  <code>{change.path}</code>
                </td>
                <td className="np-Num">{change.value}</td>
                <td className="np-Num np-Muted">{change.default}</td>
                <td>
                  <Button
                    className="np-Button np-Quiet"
                    onPress={() =>
                      void store.write("reset", { item: group.item, path: change.path }).catch(() => undefined)
                    }
                  >
                    Reset<span className="sr-only"> {change.path}</span>
                  </Button>
                </td>
              </tr>
            ))
          )}
        </tbody>
      ))}
    </table>
  );
}

const PANELS = { queue: Queue, log: Log, problems: Problems, changes: Changes };

export function BottomPanel() {
  const { frame, queue, problems } = useFrame();
  const show = (tab: FrameSizes["bottom_tab"]): void =>
    store.set({ frame: { ...frame, bottom_folded: false, bottom_tab: tab } });
  return (
    <section
      className="np-Bottom"
      data-region="bottom"
      data-folded={frame.bottom_folded || undefined}
      aria-label="Queue, log and problems"
    >
      <div className="np-StatusLine">
        <Button
          className="np-Button np-Quiet"
          aria-expanded={!frame.bottom_folded}
          onPress={() => store.set({ frame: { ...frame, bottom_folded: !frame.bottom_folded } })}
        >
          {frame.bottom_folded ? "Show the panel" : "Hide the panel"}
        </Button>
        <span role="status">{queue.status}</span>
        <Button className="np-Button np-Quiet" onPress={() => show("problems")}>
          {problems.length} {problems.length === 1 ? "problem" : "problems"}
        </Button>
      </div>
      {!frame.bottom_folded && (
        <Tabs
          className="np-BottomTabs"
          selectedKey={frame.bottom_tab}
          onSelectionChange={(key) => show(key as FrameSizes["bottom_tab"])}
        >
          <TabList aria-label="Bottom panel" className="np-TabList">
            {TABS.map(([id, title]) => (
              <Tab key={id} id={id} className="np-Tab">
                {title}
              </Tab>
            ))}
          </TabList>
          {TABS.map(([id]) => {
            const Panel = PANELS[id];
            return (
              <TabPanel key={id} id={id} className="np-TabPanel">
                <Panel />
              </TabPanel>
            );
          })}
        </Tabs>
      )}
    </section>
  );
}
