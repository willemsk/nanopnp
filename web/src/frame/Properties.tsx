// The properties pane: one form, titled with what it belongs to (WB-67). With an item selected in the tree, the form
// of the tool selected under it, or of its suite's first, titled by item and tool (WB-75), and the active view's form
// where the view is that item's or no item's; with none, the active view's form where it gives one, else the shown
// suite's tools. A suite no plugin has moved yet shows its notice in the view area, not here. With nothing to set, as
// before a project opens or in a suite with no tools, the pane folds away and the views take its width.

import {
  createContext,
  type ReactNode,
  type RefObject,
  useContext,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import { state } from "../platform/state";
import { toolbox } from "../platform/tools";
import { workspace } from "../platform/workspace";
import type { Form, Note, Tool } from "../workbench-api";
import { ChangedOnlyNote, changedFields } from "./ChangedOnly";
import { SUITE_KINDS, SUITES, shownTool, suiteFor } from "./commands";
import { FormView } from "./Form";
import { PaneHead } from "./PaneHead";
import { KindIcon } from "./Rail";
import { useToolForm } from "./served";
import { useFrame } from "./store";

function useRedraw(): void {
  const [, tick] = useState(0);
  useEffect(() => {
    const again = () => tick((n) => n + 1);
    const stops = [workspace.onProperties(again), workspace.onLayout(again), toolbox.on(again)];
    return () => {
      for (const stop of stops) stop();
    };
  }, []);
}

// The pane's focused control in view: a focus given back without a scroll, as a closed palette or dialog gives
// it, lands in view, and the bottom panel opened under the pane leaves the focus in view.
const inView = (target: EventTarget | null): void => {
  if (target instanceof HTMLElement) (target.closest("label") ?? target).scrollIntoView({ block: "nearest" });
};

function useFocusInView(): RefObject<HTMLElement | null> {
  const pane = useRef<HTMLElement | null>(null);
  useEffect(() => {
    const element = pane.current;
    if (element === null) return;
    const kept = new ResizeObserver(() => {
      if (element.contains(document.activeElement)) inView(document.activeElement);
    });
    kept.observe(element);
    return () => kept.disconnect();
  }, []);
  return pane;
}

// The last control focused in the pane, with the field and the section it stood in. An action that removes its own
// control, as a note's *Undo* or a row's *Stop exposing*, a *Reset* that hides itself, or one that holds its own
// control, as *Build region* while its build runs, gives the focus to the field's control, else to the section's
// first, never to the page. One that selects another item, as *Save as variant*, gives it to the new tool's head.
let lastFocus: { element: Element; field: string | null; section: Element | null; tool: Element | null } | null = null;

const FOCUSABLE = "input:not([disabled]), button:not([disabled]), [tabindex='0']";

const remember = (target: EventTarget | null): void => {
  if (!(target instanceof HTMLElement)) return;
  lastFocus = {
    element: target,
    field: target.closest<HTMLElement>("[data-field]")?.dataset.field ?? null,
    section: target.closest(".np-FormSection"),
    tool: target.closest(".np-Tool"),
  };
};

function focusKept(pane: Element): void {
  const active = document.activeElement;
  const lost = active === null || active === document.body || active.matches(":disabled");
  const gone = lastFocus !== null && (!lastFocus.element.isConnected || lastFocus.element.matches(":disabled"));
  if (!lost || lastFocus === null || !gone) return;
  const { field, section, tool } = lastFocus;
  const inField = field === null ? null : pane.querySelector(`[data-field="${CSS.escape(field)}"]`);
  const place = [inField, section, tool].find((each) => each?.isConnected && each.querySelector(FOCUSABLE));
  if (place) {
    place.querySelector<HTMLElement>(FOCUSABLE)?.focus();
    return;
  }
  const head = pane.querySelector<HTMLElement>(".np-Tool .np-ToolHead");
  if (head === null) return;
  head.tabIndex = -1;
  head.focus();
}

const hasFields = (form: ReturnType<typeof workspace.properties>): boolean =>
  form?.sections.some((section) => section.fields.length > 0) === true;

// A form as the changed values' filter leaves it.
function Shown({ form, empty }: { form: ReturnType<typeof workspace.properties>; empty: string }) {
  const { changedOnly } = useFrame();
  return changedOnly ? (
    <FormView form={changedFields(form)} empty="No value here is changed." />
  ) : (
    <FormView form={form} empty={empty} />
  );
}

// The pane's one polite status: a note that appears or changes in a shown form after its first draw is said there,
// its tone, its title and its first line, as the answer of work that runs off the queue (WCAG 2.2's 4.1.3).
const Say = createContext<(words: string) => void>(() => undefined);

const TONE_WORDS: Record<Note["tone"], string> = {
  info: "Note",
  ok: "Passed",
  warning: "Warning",
  error: "Error",
};

// A sentence's mathematics is read as its source, without the signs that mark it.
const spoken = (text: string): string => text.replaceAll("$", "").trim();

/** A note as the pane's status says it: "Error: The outline fails 3 checks. The outline crosses itself: …". */
export function noteWords(note: Note): string {
  const parts = [note.title, note.lines[0]].filter((each): each is string => Boolean(each)).map(spoken);
  const said = parts.map((each) => (/[.:!?…]$/.test(each) ? each : `${each}.`)).join(" ");
  return `${TONE_WORDS[note.tone] ?? TONE_WORDS.info}: ${said}`;
}

const notesOf = (form: Form | null): Map<string, string> =>
  new Map(
    (form?.sections ?? []).flatMap((section, at) =>
      (section.notes ?? []).map((note) => [`${section.title ?? at}\n${note.id}`, noteWords(note)] as const),
    ),
  );

// Say the notes a form read again adds or changes; the form's first draw for its tool and item says nothing.
function useNotesSaid(found: ReturnType<typeof useToolForm>, of: string): void {
  const say = useContext(Say);
  const seen = useRef<{ of: string; notes: Map<string, string> } | null>(null);
  useEffect(() => {
    if (found === null || found.refusal !== null) return;
    const notes = notesOf(found.form);
    const before = seen.current;
    seen.current = { of, notes };
    if (before === null || before.of !== of) return;
    const fresh = [...notes].filter(([key, words]) => before.notes.get(key) !== words).map(([, words]) => words);
    if (fresh.length > 0) say(fresh.join(" "));
  }, [found, of, say]);
}

// A tool's form: its pane's, or what its plugin serves, with why a read was refused.
function ToolBody({ tool, item }: { tool: Tool; item: string | null }) {
  const found = useToolForm(tool, item);
  useNotesSaid(found, `${tool.id}\n${item ?? ""}`);
  // A form read again may grow above the focused field, as a note its write adds: the field stays in view.
  useLayoutEffect(() => {
    const pane = document.querySelector('[data-region="properties"]');
    if (found !== null && pane !== null) focusKept(pane);
    const focused = document.activeElement;
    if (found === null || !(focused instanceof HTMLElement) || !focused.closest('[data-region="properties"]')) return;
    (focused.closest("label") ?? focused).scrollIntoView({ block: "nearest" });
  }, [found]);
  if (found === null) return <p className="np-Empty">Reading {tool.title}…</p>;
  if (found.refusal !== null) {
    return (
      <p className="np-Refusal" role="alert">
        {found.refusal}
      </p>
    );
  }
  return <Shown form={found.form} empty="This tool has no values." />;
}

function Tools({ tools, item }: { tools: Tool[]; item: string | null }) {
  return (
    <>
      {tools.map((tool) => (
        <section key={tool.id} className="np-Tool" aria-label={tool.title} data-tool={tool.id}>
          <h3 className="np-ToolHead">{tool.title}</h3>
          <ToolBody tool={tool} item={item} />
        </section>
      ))}
    </>
  );
}

function ViewForm({ view, form }: { view: string | null; form: ReturnType<typeof workspace.properties> }) {
  return (
    <section className="np-Tool" aria-label={`${view}: properties`} data-follows="view">
      <p className="np-Follows">
        <span className="np-Muted">Active view</span> <strong>{view}</strong>
      </p>
      <Shown form={form} empty="" />
    </section>
  );
}

export function Properties({ head = true }: { head?: boolean }) {
  useRedraw();
  const pane = useFocusInView();
  const [said, setSaid] = useState("");
  const { suite, project } = useFrame();
  const selection = useSyncExternalStore((listener) => state.on("selection", listener), state.selection);
  const form = workspace.properties();
  const view = workspace.activeTitle();
  const viewItem = workspace.activeItem();
  const following = hasFields(form);
  const [kind, name] = selection?.split("/") ?? [];
  const item = name !== undefined && project?.items[kind]?.some((each) => each.name === name) ? selection : null;
  let body: ReactNode;
  let empty = false;
  if (item !== null) {
    const toolSuite = suiteFor(item);
    const tool = shownTool(item);
    const suiteTitle = SUITES.find((each) => each.id === toolSuite)?.title ?? toolSuite;
    const viewShown = following && (viewItem === null || viewItem === item);
    empty = tool === undefined && !viewShown;
    body = (
      <div data-follows="item" data-item={item}>
        <p className="np-Follows np-ItemHead">
          <KindIcon kind={kind} />
          <strong>{name}</strong>
        </p>
        {tool !== undefined ? (
          <Tools tools={[tool]} item={item} />
        ) : (
          !viewShown && <p className="np-Empty">{`${suiteTitle} has no tools yet.`}</p>
        )}
        {viewShown && <ViewForm view={view} form={form} />}
      </div>
    );
  } else if (following) {
    body = <ViewForm view={view} form={form} />;
  } else {
    const every = toolbox.of(suite);
    // A served tool's form is an item's: with none selected, the pane says where to find one.
    const tools = every.filter((each) => each.served === undefined || SUITE_KINDS[suite] === undefined);
    const title = SUITES.find((each) => each.id === suite)?.title ?? suite;
    empty = every.length === 0;
    body =
      every.length === 0 ? (
        <p className="np-Empty">{view ? `${view} has no values to set.` : `${title} has no tools yet.`}</p>
      ) : (
        <>
          {tools.length > 0 && <Tools tools={tools} item={null} />}
          {tools.length < every.length && (
            <p className="np-Empty">{`Select an item in the project tree to set its ${title} values.`}</p>
          )}
        </>
      );
  }
  return (
    <aside
      ref={pane}
      className="np-Properties"
      data-region="properties"
      data-empty={empty || undefined}
      aria-label="Properties"
      onFocus={(event) => {
        remember(event.target);
        inView(event.target);
      }}
    >
      {head && <PaneHead size="properties_px" title="Properties" />}
      <ChangedOnlyNote />
      <Say.Provider value={setSaid}>{body}</Say.Provider>
      <p className="sr-only" role="status" data-said="notes">
        {said}
      </p>
    </aside>
  );
}
