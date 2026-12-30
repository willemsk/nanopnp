// The bottom panel: the queue, an assistant's requests, the log, the problems and the changed values, as tabs; folded,
// its one status line stays, each state with its glyph, its word and its colour (WB-20, WB-42). The queue draws a running
// entry's progress, clears its ended entries, cancels them all and queues a failed one again; the log is drawn as
// far as it is seen, searched by typed words and copied as shown (WB-23). The plugins' tabs follow them, each a view
// mounted in its panel, those of the shown suite or of none (D7): while Analysis is shown, its *Probes*, *Quantities*
// and *Cut values*, each a table its plugin serves (WB-59). A tab saved that the shown suite does not list opens the
// queue.

import { type ComponentType, useEffect, useLayoutEffect, useRef, useState } from "react";
import {
  Button,
  GridList,
  GridListItem,
  Input,
  ListBox,
  ListBoxItem,
  ListLayout,
  Popover,
  ProgressBar,
  SearchField,
  Select,
  SelectValue,
  Tab,
  TabList,
  TabPanel,
  Tabs,
  ToggleButton,
  ToggleButtonGroup,
  Virtualizer,
} from "react-aria-components";
import { bottombox } from "../platform/bottom";
import { commands } from "../platform/commands";
import { type Notice, notices } from "../platform/notices";
import { suitebox } from "../platform/suites";
import { reasonOf } from "../platform/words";
import { workspace } from "../platform/workspace";
import type { BottomTab as PluginTab } from "../workbench-api";
import { setChangedOnly } from "./ChangedOnly";
import { CopyButton, IconButton } from "./FormAction";
import { Icon } from "./icons";
import { NoticeLink, useNotices } from "./Notices";
import { RequestsTab } from "./Requests";
import { selectItem } from "./selecting";
import {
  type ChangedItem,
  type Entry,
  type FrameSizes,
  folds,
  type Line,
  type Problem,
  plainEntry,
  Stale,
  setFrame,
  store,
  useFrame,
} from "./store";
import { Term } from "./Term";

/**
 * A tab a pointer selects on its release over it, not on the press (WCAG 2.5.2). React Aria's `useTab` takes the
 * option and `Tab` passes its props to it, though `TabProps` does not declare it.
 */
const ON_RELEASE = { shouldSelectOnPressUp: true } as Record<string, unknown>;

type BottomTab = FrameSizes["bottom_tab"];

/** The frame's own tabs, before the plugins'. */
const TABS: [BottomTab, string][] = [
  ["queue", "Queue"],
  ["requests", "Requests"],
  ["log", "Log"],
  ["problems", "Problems"],
  ["changes", "Changed values"],
];

/** The plugins' tabs listed: the bottom panel draws again as a plugin adds or removes one. */
function useBottomTabs(): void {
  const [, tick] = useState(0);
  useEffect(() => bottombox.on(() => tick((n) => n + 1)), []);
}

// Each queue state's glyph, word and colour token: an entry a check stops is blocked, one that breaks failed, one
// dropped or stopped stopped (WB-40), the words the server's log, the tree's row and Study's Runs use.
const STATES: Record<string, { glyph: string; word: string; tone: string }> = {
  waiting: { glyph: "○", word: "Waiting", tone: "muted" },
  running: { glyph: "▶", word: "Running", tone: "info" },
  done: { glyph: "✓", word: "Done", tone: "ok" },
  blocked: { glyph: "✕", word: "Blocked", tone: "err" },
  failed: { glyph: "!", word: "Failed", tone: "err" },
  dropped: { glyph: "–", word: "Stopped", tone: "muted" },
};

/** An entry's state as the frame names it: a failed one by why it ended. */
const stateOf = (entry: Entry): string =>
  entry.status !== "failed"
    ? entry.status
    : entry.cause === "refused"
      ? "blocked"
      : entry.cause === "dropped"
        ? "dropped"
        : "failed";

const UNIT_SUFFIX = /_(nm|um|m|mv|v|k|s|ns|ps|mol|mm|molar|deg|kcal|kj|e|pct)$/i;

/** A case path's field as a label: its last two names, the unit's suffix dropped (`Reservoir radius`). */
function fieldLabel(path: string): string {
  const names = path.split(".").map((name) => name.replace(UNIT_SUFFIX, "").replace(/_/g, " "));
  const shown = names.slice(-2).join(" ");
  return shown.charAt(0).toUpperCase() + shown.slice(1);
}

