// The properties pane: one form under one head (WB-67, WB-103). With an item selected in the tree, the form of the
// tool selected under it, or of its suite's first, headed `<icon> item › tool` (WB-75), or by the item alone where it is a node of a suite's own tree, and the active view's form
// where the view is that item's or no item's; a footer, the pane's last child, keeps the tool's main action and its
// checks' result in view below its settings. With none, the active view's form, headed by the view, where it gives
// one, else the shown suite's tools, headed by the suite. A suite no plugin has moved yet shows its notice in the
// view area, not here. With nothing to set, as before a project opens or in a suite with no tools, the pane folds
// away and the views take its width.

import {
  createContext,
  type Dispatch,
  type ReactNode,
  type RefObject,
  type SetStateAction,
  useCallback,
  useContext,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import { isStacked } from "../platform/narrow";
import { state } from "../platform/state";
import { suitebox } from "../platform/suites";
import { toolbox } from "../platform/tools";
import { isNode, treebox } from "../platform/trees";
import { inWords } from "../platform/words";
import { workspace } from "../platform/workspace";
import type { Action, Form, Note, Tool } from "../workbench-api";
import { ChangedOnlyNote, changedFields } from "./ChangedOnly";
import { FormView } from "./Form";
import { Actions } from "./FormAction";
import { FormNoteView } from "./FormNote";
import { Icon } from "./icons";
import { PaneHead } from "./PaneHead";
import { KindIcon } from "./Rail";
import { GLYPHS, marked, useRowState } from "./RowStates";
import { shownTool, showTool, suiteFor, useSuites } from "./selecting";
import { type ToolForm, useToolForm } from "./served";
import { type FrameState, store, useFrame } from "./store";

function useRedraw(): void {
  const [, tick] = useState(0);
  useEffect(() => {
    const again = () => tick((n) => n + 1);
    const stops = [workspace.onProperties(again), workspace.onLayout(again), toolbox.on(again), treebox.on(again)];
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

const viewsTop = (): number | null =>
  document.querySelector('[data-region="views"]')?.getBoundingClientRect().top ?? null;
const viewSection = (): boolean => document.querySelector('[data-region="properties"] [data-follows="view"]') !== null;

// Where the frame stacks, a press in a view that adds the view's section above it, or takes it away, leaves the
// views where they stood on the screen, so that a drag begun there goes on. No other change of the pane scrolls.
function useViewsHeld(): RefObject<boolean> {
  const pressed = useRef(false);
  const stood = useRef<{ top: number; section: boolean } | null>(null);
  useEffect(() => {
    const press = (event: Event): void => {
      pressed.current = event.target instanceof Element && event.target.closest('[data-region="views"]') !== null;
    };
    const release = (): void => {
      pressed.current = false;
    };
    const ends = ["pointerup", "pointercancel", "keyup"];
    for (const name of ["pointerdown", "keydown"]) document.addEventListener(name, press, true);
    for (const name of ends) document.addEventListener(name, release, true);
    // Heard before the pane is drawn again.
    const stop = workspace.onProperties(() => {
      const top = viewsTop();
      if (!pressed.current || stood.current !== null || top === null || !isStacked()) return;
      stood.current = { top, section: viewSection() };
    });
    return () => {
      for (const name of ["pointerdown", "keydown"]) document.removeEventListener(name, press, true);
      for (const name of ends) document.removeEventListener(name, release, true);
      stop();
    };
  }, []);
  useLayoutEffect(() => {
    const before = stood.current;
    if (before === null) return;
    stood.current = null;
    const top = viewsTop();
    if (top === null || before.section === viewSection()) return;
    window.scrollBy({ top: top - before.top, behavior: "instant" });
  });
  return pressed;
}

// The last control focused in the pane, with the field and the section it stood in. An action that removes its own
// control, as a note's *Undo* or a row's *Stop exposing*, a *Reset* that hides itself, or one that holds its own
// control, as *Build region* while its build runs, gives the focus to the field's control, else to the section's
// first, never to the page. One that selects another item, as *Save as variant*, gives it to the new tool's head.
let lastFocus: { element: Element; field: string | null; section: Element | null; tool: Element | null } | null = null;

const FOCUSABLE = "input:not([disabled]), button:not([disabled]):not([data-info] *), [tabindex='0']";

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
  const head = pane.querySelector<HTMLElement>(".np-PaneHead");
  if (head === null) return;
  head.tabIndex = -1;
  head.focus();
}

const hasFields = (form: ReturnType<typeof workspace.properties>): boolean =>
  form?.sections.some(
    (section) =>
      section.fields.length > 0 ||
      (section.tables?.length ?? 0) > 0 ||
      (section.notes?.length ?? 0) > 0 ||
      (section.actions?.length ?? 0) > 0,
  ) === true;

// A form as the changed values' filter leaves it.
function Shown({ form, empty, of }: { form: ReturnType<typeof workspace.properties>; empty: string; of?: string }) {
  const { changedOnly } = useFrame();
  return changedOnly ? (
    <FormView form={changedFields(form)} empty="No changed values here." of={of} />
  ) : (
    <FormView form={form} empty={empty} of={of} />
  );
}

// The pane's one polite status: a note that appears or changes in a shown form after its first draw is said there,
// its tone, its title and its first line, as the answer of work that runs off the queue (WCAG 2.2's 4.1.3). A note
// marked quiet, as a run's progress, changes too often to be said, and is read where it stands.
const Say = createContext<Dispatch<SetStateAction<string>>>(() => undefined);

const TONE_WORDS: Record<Note["tone"], string> = {
  info: "Note",
  ok: "Passed",
  warning: "Warning",
  error: "Error",
};

// A sentence's mathematics is read as its source, without the signs that mark it.
const spoken = (text: string): string => text.replaceAll("$", "").trim();

/** A note as the pane's status says it: "Error: 3 failed checks. The outline crosses itself: …". */
function noteWords(note: Note): string {
  const parts = [note.title, note.lines[0]].filter((each): each is string => Boolean(each)).map(spoken);
  const said = parts.map((each) => (/[.:!?…]$/.test(each) ? each : `${each}.`)).join(" ");
  return `${TONE_WORDS[note.tone] ?? TONE_WORDS.info}: ${said}`;
}

const notesOf = (form: Form | null): Map<string, string> =>
  new Map(
    (form?.sections ?? []).flatMap((section, at) =>
      (section.notes ?? [])
        .filter((note) => !note.quiet)
        .map((note) => [`${section.title ?? at}\n${note.id}`, noteWords(note)] as const),
    ),
  );

// Say the notes a form read again adds or changes; the form's first draw for its tool and item says nothing. The
// status is emptied where a note it said leaves the form, and where the form becomes another tool's or item's: it then
// holds no note that has gone, and one that comes back is said again.
function useNotesSaid(found: ReturnType<typeof useToolForm>, of: string): void {
  const say = useContext(Say);
  const seen = useRef<{ of: string; notes: Map<string, string> } | null>(null);
  const last = useRef<{ keys: string[]; words: string }>({ keys: [], words: "" });
  // What another section of the pane said since stays.
  const unsay = useCallback(() => say((now) => (now === last.current.words ? "" : now)), [say]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: run as the form becomes another tool's or item's
  useEffect(() => unsay, [of, unsay]);
  useEffect(() => {
    if (found === null) return;
    if (found.refusal !== null) {
      unsay();
      // What the status said is gone from the pane with the form, and is said again as it comes back.
      for (const key of last.current.keys) seen.current?.notes.delete(key);
      return;
    }
    const notes = notesOf(found.form);
    const before = seen.current;
    seen.current = { of, notes };
    if (before === null || before.of !== of) return;
    const fresh = [...notes].filter(([key, words]) => before.notes.get(key) !== words);
    if (fresh.length > 0) {
      last.current = { keys: fresh.map(([key]) => key), words: fresh.map(([, words]) => words).join(" ") };
      say(last.current.words);
    } else if (last.current.keys.some((key) => !notes.has(key))) unsay();
  }, [found, of, say, unsay]);
}

/**
 * The form less what the footer holds: its first `primary` action with the first marked `beside` it, and its notes
 * marked `verdict`. An action to stand beside none stays in the form.
 */
function footerOf(form: Form | null): { actions: Action[]; verdicts: Note[]; rest: Form | null } {
  if (form === null) return { actions: [], verdicts: [], rest: null };
  const every = form.sections.flatMap((section) => section.actions ?? []);
  const primary = every.find((action) => action.primary);
  const beside = primary && every.find((action) => action.beside && action !== primary);
  const actions = [primary, beside].filter((action) => action !== undefined);
  const verdicts = form.sections.flatMap((section) => section.notes ?? []).filter((note) => note.verdict);
  const rest = {
    ...form,
    sections: form.sections.map((section) => ({
      ...section,
      notes: section.notes?.filter((note) => !note.verdict),
      actions: section.actions?.filter((action) => !actions.includes(action)),
    })),
  };
  return { actions, verdicts, rest };
}

// A tool's form as read: what its plugin serves, or why its read was refused.
function ToolBody({ tool, found }: { tool: Tool; found: ToolForm | null }) {
  // A form read again may grow above the focused field, as a note its write adds: the field stays in view.
  useLayoutEffect(() => {
    const pane = document.querySelector('[data-region="properties"]');
    if (found !== null && pane !== null) focusKept(pane);
    const focused = document.activeElement;
    if (found === null || !(focused instanceof HTMLElement) || !focused.closest('[data-region="properties"]')) return;
    (focused.closest("label") ?? focused).scrollIntoView({ block: "nearest" });
  }, [found]);
  if (found === null) return <p className="np-Empty">Loading {tool.title}…</p>;
  if (found.refusal !== null) {
    return (
      <p className="np-Refusal" role="alert">
        {found.refusal}
      </p>
    );
  }
  return <Shown form={found.form} empty="This tool has no values." />;
}

// A tool of a suite with no item selected: its form whole, titled where the pane lists more than one.
function ToolSection({ tool, titled }: { tool: Tool; titled: boolean }) {
  const found = useToolForm(tool, null);
  useNotesSaid(found, `${tool.id}\n`);
  return (
    <section className="np-Tool" aria-label={tool.title} data-tool={tool.id}>
      {titled && <h3 className="np-ToolHead">{tool.title}</h3>}
      <ToolBody tool={tool} found={found} />
    </section>
  );
}

/**
 * The pane keeps the footer's height as its scroll padding, so that a field reached by Tab scrolls clear of the footer
 * rather than under it (WCAG 2.2's 2.4.11). A footer that grows under the focused field, as an edit's note does once
 * *Edit* has given the focus to the edit's name, scrolls that field clear again.
 */
function footerKept(footer: HTMLDivElement | null): (() => void) | undefined {
  const pane = footer?.parentElement;
  if (!footer || !pane) return undefined;
  const kept = new ResizeObserver(() => {
    pane.style.setProperty("--footer-height", `${footer.offsetHeight}px`);
    const active = document.activeElement;
    if (pane.contains(active) && !footer.contains(active)) inView(active);
  });
  kept.observe(footer);
  return () => {
    kept.disconnect();
    pane.style.removeProperty("--footer-height");
  };
}

/**
 * The footer under an item's tool (WB-103): the tool's checks' result, each note its suite marks `verdict`, two lines
 * shown and the rest under *Details*, else the tool's state as its row in the tree shows it; then its main action,
 * and the one the form puts beside it. Where one reason holds both, it is said once under them, and with each button to
 * a reader.
 */
function Footer({ tool, item, found }: { tool: Tool; item: string; found: ToolForm | null }) {
  const { actions, verdicts } = footerOf(found?.refusal === null ? found.form : null);
  const state = useRowState(item, tool.id);
  if (actions.length === 0 && verdicts.length === 0 && !marked(state)) return null;
  const reason = actions.length > 1 && actions.every((each) => each.held === actions[0].held) ? actions[0].held : null;
  return (
    <div className="np-Footer" data-tool={tool.id} ref={footerKept}>
      {verdicts.length > 0
        ? verdicts.map((note) => <FormNoteView key={note.id} note={note} shown={2} />)
        : marked(state) && (
            <p className="np-FooterState" data-state={state.state} title={state.tip ?? undefined}>
              <span className="np-ToolState" data-state={state.state} aria-hidden="true">
                {GLYPHS[state.state]}
              </span>{" "}
              {state.word}
            </p>
          )}
      <Actions actions={actions} quiet={reason ? new Set(actions.map((each) => each.id)) : undefined} />
      {reason && (
        <p className="np-Held" aria-hidden="true">
          {reason}
        </p>
      )}
    </div>
  );
}

// An item's tool: its form less the footer's parts, the active view's form where it follows, then the footer.
function ItemTool({ tool, item, view }: { tool: Tool; item: string; view: ReactNode }) {
  const found = useToolForm(tool, item);
  useNotesSaid(found, `${tool.id}\n${item}`);
  const shown = found?.refusal === null ? { ...found, form: footerOf(found.form).rest } : found;
  return (
    <>
      <section className="np-Tool" aria-label={tool.title} data-tool={tool.id}>
        <ToolBody tool={tool} found={shown} />
      </section>
      {view}
      <Footer tool={tool} item={item} found={found} />
    </>
  );
}

/**
 * Over any tool's form of a model several studies use: which they are, the count of finished runs an edit leaves out
 * of date, and *Copy for this study*, which gives the study unfolded a fork of its own, shown at the same tool
 * (WB-136, WB-139). The studies of the forks that follow the model count, since an edit reaches them; one that names
 * a fork alone is offered none.
 */
function SharedNote({ item, tool }: { item: string; tool: Tool }) {
  const { marks, tree, study } = useFrame();
  const mark = marks.models[item];
  if (mark === undefined || mark.studies.length < 2) return null;
  const [kind = ""] = item.split("/");
  const naming = (name: string | null): boolean =>
    tree?.studies.find((each) => each.name === name)?.models[kind]?.item === item;
  const forked = mark.studies.some((each) => !naming(each));
  const offered = study !== null && naming(study);
  const [all, them] = mark.studies.length === 2 ? ["both", "both"] : ["all", "all of them"];
  const uses = forked ? "use this model or a linked copy of it" : `${all} use this model`;
  const said = [
    `${inWords(mark.studies)} ${uses}, so an edit here changes ${them}.`,
    mark.runs === 0
      ? ""
      : mark.runs === 1
        ? "Their 1 finished run would then no longer match the model."
        : `Their ${mark.runs} finished runs, including sweep points, would then no longer match the model.`,
    offered ? "To change this study alone, copy the model first." : "",
  ];
  const note: Note = {
    id: "shared",
    tone: "info",
    title: `Shared by ${mark.studies.length} studies`,
    lines: [said.filter((each) => each !== "").join(" ")],
    actions: offered
      ? [
          {
            id: "fork-for-study",
            label: "Copy for this study",
            run: async () => {
              const made = await store.write<{ select: string }>("fork-for-study", { study, kind });
              showTool(made.select, tool.id);
            },
          },
        ]
      : [],
  };
  return <FormNoteView note={note} />;
}

function ViewForm({
  view,
  form,
  labelled,
}: {
  view: string | null;
  form: ReturnType<typeof workspace.properties>;
  labelled: boolean;
}) {
  return (
    <section className="np-Tool" aria-label={`${view}: properties`} data-follows="view">
      {labelled && (
        <p className="np-Follows">
          <span className="np-Muted">Active view</span> <strong>{view}</strong>
        </p>
      )}
      <Shown form={form} empty="" of={workspace.activeView() ?? ""} />
    </section>
  );
}

const MODELS = ["molecular", "continuum", "physics"];

/** What the pane says where none of a suite's forms is shown, by what there is to select. */
function emptied(project: FrameState["project"], suite: string, treed: boolean, suiteTitle: string): string {
  if (project?.name == null) return "No project is open. Create or open one to set its values.";
  // A suite's own tree has entries in a project with no models too, as the Library's built-in ones.
  if (treed) return `No entry is selected. Select an entry in the ${suiteTitle} tree to see its values.`;
  // A plugin's suite may edit another kind of item, which needs no model.
  const kind = suitebox.kindOf(suite) ?? "study";
  if ([...MODELS, "study"].includes(kind) && MODELS.every((each) => !project.items[each]?.length)) {
    return "The project has no models yet. Create one to set its values.";
  }
  return `No item is selected. Select an item in the project tree to set its ${suiteTitle} values.`;
}

export function Properties({ head = true, hidden = false }: { head?: boolean; hidden?: boolean }) {
  useSuites();
  useRedraw();
  const pressed = useViewsHeld();
  const pane = useFocusInView();
  // A box of the view's form goes with its view: where a key brought another forward, the focus stays in the pane. A
  // press takes it where it lands, and a focus given here would scroll the page under it.
  const activeView = workspace.activeView();
  // biome-ignore lint/correctness/useExhaustiveDependencies: run as another view becomes the active one
  useLayoutEffect(() => {
    if (!pressed.current && pane.current !== null) focusKept(pane.current);
  }, [activeView]);
  const [said, setSaid] = useState("");
  const { suite, project } = useFrame();
  const selection = useSyncExternalStore((listener) => state.on("selection", listener), state.selection);
  const form = workspace.properties();
  const view = workspace.activeTitle();
  const viewItem = workspace.activeItem();
  const following = hasFields(form);
  // A node of the shown suite's tree is taken as an item is, with its own label, icon and tool. A suite drawn as its
  // own tree takes no project item: one selected in another suite is not its.
  const treed = treebox.of(suite).length > 0;
  const node = isNode(selection) && selection !== null && treed ? treebox.node(selection) : undefined;
  const [kind, name] = node !== undefined ? [node.icon ?? "", node.label] : (selection?.split("/") ?? []);
  const listed = !treed && name !== undefined && project?.items[kind]?.some((each) => each.name === name);
  const item = node !== undefined || listed ? selection : null;
  const suiteTitle = suitebox.get(suite)?.title ?? suite;
  let title: ReactNode;
  let body: ReactNode;
  let empty = false;
  if (item !== null) {
    const toolSuite = suiteFor(item);
    const tool = shownTool(item);
    const itemSuite = suitebox.get(toolSuite)?.title ?? toolSuite;
    const viewShown = following && (viewItem === null || viewItem === item);
    const viewForm = viewShown && <ViewForm view={view} form={form} labelled={tool !== undefined} />;
    empty = tool === undefined && !viewShown;
    const headTool = node === undefined ? tool : undefined;
    title = (
      // The head is one line (WB-103): a part it cuts stands whole in its title, as a cut tab's name does. A node of a
      // suite's own tree has one form, so its head names it alone.
      <span className="np-HeadItem" title={headTool === undefined ? name : `${name} › ${headTool.title}`}>
        {node === undefined ? <KindIcon kind={kind} /> : kind && <Icon name={kind} size={14} className="np-KindIcon" />}
        <span className="np-HeadName">{name}</span>
        {headTool !== undefined && (
          <>
            <span className="np-HeadSep" aria-hidden="true">
              ›
            </span>
            <span className="sr-only">, </span>
            <span className="np-HeadName">{headTool.title}</span>
          </>
        )}
      </span>
    );
    body =
      tool !== undefined ? (
        <>
          {node === undefined && <SharedNote item={item} tool={tool} />}
          <ItemTool key={tool.id} tool={tool} item={item} view={viewForm} />
        </>
      ) : (
        <>
          {!viewShown && <p className="np-Empty">{`${itemSuite} has no tools yet.`}</p>}
          {viewForm}
        </>
      );
  } else if (following) {
    title = view ?? suiteTitle;
    body = <ViewForm view={view} form={form} labelled={false} />;
  } else {
    const every = toolbox.of(suite);
    // A served tool's form is an item's: with none selected, the pane says where to find one.
    const tools = every.filter((each) => each.served === undefined || (suitebox.kindOf(suite) === undefined && !treed));
    title = suiteTitle;
    empty = every.length === 0;
    body =
      every.length === 0 ? (
        <p className="np-Empty">{view ? `${view} has no values to set.` : `${suiteTitle} has no tools yet.`}</p>
      ) : (
        <>
          {tools.map((tool) => (
            <ToolSection key={tool.id} tool={tool} titled={tools.length > 1} />
          ))}
          {tools.length < every.length && !(treed && treebox.emptyOf(suite).length > 0) && (
            <p className="np-Empty">{emptied(project, suite, treed, suiteTitle)}</p>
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
      hidden={hidden}
      onFocus={(event) => {
        remember(event.target);
        inView(event.target);
      }}
    >
      {head && <PaneHead size="properties_px" title={title} />}
      <ChangedOnlyNote />
      <p className="sr-only" role="status" data-said="notes">
        {said}
      </p>
      <Say.Provider value={setSaid}>{body}</Say.Provider>
    </aside>
  );
}
