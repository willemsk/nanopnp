// The project tree (WB-132, WB-133). Under the project's name stand its studies; the one unfolded shows the three
// models it names, each with its tools across their suites, then its own rows: *Charge map*, over its pair of models,
// Study's tools and *Results*. A row pressed shows its suite at its tool; a model's own row the tool last shown for
// it, a study's its Overview. A model carries its changed and blocked marks under each study that names it, a link
// with the count of its studies where several share it, and a menu; the changed values' filter keeps a study that is
// changed or names a changed model. An installed plugin's kinds keep a branch each below, with their + and their
// items. The selected model that stands under no study has a row at the foot, and the last line counts the models no
// study uses (WB-137). A suite that serves its own tree shows it in place of this one (WB-54).

import {
  type ReactNode,
  type RefObject,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import {
  Button,
  Menu,
  MenuItem,
  MenuTrigger,
  Popover,
  Separator,
  Tooltip,
  TooltipTrigger,
  Tree,
  TreeItem,
  TreeItemContent,
} from "react-aria-components";
import { commands } from "../platform/commands";
import { STACKED } from "../platform/narrow";
import { notices } from "../platform/notices";
import { state } from "../platform/state";
import { suitebox } from "../platform/suites";
import { toolbox } from "../platform/tools";
import { treebox } from "../platform/trees";
import { reasonOf } from "../platform/words";
import type { ListedKind } from "../wire";
import type { Tool, ToolState } from "../workbench-api";
import { broken, NAME_BREAKS } from "./breaks";
import { ChangedOnlyNote } from "./ChangedOnly";
import { deleteModel, oneOf } from "./commands";
import { Icon } from "./icons";
import { useMedia } from "./media";
import { PaneHead } from "./PaneHead";
import { CHARGE_MAP, inNoStudy, OVERVIEW } from "./places";
import { copied, firstTool, StateMark, type States, useToolStates } from "./RowStates";
import { SuiteTree } from "./SuiteTree";
import { foldTree, showItem, shownTool, showTool, useSuites } from "./selecting";
import { type Item, type NamedModel, Stale, type StudyRow, store, unstarted, useFrame } from "./store";

/** The keys of the rows that are no item's: the project's name, the head of the foot's model, a study's *Results*. */
const ROOT = "project";
const FOOT = "in-no-study";
const RESULTS = "results:";

/** The kinds of model a study names, in the tree's order. */
const MODELS = ["molecular", "continuum", "physics"];

/** A tool row's key: its item's, then `#` and the tool's id. */
const toolKey = (item: string, tool: string): string => `${item}#${tool}`;

const splitItem = (item: string): [string, string] => {
  const slash = item.indexOf("/");
  return [item.slice(0, slash), item.slice(slash + 1)];
};

/** Run what a row asks of the server or of a plugin; its refusal is said in a notice. */
function asked(work: Promise<unknown>): void {
  void work.catch((error: unknown) => {
    if (!(error instanceof Stale)) notices.notify("frame", reasonOf(error));
  });
}

const run = (command: string, args?: Record<string, unknown>): void => asked(commands.execute(command, args));

/** The tools of the suites that edit a kind of item, in the bar's order; a suite's own tree holds its tools itself. */
const toolsOf = (kind: string): Tool[] =>
  suitebox
    .all()
    .filter((suite) => suite.kind === kind && treebox.of(suite.id).length === 0)
    .flatMap((suite) => toolbox.of(suite.id));

/** The tools with a row under an item; a model under a study has its *Charge map* among the study's own rows. */
const rowsOf = (kind: string, inStudy: boolean): Tool[] =>
  toolsOf(kind).filter((tool) => tool.id !== OVERVIEW && !(inStudy && tool.id === CHARGE_MAP));

/** An entry of a row's menu. */
interface Entry {
  id: string;
  label: string;
  run: () => void;
  held?: boolean;
}

/** The plugins' commands that list a kind of item, as entries of its rows' menus, each run with `{item}` (D8). */
const commandsOf = (kind: string, item: string): Entry[] =>
  commands.ofKind(kind).map((each) => ({
    id: `command:${each.id}`,
    label: each.label,
    run: () => run(each.id, { item }),
    held: !commands.enabled(each.id),
  }));

/** A plugin's managed item: *Clone…* and *Rename…* open the frame's dialog, and *Delete…* asks first (WB-110). */
const managing = (item: string): Entry[] => [
  { id: "clone", label: "Duplicate…", run: () => store.set({ dialog: "clone-model", opening: item }) },
  { id: "rename", label: "Rename…", run: () => store.set({ dialog: "rename-model", opening: item }) },
  { id: "delete", label: "Delete…", run: () => void deleteModel(item) },
];

const inLibrary = (item: string): Entry => ({
  id: "library",
  label: "Show in Library",
  run: () => run("library:show", { item }),
});

const changing = (study: string, kind: string): Entry => ({
  id: "change",
  label: "Change…",
  run: () => run("library:choose", { study, kind }),
});

const forking = (study: string, kind: string, source: string): Entry => ({
  id: "fork",
  label: "Copy for this study",
  run: () =>
    asked(
      store.write<{ select: string }>("fork-for-study", { study, kind }).then((made) => {
        copied(made.select, source);
        show(made.select);
      }),
    ),
});

/** Show an item at the tool last shown for it in this tab, else at its first row not held; a study at its Overview. */
function show(item: string): void {
  const [kind] = splitItem(item);
  const rows = kind === "study" ? toolsOf(kind).filter((tool) => tool.id === OVERVIEW) : rowsOf(kind, !inNoStudy(item));
  const last = store.get().shown[item];
  const tool = rows.find((each) => each.id === last) ?? firstTool(item, rows);
  if (tool === undefined) showItem(item);
  else showTool(item, tool.id);
}

/** Show what the row of a key stands for. */
function choose(key: string): void {
  if (key === ROOT) {
    run("study:project-map");
    return;
  }
  if (key.startsWith(RESULTS)) {
    store.set({ suite: "analysis" });
    return;
  }
  if (!key.includes("/")) return;
  const [item, tool] = key.split("#", 2);
  const { study } = store.get();
  if (tool === undefined) show(item);
  else if (tool === CHARGE_MAP && study !== null && !inNoStudy(item)) run("study:charge-map", { study });
  else showTool(item, tool);
  // A study's row unfolds more rows, which a folded tree would hide.
  if (tool !== undefined || splitItem(item)[0] !== "study") foldTree();
}

/** The tree's head in a frame of one column: a button that folds the tree to this line and unfolds it (WB-73). */
function TreeHead({ folded, button }: { folded: boolean; button: RefObject<HTMLButtonElement | null> }) {
  return (
    <Button
      ref={button}
      className="np-TreeHead"
      aria-expanded={!folded}
      data-expanded={!folded || undefined}
      onPress={() => store.set({ treeFolded: !folded })}
    >
      <span className="np-Chevron" aria-hidden="true">
        <Icon name="chevron" size={14} />
      </span>
      Project
    </Button>
  );
}

/** A name that breaks after a hyphen or an underscore, as at a space, and nowhere else, whole in its tooltip. */
function Name({ name }: { name: string }) {
  return (
    <span className="np-RowLabel" title={name}>
      {broken(name, NAME_BREAKS)}
    </span>
  );
}

/**
 * A row's menu. It opens by its button, and by a right-click on the row or Shift+F10 there, which the rail hands it as
 * `open`, and Shift+F10 as `byKey` too, which focuses its first entry.
 */
function RowMenu({
  item,
  name,
  entries,
  open,
  byKey,
  onOpenChange,
}: {
  item: string;
  name: string;
  entries: Entry[];
  open: boolean;
  byKey: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const own = entries.filter(({ id }) => !id.startsWith("command:"));
  const listed = entries.filter(({ id }) => id.startsWith("command:"));
  const drawn = ({ id, label }: Entry): ReactNode => (
    <MenuItem key={id} id={id} className="np-MenuItem" textValue={label}>
      {label}
    </MenuItem>
  );
  return (
    <MenuTrigger isOpen={open} onOpenChange={onOpenChange}>
      <span className="np-RowMenuPlace">
        <Button className="np-HeadAdd np-RowMenu" aria-label={`The menu of ${name}`} data-model-menu={item}>
          <Icon name="more" size={14} />
        </Button>
      </span>
      <Popover className="np-Popover" placement="bottom end">
        <Menu
          className="np-Menu"
          // Opened by Shift+F10, the menu's first entry takes the focus, as its button's Enter gives it.
          {...(open && byKey ? { autoFocus: "first" as const } : {})}
          aria-label={`The ${oneOf(splitItem(item)[0])} ${name}`}
          disabledKeys={entries.filter((each) => each.held).map((each) => each.id)}
          onAction={(key) => entries.find((each) => each.id === String(key))?.run()}
        >
          {own.map(drawn)}
          {own.length > 0 && listed.length > 0 && <Separator className="np-MenuSeparator" />}
          {listed.map(drawn)}
        </Menu>
      </Popover>
    </MenuTrigger>
  );
}

/**
 * The item whose row a right-click or Shift+F10 asks the menu of: the one its row's menu names, whether the event is
 * on the row's content or, from the keyboard, on the row itself; null where the row holds no menu.
 */
function rowItemOf(target: EventTarget | null): string | null {
  if (!(target instanceof Element)) return null;
  const row = target.closest('[role="row"]');
  return row?.querySelector<HTMLElement>(":scope [data-model-menu]")?.dataset.modelMenu ?? null;
}

/** A kind's icon, as the listing names it. */
export function KindIcon({ kind, size = 14 }: { kind: string; size?: number }) {
  return <Icon name={suitebox.kind(kind)?.icon ?? kind} size={size} className="np-KindIcon" />;
}

// The tools, trees and commands listed: the tree draws again as a plugin lists or removes one.
function useTools(): void {
  const [, tick] = useState(0);
  useEffect(() => toolbox.on(() => tick((n) => n + 1)), []);
  useEffect(() => treebox.on(() => tick((n) => n + 1)), []);
  useEffect(() => commands.onChange(() => tick((n) => n + 1)), []);
}

/** A row's +, which makes an item in the frame's dialog. */
function Add({ label, onPress }: { label: string; onPress: () => void }) {
  return (
    <TooltipTrigger delay={300}>
      <Button className="np-HeadAdd" aria-label={label} onPress={onPress}>
        <Icon name="add" size={14} />
      </Button>
      <Tooltip className="np-Tooltip" placement="end" offset={6}>
        {label}
      </Tooltip>
    </TooltipTrigger>
  );
}

function Chevron({ of }: { of: string }) {
  return (
    <Button slot="chevron" className="np-Chevron" aria-label={`Show or hide ${of}`}>
      <Icon name="chevron" size={14} />
    </Button>
  );
}

/** The chevron's place in a row with nothing under it, so that each level's icons stand in one column. */
const NoChevron = () => <span className="np-ChevronSlot" aria-hidden="true" />;

/** An item's marks: values changed from their defaults, and refused. */
function Marks({ item }: { item: Item | undefined }) {
  return (
    <>
      {item?.changed && (
        <span className="np-Mark" title="Values changed from their defaults">
          <span aria-hidden="true">◆</span>
          <span className="sr-only">, changed</span>
        </span>
      )}
      {item?.refused && (
        <span className="np-Refused" title="Blocked. See Problems.">
          <span aria-hidden="true">✕</span>
          <span className="sr-only">, blocked</span>
        </span>
      )}
    </>
  );
}

/** How a model stands in the project: a fork, and shared by how many studies; each a mark with its words. */
function Standing({ model }: { model: NamedModel }) {
  const shared = model.users !== null && model.users > 1;
  return (
    <>
      {model.fork && (
        <span className="np-Standing" data-fork="" title="Linked copy of another model">
          <Icon name="fork" size={12} />
          <span className="sr-only">, a linked copy</span>
        </span>
      )}
      {shared && (
        <span className="np-Standing" data-users={model.users} title={`Used by ${model.users} studies`}>
          <Icon name="shared" size={12} />
          <span aria-hidden="true">{model.users}</span>
          <span className="sr-only">, used by {model.users} studies</span>
        </span>
      )}
    </>
  );
}

/** A tool's row: its title, its count where it stands for several, and its state. */
function toolRow(item: string, tool: Tool, states: States, { icon, count }: { icon?: string; count?: number } = {}) {
  const found: ToolState | undefined = states[item]?.[tool.id];
  const [, name] = splitItem(item);
  const key = toolKey(item, tool.id);
  return (
    <TreeItem key={key} id={key} textValue={`${tool.title}, ${name}${found?.word ? `, ${found.word}` : ""}`}>
      <TreeItemContent>
        <span
          className="np-Row np-ToolRow"
          data-tool-row={key}
          data-state={found?.state}
          title={found?.word ? `${tool.title}: ${found.tip ?? found.word}` : undefined}
        >
          <NoChevron />
          {/* A model's tool has no icon of its own, and its name stands under the model's, set in (WB-83). */}
          {icon === undefined ? (
            <span className="np-IconSlot" aria-hidden="true" />
          ) : (
            <Icon name={icon} size={14} className="np-KindIcon" />
          )}
          <span className="np-RowLabel">{tool.title}</span>
          {count !== undefined && count > 0 && <span className="np-Count">{count}</span>}
          <StateMark found={found} />
        </span>
      </TreeItemContent>
    </TreeItem>
  );
}

/** The icon of a study's own row: the tree's for the sweep and the runs, else its suite's. */
const OWN_ROWS: Record<string, string> = { "study:sweep": "sweep", "study:runs": "run" };

export function Rail({ head = true, hidden = false }: { head?: boolean; hidden?: boolean }) {
  const pane = useRef<HTMLElement>(null);
  const headButton = useRef<HTMLButtonElement>(null);
  const stacked = useMedia(STACKED);
  useTools();
  useSuites();
  const { project, tree, marks, study: openStudy, changedOnly, suite, tool: chosen, treeFolded } = useFrame();
  const shut = stacked && treeFolded;
  const selection = useSyncExternalStore((listener) => state.on("selection", listener), state.selection);
  const treed = treebox.of(suite).length > 0;
  const plugins = suitebox.kinds().filter(({ kind }) => kind.includes(":"));
  const listed = Object.entries(project?.items ?? {});
  const states = useToolStates(
    treed || project?.name == null ? [] : ["study", ...MODELS, ...plugins.map(({ kind }) => kind)].flatMap(toolsOf),
    listed.flatMap(([kind, items]) => items.map((item) => `${kind}/${item.name}`)),
  );
  // Every branch and item is open but those the user closed; of the studies, the open one alone.
  const [closed, setClosed] = useState<Set<string>>(new Set());
  // The item whose row menu is open, by its button, a right-click or Shift+F10; Shift+F10 focuses its first entry.
  const [menuOf, setMenuOf] = useState<string | null>(null);
  const [menuByKey, setMenuByKey] = useState(false);
  const askMenu = (
    event: { target: EventTarget | null; preventDefault(): void; stopPropagation(): void },
    byKey = false,
  ): void => {
    const item = rowItemOf(event.target);
    if (item === null) return;
    event.preventDefault();
    event.stopPropagation();
    setMenuByKey(byKey);
    setMenuOf(item);
  };
  const menu = (item: string, name: string, entries: Entry[]): ReactNode =>
    entries.length > 0 && (
      <RowMenu
        item={item}
        name={name}
        entries={entries}
        open={menuOf === item}
        byKey={menuByKey}
        onOpenChange={(opened) => {
          setMenuByKey(false);
          setMenuOf(opened ? item : null);
        }}
      />
    );

  const itemOf = (item: string): Item | undefined => {
    const [kind, name] = splitItem(item);
    return project?.items[kind]?.find((each) => each.name === name);
  };
  // The changed values' filter keeps the items with a changed value (WB-36), and a study that names one.
  const kept = (item: string | null): boolean => !changedOnly || (item !== null && itemOf(item)?.changed === true);
  const keptStudy = ({ name, models }: StudyRow): boolean =>
    kept(`study/${name}`) || Object.values(models).some((model) => kept(model.item));
  const studies = (tree?.studies ?? []).filter(keptStudy);
  const foot = inNoStudy(selection) && kept(selection) ? selection : null;
  const branches = plugins.map((kind) => ({
    kind,
    items: (project?.items[kind.kind] ?? []).filter((item) => !changedOnly || item.changed),
  }));

  const open = studies.find(({ name }) => name === openStudy);
  const openable = [
    ...(open === undefined ? [] : Object.values(open.models).flatMap(({ item }) => (item === null ? [] : [item]))),
    ...branches.flatMap(({ kind, items }) => [kind.kind, ...items.map((item) => `${kind.kind}/${item.name}`)]),
    ...(foot === null ? [] : [FOOT, foot]),
  ];
  const expanded = [
    ...openable.filter((key) => !closed.has(key)),
    ...(open === undefined ? [] : [`study/${open.name}`]),
  ];
  const toggled = (now: Set<unknown>): void => {
    setClosed(new Set(openable.filter((key) => !now.has(key))));
    const opened = studies.map(({ name }) => name).filter((name) => now.has(`study/${name}`));
    const next = opened.find((name) => name !== openStudy) ?? opened[0] ?? null;
    if (next !== openStudy) store.set({ study: next });
  };

  // The row shown selected: the tool's the form shows, which for a study's Overview is the study's own.
  const selectedKey = ((): string | null => {
    if (selection === null) return null;
    const [kind] = splitItem(selection);
    const shown = shownTool(selection)?.id ?? chosen;
    const own = kind === "study" ? OVERVIEW : null;
    return shown !== null && shown !== own && toolsOf(kind).some((each) => each.id === shown)
      ? toolKey(selection, shown)
      : selection;
  })();

  // A pick folds the tree to its head, which then holds the focus that stood in the tree, and brings the form in sight.
  useLayoutEffect(() => {
    const [rail, button] = [pane.current, headButton.current];
    if (!shut || rail === null || button === null) return;
    const at = document.activeElement;
    if (at === null || at === document.body || (rail.contains(at) && at !== button))
      button.focus({ preventScroll: true });
    const form = document.querySelector("[data-region='properties']");
    const under = form?.checkVisibility() ? form.getBoundingClientRect().top : 0;
    if (rail.getBoundingClientRect().top < 0 || under > window.innerHeight / 2) rail.scrollIntoView({ block: "start" });
  }, [shut]);
  // A window widened shows the tree whole, and one narrowed again opens on it.
  useEffect(() => {
    if (!stacked && treeFolded) store.set({ treeFolded: false });
  }, [stacked, treeFolded]);

  // The row shown selected stays in view, whatever selected it: a link, *Back* or a view's tab. In one column the page
  // is what scrolls, and it opens at its top.
  const read = tree !== null;
  // biome-ignore lint/correctness/useExhaustiveDependencies: a tree read or shown again draws the row anew
  useEffect(() => {
    if (selectedKey === null || treed || stacked) return;
    const drawn = requestAnimationFrame(() =>
      document.querySelector('[data-project-tree] [aria-selected="true"]')?.scrollIntoView({ block: "nearest" }),
    );
    return () => cancelAnimationFrame(drawn);
  }, [selectedKey, treed, read, stacked]);

  /** A model's or a plugin's item's row, with its tools' rows under it. */
  const itemRow = (item: string, entries: Entry[], model?: NamedModel): ReactNode => {
    const [kind, name] = splitItem(item);
    const rows = rowsOf(kind, model !== undefined);
    const current = project?.current === item;
    return (
      <TreeItem key={item} id={item} textValue={name}>
        <TreeItemContent>
          <span className="np-Row" data-item={item} data-open={current || undefined}>
            {rows.length > 0 ? <Chevron of={`the tools of ${name}`} /> : <NoChevron />}
            <KindIcon kind={kind} />
            <Name name={name} />
            {current && <span className="sr-only">, open</span>}
            {model !== undefined && <Standing model={model} />}
            <Marks item={itemOf(item)} />
            {menu(item, name, entries)}
          </span>
        </TreeItemContent>
        {rows.map((tool) => toolRow(item, tool, states))}
      </TreeItem>
    );
  };

  /** A model a study names: its row, or the name of a file outside the project, which holds no tool. */
  const modelRow = (study: string, kind: string, model: NamedModel): ReactNode => {
    if (!kept(model.item)) return null;
    const own = [changing(study, kind)];
    if (model.item !== null) {
      own.push(forking(study, kind, model.item), inLibrary(model.item));
      return itemRow(model.item, [...own, ...commandsOf(kind, model.item)], model);
    }
    const id = `outside:${kind}`;
    return (
      <TreeItem key={id} id={id} textValue={model.name}>
        <TreeItemContent>
          <span className="np-Row np-Outside" data-outside={kind} title={`${model.name}: a file outside the project`}>
            <NoChevron />
            <KindIcon kind={kind} />
            <Name name={model.name} />
            {menu(`${kind}/${model.name}`, model.name, own)}
          </span>
        </TreeItemContent>
      </TreeItem>
    );
  };

  /** A study's row; the open one's models, and the study's own rows, stand under it. */
  const studyRow = (each: StudyRow): ReactNode => {
    const item = `study/${each.name}`;
    const said = marks.studies[each.name];
    const continuum = each.models.continuum?.item ?? null;
    const chargeMap = toolbox.get(CHARGE_MAP);
    const isOpen = each.name === openStudy;
    const entries: Entry[] = [
      { id: "clone", label: "Duplicate study…", run: () => run("app:clone-study", { study: each.name }) },
      { id: "delete", label: "Delete…", run: () => run("app:delete-study", { study: each.name }) },
      ...commandsOf("study", item),
    ];
    const results = suitebox.get("analysis");
    return (
      <TreeItem key={item} id={item} textValue={each.name} hasChildItems>
        <TreeItemContent>
          <span className="np-Row np-StudyRow" data-item={item} data-open={project?.current === item || undefined}>
            <Chevron of={`the contents of ${each.name}`} />
            <KindIcon kind="study" />
            <span className="np-StudyName">
              <Name name={each.name} />
              {said?.headline != null && (
                <span className="np-Headline" title={said.tip}>
                  {said.headline}
                </span>
              )}
            </span>
            {project?.current === item && <span className="sr-only">, open</span>}
            <Marks item={itemOf(item)} />
            {menu(item, each.name, entries)}
          </span>
        </TreeItemContent>
        {isOpen &&
          MODELS.map((kind) => (each.models[kind] === undefined ? null : modelRow(each.name, kind, each.models[kind])))}
        {isOpen &&
          continuum !== null &&
          chargeMap !== undefined &&
          // The state is of the map over the model's own pairing: with another pair, the study's has none.
          toolRow(continuum, chargeMap, each.paired ? states : {}, { icon: suitebox.get(chargeMap.suite)?.icon })}
        {isOpen &&
          rowsOf("study", true).map((tool) =>
            toolRow(item, tool, states, {
              icon: OWN_ROWS[tool.id] ?? suitebox.get(tool.suite)?.icon,
              count: tool.id === "study:runs" ? each.runs : undefined,
            }),
          )}
        {isOpen && results !== undefined && (
          <TreeItem key={`${RESULTS}${each.name}`} id={`${RESULTS}${each.name}`} textValue={`Results, ${each.name}`}>
            <TreeItemContent>
              <span className="np-Row np-ToolRow" data-results={each.name}>
                <NoChevron />
                <Icon name={results.icon} size={14} className="np-KindIcon" />
                <span className="np-RowLabel">Results</span>
              </span>
            </TreeItemContent>
          </TreeItem>
        )}
      </TreeItem>
    );
  };

  /** An installed plugin's kind: its head, whose + makes an item where the kind names a command, and its items. */
  const branch = ({ kind, title, one, add, managed }: ListedKind, items: Item[]): ReactNode => (
    <TreeItem key={kind} id={kind} textValue={title}>
      <TreeItemContent>
        <span className="np-Row np-RowHead">
          <Chevron of={title} />
          {title}
          <span className="np-Count">{items.length}</span>
          {add != null && <Add label={`New ${one}`} onPress={() => run(add, { kind })} />}
        </span>
      </TreeItemContent>
      {items.map(({ name }) => {
        const item = `${kind}/${name}`;
        return itemRow(item, [...(managed ? managing(item) : []), ...commandsOf(kind, item)]);
      })}
    </TreeItem>
  );

  return (
    <aside
      ref={pane}
      className="np-Rail"
      data-region="rail"
      aria-label="Project"
      hidden={hidden}
      data-shut={shut || undefined}
      onContextMenu={askMenu}
      onKeyDownCapture={(event) => {
        if (event.key === "F10" && event.shiftKey && !event.ctrlKey && !event.altKey && !event.metaKey)
          askMenu(event, true);
      }}
    >
      {head && <PaneHead size="rail_px" title={stacked ? <TreeHead folded={shut} button={headButton} /> : "Project"} />}
      {project?.name != null && <ChangedOnlyNote />}
      {project?.name == null ? (
        <p className="np-Empty">No project is open. Create or open one on the start page.</p>
      ) : treed ? (
        // A suite that serves its own tree shows it in place of the project's (WB-54).
        // Its own box scrolls, so that the pane's head stays in sight.
        <div className="np-RailScroll">
          <SuiteTree suite={suite} selection={selection} />
        </div>
      ) : (
        <>
          <div className="np-RailScroll">
            <Tree
              aria-label="Project tree"
              className="np-Tree"
              data-project-tree=""
              selectionMode="single"
              // A pointer opens a row on its release over it, not on the press (WCAG 2.5.2).
              shouldSelectOnPressUp
              // The selection is the frame's, never emptied here: Escape passes on, so it closes the drawer.
              escapeKeyBehavior="none"
              selectedKeys={selectedKey === null ? [] : [selectedKey]}
              expandedKeys={expanded}
              onExpandedChange={toggled}
              onSelectionChange={(keys) => {
                const [key] = [...keys];
                // A press on the selected row empties the selection: it shows that row's screen again.
                const id = key === undefined ? selectedKey : String(key);
                if (id !== null) choose(id);
              }}
            >
              <TreeItem id={ROOT} textValue={project.name}>
                <TreeItemContent>
                  <span className="np-Row np-RowHead np-RootRow" data-root="">
                    <Name name={project.name} />
                    <Add label="New study" onPress={() => run("app:new-study")} />
                  </span>
                </TreeItemContent>
              </TreeItem>
              {studies.map(studyRow)}
              {branches.map(({ kind, items }) => branch(kind, items))}
              {foot !== null && (
                <TreeItem key={FOOT} id={FOOT} textValue="In no study">
                  <TreeItemContent>
                    <span className="np-Row np-RowHead" data-in-no-study="">
                      <Chevron of="the model in no study" />
                      In no study
                    </span>
                  </TreeItemContent>
                  {itemRow(foot, [inLibrary(foot), ...commandsOf(splitItem(foot)[0], foot)])}
                </TreeItem>
              )}
            </Tree>
          </div>
          {tree !== null && <Foot unused={tree.unused} studies={tree.studies.length} fresh={unstarted(project)} />}
        </>
      )}
    </aside>
  );
}

/** The tree's last line: how many models no study uses, which it shows in the Library. */
function Foot({ unused, studies, fresh }: { unused: number | null; studies: number; fresh: boolean }) {
  // In a project with no study no model counts as unused, and the Library is where each is found.
  const node = studies === 0 ? "library/sources:project" : "library/use:unused";
  return (
    <>
      {studies === 0 && (
        <div className="np-NoStudy">
          <p className="np-Empty">No studies yet. Create one from a molecular, a continuum and a physics model.</p>
          <Button className="np-Button" data-next="" onPress={() => run(fresh ? "app:first-study" : "app:new-study")}>
            {fresh ? "Start from a structure" : "New study…"}
          </Button>
        </div>
      )}
      <div className="np-RailFoot">
        <Button className="np-Button np-Quiet" data-unused={unused ?? ""} onPress={() => run("library:show", { node })}>
          <Icon name="library" size={14} />
          <span className="np-RowLabel">{studies === 0 ? "Models" : "Unused models"}</span>
          {unused !== null && <span className="np-Count">{unused}</span>}
        </Button>
      </div>
    </>
  );
}