/** A value's label as the server gives it, else as its path makes it. */
const labelOf = (value: { path: string | null; label?: string | null }): string =>
  value.label ?? (value.path ? fieldLabel(value.path) : "");

/** An item's reference as its name and kind: `charged-tube, continuum model`. */
const itemName = (reference: string): { name: string; kind: string } => {
  const [kind, name] = reference.split("/", 2);
  return { name: name ?? kind, kind: suitebox.kind(kind)?.one ?? kind };
};

/** Go to a value: its field in the form of the item that holds it, or the item where it names no path (D7). */
function openField(item: string | null, path: string | null = null, tool: string | null = null): void {
  if (!item) return;
  if (path) void commands.execute("app:show-field", { item, path, ...(tool && { tool }) }).catch(() => undefined);
  else selectItem(item);
}

const time = (seconds: number): string =>
  new Date(seconds * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });

function StateMark({ status, count }: { status: string; count?: number }) {
  const shown = STATES[status] ?? { glyph: "•", word: status, tone: "muted" };
  return (
    <span className="np-State" data-tone={shown.tone} data-status={status}>
      <span aria-hidden="true">{shown.glyph}</span> {count !== undefined && `${count} `}
      {count !== undefined ? shown.word.toLowerCase() : shown.word}
    </span>
  );
}

/** How far a running entry is: a run's rung of its rungs, else a bar that moves while it runs, as a build's. */
function Progress({ entry }: { entry: Entry }) {
  const steps = entry.steps ?? null;
  const name = plainEntry(entry);
  return (
    <ProgressBar
      className="np-Progress"
      value={steps === null ? undefined : steps.done}
      minValue={0}
      maxValue={steps === null ? 100 : Math.max(steps.of, 1)}
      isIndeterminate={steps === null}
      valueLabel={steps === null ? undefined : `rung ${steps.done} of ${steps.of}`}
      aria-label={`Progress of ${name}`}
    >
      {({ percentage }) => (
        <>
          {steps !== null && (
            <span className="np-Muted np-Num">
              rung {steps.done} of {steps.of}
            </span>
          )}
          <span className="np-ProgressTrack" aria-hidden="true">
            {steps === null ? (
              <span className="np-ProgressFill" data-unknown />
            ) : (
              <span className="np-ProgressFill" style={{ width: `${percentage ?? 0}%` }} />
            )}
          </span>
        </>
      )}
    </ProgressBar>
  );
}

/** Whether an entry has ended: done, failed, blocked or dropped. */
const ended = (entry: Entry): boolean => entry.status !== "waiting" && entry.status !== "running";

const quietly = (write: Promise<unknown>): void => void write.catch(() => undefined);

/** Show a run's result in Analysis, its folder the shown run; a refusal is said in a notice. */
const showResult = (run: string): void =>
  void commands.execute("analysis:show-run", { run }).catch((error: unknown) => {
    if (!(error instanceof Stale)) notices.notify("frame", reasonOf(error));
  });

function QueueActions() {
  const { queue } = useFrame();
  const finished = queue.entries.some(ended);
  const going = queue.entries.some((entry) => !ended(entry));
  return (
    <div className="np-QueueActions">
      <Button
        className="np-Button np-Quiet"
        isDisabled={!finished}
        onPress={(event) => {
          // Pressed, the button is held or gone with the rows it cleared: the focus goes to the queue's tab, never
          // to the page (WCAG 2.2 2.4.3).
          event.target.closest(".np-Bottom")?.querySelector<HTMLElement>('[role="tab"][aria-selected="true"]')?.focus();
          quietly(store.write("clear-finished"));
        }}
      >
        Clear finished
      </Button>
      <Button
        className="np-Button np-Quiet"
        isDisabled={!going}
        onPress={() =>
          store.askFirst({
            title: "Cancel every entry?",
            text: "Waiting entries are dropped and running ones stopped.",
            action: "Cancel all",
            run: () => quietly(store.write("cancel-all")),
          })
        }
      >
        Cancel all…
      </Button>
    </div>
  );
}

function Queue() {
  const { queue } = useFrame();
  if (queue.entries.length === 0) return <p className="np-Empty">Nothing is queued.</p>;
  return (
    <>
      <QueueActions />
      <table className="np-Table">
        <thead>
          <tr>
            <th scope="col">State</th>
            <th scope="col">Entry</th>
            <th scope="col">Last news</th>
            <th scope="col">
              <span className="sr-only">Actions</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {queue.entries.map((entry) => (
            <tr key={entry.number} data-entry={entry.number}>
              <td>
                <StateMark status={stateOf(entry)} />
              </td>
              <td>
                <span className="np-Num np-Muted">{entry.number}.</span>{" "}
                {entry.item ? (
                  <Button
                    className="np-Link"
                    onPress={() =>
                      entry.tool
                        ? void commands
                            .execute("app:show-tool", { item: entry.item, tool: entry.tool, entry: entry.number })
                            .catch(() => openField(entry.item))
                        : openField(entry.item)
                    }
                    aria-label={`${plainEntry(entry)}: go to ${itemName(entry.item).name}`}
                  >
                    {plainEntry(entry)}
                  </Button>
                ) : (
                  plainEntry(entry)
                )}
                {entry.progress && <span className="np-Muted"> — {entry.progress}</span>}
                {entry.status === "running" && <Progress entry={entry} />}
              </td>
              <td className="np-Num np-Muted">{entry.time === null ? "" : <time>{time(entry.time)}</time>}</td>
              <td>
                {(entry.status === "waiting" || entry.status === "running") && (
                  <IconButton
                    icon={entry.status === "waiting" ? "remove" : "stop"}
                    name={`${entry.status === "waiting" ? "Drop" : "Stop"} ${plainEntry(entry)}`}
                    onPress={() => quietly(store.write("drop", { entry: entry.number }))}
                  />
                )}
                {entry.result && (
                  <Button
                    className="np-Button np-Quiet"
                    data-result={entry.number}
                    aria-label={`Show the result of ${plainEntry(entry)} in Analysis`}
                    onPress={() => showResult(entry.result)}
                  >
                    Result
                  </Button>
                )}
                {entry.status === "failed" && entry.again === true && (
                  <Button
                    className="np-Button np-Quiet"
                    data-retry={entry.number}
                    aria-label={`Retry ${plainEntry(entry)}`}
                    onPress={() => quietly(store.write("retry", { entry: entry.number }))}
                  >
                    Retry
                  </Button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

/** A log line in the queue's words: `Queued: Build charged-tube, up to the charge stage`, `Done: …`. */
const plainLine = ({ text, job }: Line): string => {
  const said = /^(queued|running|done|failed|cancelled) (.+)$/.exec(text);
  return said ? `${said[1].charAt(0).toUpperCase()}${said[1].slice(1)}: ${plainEntry({ label: said[2], job })}` : text;
};

/** An entry as the log's filter and the queue name it: its number, then its label in plain words. */
const entryName = (entry: Entry): string => `${entry.number}. ${plainEntry(entry)}`;

/** A log's line or a notice of this tab, as the log shows and copies it. */
type Said = Line | Notice;

/** A line's words after its time: its entry's number, then what it says in the queue's words. */
const saidText = (line: Said): string =>
  "owner" in line ? line.text : `${line.entry !== null ? `${line.entry}. ` : ""}${plainLine(line)}`;

/** A row of the log as words: its time, then what it says. */
const saidLine = (line: Said): string => `${time(line.time)} ${saidText(line)}`;

// A row's estimated height in pixels, a line of the panel's text; a row that wraps is measured as drawn.
const LOG_ROW_PX = 22;

function Log() {
  const { log, queue } = useFrame();
  const sent = useNotices();
  // The entry whose lines are shown, or "every" (REV-275's point 3: the log filtered by run).
  const [shown, setShown] = useState<string>("every");
  const [search, setSearch] = useState("");
  // Whether the list is scrolled to its end, where new lines keep it; scrolled up, it stays where it is.
  const atEnd = useRef(true);
  const [list, setList] = useState<HTMLDivElement | null>(null);
  const said = queue.entries.filter((entry) => log.some((line) => line.entry === entry.number));
  const picked = said.some((entry) => String(entry.number) === shown) ? shown : "every";
  const words = search.toLowerCase().split(/\s+/).filter(Boolean);
  // The server's lines and the tab's notices, in the order they were said; a filter by entry shows no notice.
  const lines: Said[] = (
    picked === "every"
      ? [...log, ...sent].sort((a, b) => a.time - b.time)
      : log.filter((line) => String(line.entry) === picked)
  ).filter((line) => words.every((word) => saidLine(line).toLowerCase().includes(word)));
  const last = lines.length === 0 ? "" : keyOf(lines[lines.length - 1]);
  useEffect(() => {
    if (list === null) return;
    const scrolled = (): void => {
      atEnd.current = list.scrollTop + list.clientHeight >= list.scrollHeight - LOG_ROW_PX / 2;
    };
    list.addEventListener("scroll", scrolled);
    return () => list.removeEventListener("scroll", scrolled);
  }, [list]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new last line scrolls a list kept at its end
  useLayoutEffect(() => {
    if (list !== null && atEnd.current) list.scrollTop = list.scrollHeight;
  }, [last, list]);
  if (log.length === 0 && sent.length === 0) return <p className="np-Empty">The log is empty.</p>;
  return (
    <div className="np-LogPane">
      <div className="np-LogFilter">
        {said.length > 1 && (
          <Select
            className="np-Select"
            selectedKey={picked}
            onSelectionChange={(key) => key !== null && setShown(String(key))}
            aria-label="Show the lines of"
          >
            <span className="np-Muted">Show</span>
            <Button className="np-Button np-SelectButton">
              <SelectValue />
              <span aria-hidden="true">▾</span>
            </Button>
            <Popover className="np-Popover">
              <ListBox className="np-ListBox">
                <ListBoxItem id="every" className="np-Option">
                  Every entry
                </ListBoxItem>
                {said.map((entry) => (
                  <ListBoxItem key={entry.number} id={String(entry.number)} className="np-Option">
                    {entryName(entry)}
                  </ListBoxItem>
                ))}
              </ListBox>
            </Popover>
          </Select>
        )}
        <SearchField className="np-LogSearch" value={search} onChange={setSearch} aria-label="Find in the log">
          <Input className="np-Input" placeholder="Find in the log" />
        </SearchField>
        <CopyButton text={lines.map(saidLine).join("\n")} name="Copy the lines shown" />
      </div>
      {/* The lines a search finds, counted as they change (WCAG 2.2 4.1.3). */}
      <p role="status" className="sr-only">
        {words.length === 0
          ? ""
          : `${lines.length === 0 ? "No" : lines.length} ${lines.length === 1 ? "line holds" : "lines hold"} the words typed.`}
      </p>
      <Virtualizer layout={ListLayout} layoutOptions={{ estimatedRowSize: LOG_ROW_PX }} shouldObserveItemSize>
        <GridList
          ref={setList}
          className="np-Log"
          aria-label="Log lines"
          items={lines.map((line) => ({ key: keyOf(line), line }))}
          renderEmptyState={() => <p className="np-Empty">No line holds the words typed.</p>}
        >
          {({ key, line }) => (
            <GridListItem id={key} className="np-LogLine" textValue={saidLine(line)}>
              <time className="np-Num np-Muted">{time(line.time)}</time> {saidText(line)}
              {"owner" in line && line.link && (
                <>
                  {" "}
                  <NoticeLink link={line.link} />
                </>
              )}
            </GridListItem>
          )}
        </GridList>
      </Virtualizer>
    </div>
  );
}

/** A row's key: a notice's and a line's numbers are counted apart. */
function keyOf(line: Said): string {
  return "owner" in line ? `notice-${line.id}` : `line-${line.number}`;
}

/** A problem's message without the file and the case path its line already names. */
const plainMessage = (problem: Problem): string => {
  let text = problem.message.replace(/^[^\s:]+\.ya?ml:\s*/, "");
  if (problem.path && text.startsWith(`${problem.path}: `)) text = text.slice(problem.path.length + 2);
  return text.charAt(0).toUpperCase() + text.slice(1);
};

function Problems() {
  const { problems } = useFrame();
  if (problems.length === 0)
    return (
      <p className="np-Empty">
        No problems: nothing is <Term id="blocked" />.
      </p>
    );
  return (
    <ul className="np-Problems" data-problems={problems.length}>
      {problems.map((problem) => {
        const item = problem.item ? itemName(problem.item) : null;
        return (
          <li key={`${problem.item}:${problem.path}:${problem.message}`} data-item={problem.item ?? ""}>
            <span className="np-Refused" aria-hidden="true">
              ✕
            </span>
            <span className="np-ProblemText">
              <span className="sr-only">Blocked:</span>
              {problem.item && (
                <Button
                  className="np-Link"
                  onPress={() => openField(problem.target ?? problem.item, problem.path, problem.tool)}
                  aria-label={`Go to ${problem.path ? labelOf(problem) : ""} in ${item?.name}`}
                >
                  {problem.path ? labelOf(problem) : item?.name}
                </Button>
              )}
              {item && <span className="np-Muted">{` ${item.name}, ${item.kind}`}</span>}
              <span>{plainMessage(problem)}</span>
            </span>
          </li>
        );
      })}
    </ul>
  );
}

function ChangeList({ changes }: { changes: ChangedItem[] }) {
  return (
    <div className="np-ChangeList">
      {changes.map((group) => {
        const item = itemName(group.item);
        return (
          <section key={group.item} aria-label={`${item.name}, ${item.kind}`}>
            <h3 className="np-ChangeHead">
              {item.name} <span className="np-Muted">{item.kind}</span>
            </h3>
            {group.changes === null ? (
              <p className="np-Muted np-ChangeRow">Not counted: blocked. See Problems.</p>
            ) : (
              <ul className="np-ChangeRows">
                {group.changes.map((change) => (
                  <li key={change.path} className="np-ChangeRow" data-path={change.path}>
                    <span className="np-Mark" data-changed={change.kind} aria-hidden="true">
                      {change.kind === "override" ? "◇" : "◆"}
                    </span>
                    <Button className="np-Link" onPress={() => openField(change.target, change.path, change.tool)}>
                      {labelOf(change)}
                    </Button>
                    <span className="np-Num">{change.value}</span>
                    <span className="np-Muted">
                      {change.kind === "override" ? "From model" : "Default"}{" "}
                      <span className="np-Num">{change.default}</span>
                    </span>
                    <IconButton
                      icon="reset"
                      name={`Reset ${labelOf(change)}`}
                      onPress={() => reset(group.item, change)}
                    />
                  </li>
                ))}
              </ul>
            )}
          </section>
        );
      })}
    </div>
  );
}

function ChangeTable({ changes }: { changes: ChangedItem[] }) {
  return (
    <table className="np-Table np-ChangeTable">
      <thead>
        <tr>
          <th scope="col">Field</th>
          <th scope="col">Case path</th>
          <th scope="col">Value set</th>
          <th scope="col">Default</th>
          <th scope="col">
            <span className="sr-only">Actions</span>
          </th>
        </tr>
      </thead>
      {changes.map((group) => {
        const item = itemName(group.item);
        return (
          <tbody key={group.item}>
            <tr>
              <th scope="rowgroup" colSpan={5} className="np-GroupRow">
                {item.name} <span className="np-Muted">{item.kind}</span>
              </th>
            </tr>
            {(group.changes ?? []).map((change) => (
              <tr key={change.path}>
                <td>
                  <span className="np-Mark" aria-hidden="true">
                    {change.kind === "override" ? "◇ " : "◆ "}
                  </span>
                  <Button className="np-Link" onPress={() => openField(change.target, change.path, change.tool)}>
                    {labelOf(change)}
                  </Button>
                </td>
                <td className="np-NameCell">
                  <span className="np-NameLine">
                    <code className="np-Name" title={change.path}>
                      {change.path}
                    </code>
                    <CopyButton text={change.path} name={`Copy the case path ${change.path}`} />
                  </span>
                </td>
                <td className="np-Num">{change.value}</td>
                <td className="np-Num np-Muted">
                  {change.kind === "override" && <span className="np-Muted">From model </span>}
                  {change.default}
                </td>
                <td>
                  <IconButton
                    icon="reset"
                    name={`Reset ${labelOf(change)}`}
                    onPress={() => reset(group.item, change)}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        );
      })}
    </table>
  );
}

function Changes() {
  const { changes, changedOnly } = useFrame();
  const [shape, setShape] = useState<"list" | "table">("list");
  if (changes.length === 0) return <p className="np-Empty">No value is changed from its default.</p>;
  return (
    <>
      <ToggleButton
        className="np-Button np-Quiet np-FilterToggle"
        isSelected={changedOnly}
        onChange={(on) => setChangedOnly(on)}
      >
        <span className="np-Mark" aria-hidden="true">
          ◆
        </span>{" "}
        Only these in the tree and the form
      </ToggleButton>
      <ToggleButtonGroup
        className="np-Segmented"
        aria-label="Show the changed values as"
        selectionMode="single"
        disallowEmptySelection
        selectedKeys={[shape]}
        onSelectionChange={(keys) => setShape([...keys][0] === "table" ? "table" : "list")}
      >
        <ToggleButton id="list" className="np-Segment">
          List
        </ToggleButton>
        <ToggleButton id="table" className="np-Segment">
          Table
        </ToggleButton>
      </ToggleButtonGroup>
      {shape === "list" ? <ChangeList changes={changes} /> : <ChangeTable changes={changes} />}
    </>
  );
}

/**
 * Reset a changed value to its default or its model's at once: Ctrl+Z brings the value back (WB-107). A refusal is
 * said in a notice.
 */
const reset = (item: string, change: NonNullable<ChangedItem["changes"]>[number]): void =>
  void store.write("reset", { item, path: change.path }).catch((error: unknown) => {
    if (!(error instanceof Stale)) notices.notify("frame", reasonOf(error));
  });

const PANELS: Partial<Record<BottomTab, ComponentType>> = {
  queue: Queue,
  requests: RequestsTab,
  log: Log,
  problems: Problems,
  changes: Changes,
};

/**
 * A plugin's tab's view, mounted in its panel once its kind is registered, as Analysis's tables are by the views'
 * own `views:table`; a refused read is said above it, as a view's panel says it.
 */
function TabView({ tab }: { tab: PluginTab }) {
  const host = useRef<HTMLDivElement>(null);
  const { kind } = tab.view;
  const [ready, setReady] = useState(() => workspace.hasKind(kind));
  const [reason, setReason] = useState<string | null>(null);
  const subject = JSON.stringify(tab.view.subject ?? {});
  useEffect(() => {
    setReady(workspace.hasKind(kind));
    return workspace.onKinds(() => setReady(workspace.hasKind(kind)));
  }, [kind]);
  useEffect(() => {
    if (!ready || host.current === null) return;
    setReason(null);
    return workspace.embed(host.current, "bottom", kind, JSON.parse(subject) as Record<string, string>, setReason);
  }, [ready, kind, subject]);
  return (
    <div className="np-View np-PanelView" data-view-kind={kind} data-bottom-tab={tab.id}>
      <p className="np-ViewRefusal" role="alert" hidden={reason === null}>
        {reason}
      </p>
      <div ref={host} className="np-ViewContent" />
    </div>
  );
}

/**
 * The queue's states, counted, each with its glyph and word. A blocked entry is counted once, among the problems
 * beside it, which list its refusal.
 */
function QueueSummary({ stage = false }: { stage?: boolean }) {
  const { queue } = useFrame();
  if (queue.entries.length === 0) return <span className="np-Muted">Queue empty</span>;
  const counts = Object.keys(STATES)
    .filter((status) => status !== "blocked")
    .map((status) => [status, queue.entries.filter((entry) => stateOf(entry) === status).length] as const)
    .filter(([, count]) => count > 0);
  if (counts.length === 0) return <span className="np-Muted">Queue idle</span>;
  // Each running entry's stage and rung, which the folded line carries (REV-275's point 3); the spoken status
  // leaves them out, so that a rung's move is not read aloud.
  const running = stage ? queue.entries.filter((entry) => entry.status === "running") : [];
  return (
    <span className="np-Summary">
      Queue:
      {counts.map(([status, count]) => (
        <StateMark key={status} status={status} count={count} />
      ))}
      {running.map((entry) => (
        <span key={entry.number} className="np-Muted np-Running" data-running={entry.number}>
          — {entryName(entry)}
          {entry.progress && `, ${entry.progress}`}
        </span>
      ))}
    </span>
  );
}

export function BottomPanel() {
  useBottomTabs();
  const { frame, problems, queue, requests, suite } = useFrame();
  const waiting = requests?.requests.length ?? 0;
  const pluginTabs = bottombox.of(suite);
  const listed: [BottomTab, string][] = [...TABS, ...pluginTabs.map((tab): [BottomTab, string] => [tab.id, tab.title])];
  // A tab saved that the shown suite does not list, as Analysis's in another suite, opens the queue; the saved tab
  // stands, so that the suite shown again opens it.
  const selected: BottomTab = listed.some(([id]) => id === frame.bottom_tab) ? frame.bottom_tab : "queue";
  // *Focus* folds the panel as it folds the panes.
  const folded = folds(frame).bottom;
  // A button that folds or opens the panel is drawn anew in its other state: the focus follows it there, or to
  // the tab that a count of the folded line opens, never to the page.
  const refocus = useRef<"fold" | "tab" | null>(null);
  const foldButton = useRef<HTMLButtonElement>(null);
  const section = useRef<HTMLElement>(null);
  // biome-ignore lint/correctness/useExhaustiveDependencies: the focus follows a fold or an opening alone
  useEffect(() => {
    const where = refocus.current;
    refocus.current = null;
    if (where === "fold") foldButton.current?.focus();
    else if (where === "tab") {
      // The tabs' collection draws its tabs a frame after the panel opens.
      let frames = 10;
      const focusTab = (): void => {
        const tab = section.current?.querySelector<HTMLElement>('[role="tab"][aria-selected="true"]');
        if (tab) tab.focus();
        else if (--frames > 0) requestAnimationFrame(focusTab);
      };
      focusTab();
    }
  }, [folded]);
  const show = (tab: BottomTab): void => setFrame({ bottom_folded: false, bottom_tab: tab });
  const fold = (
    <Button
      ref={foldButton}
      className="np-Button np-Quiet"
      aria-expanded={!folded}
      onPress={() => {
        refocus.current = "fold";
        setFrame({ bottom_folded: !folded });
      }}
    >
      <Icon name={folded ? "up" : "down"} size={14} />
      {folded ? "Show the panel" : "Hide the panel"}
    </Button>
  );
  return (
    <section
      ref={section}
      className="np-Bottom"
      data-region="bottom"
      data-folded={folded || undefined}
      aria-label="Queue, log and problems"
    >
      {/* The queue's state and the problems' count, said as they change, the panel folded or not: a sweep's points
          start and end too often to be counted aloud, so the counts are said once none waits or runs. */}
      <p role="status" className="sr-only">
        {queue.entries.some(({ status }) => status === "waiting" || status === "running") ? (
          "Queue running"
        ) : (
          <QueueSummary />
        )}
        , {problems.length} {problems.length === 1 ? "problem" : "problems"}
      </p>
      {folded ? (
        <div className="np-StatusLine">
          {fold}
          <QueueSummary stage />
          {waiting > 0 && (
            <Button
              className="np-Button np-Quiet"
              onPress={() => {
                refocus.current = "tab";
                show("requests");
              }}
            >
              {waiting} {waiting === 1 ? "request" : "requests"}
            </Button>
          )}
          <Button
            className="np-Button np-Quiet"
            onPress={() => {
              refocus.current = "tab";
              show("problems");
            }}
          >
            {problems.length > 0 && (
              <span className="np-Refused" aria-hidden="true">
                ✕
              </span>
            )}
            {problems.length} {problems.length === 1 ? "problem" : "problems"}
          </Button>
        </div>
      ) : (
        <Tabs className="np-BottomTabs" selectedKey={selected} onSelectionChange={(key) => show(key as BottomTab)}>
          <div className="np-StatusLine">
            <TabList aria-label="Bottom panel" className="np-TabList">
              {listed.map(([id, title]) => (
                <Tab key={id} id={id} className="np-Tab" {...ON_RELEASE}>
                  {title}
                  {id === "requests" && waiting > 0 && (
                    <span className="np-Badge" data-tone="muted">
                      {waiting}
                    </span>
                  )}
                  {id === "problems" && problems.length > 0 && <span className="np-Badge">{problems.length}</span>}
                </Tab>
              ))}
            </TabList>
            <span className="np-Spacer" />
            {fold}
          </div>
          {TABS.map(([id]) => {
            const Panel = PANELS[id];
            return (
              <TabPanel key={id} id={id} className="np-TabPanel">
                {Panel && <Panel />}
              </TabPanel>
            );
          })}
          {pluginTabs.map((tab) => (
            <TabPanel key={tab.id} id={tab.id} className="np-TabPanel">
              <TabView tab={tab} />
            </TabPanel>
          ))}
        </Tabs>
      )}
    </section>
  );
}
