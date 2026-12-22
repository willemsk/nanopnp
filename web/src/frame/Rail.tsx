// The project rail: the project's items by kind as a tree, the kinds as the listing declares them (D1, D2), each
// item with its kind's icon, its changed and blocked marks, and the open item marked; under each item of the shown
// suite's kind, a row per tool of the suite (WB-75); the head of each kind that names a command to make one holds a
// + that runs it, and each managed item's row a menu that clones, renames or deletes it (WB-110), followed by the
// plugins' commands that list its kind, the menu opened by a right-click or Shift+F10 too (D8). Folded, it is hidden,
// and the suites' bar shows its branches' counts and states (WB-103). A comparison is a Data node of Analysis's tree of
// results, not a project item (WB-54).

import { Fragment, useEffect, useState, useSyncExternalStore } from "react";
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
import { notices } from "../platform/notices";
import { server } from "../platform/server";
import { state } from "../platform/state";
import { suitebox } from "../platform/suites";
import { toolbox } from "../platform/tools";
import { treebox } from "../platform/trees";
import { reasonOf } from "../platform/words";
import { workspace } from "../platform/workspace";
import type { Command, Tool, ToolState } from "../workbench-api";
import { ChangedOnlyNote } from "./ChangedOnly";
import { selectItem, useSuites } from "./commands";
import { Icon } from "./icons";
import { PaneHead } from "./PaneHead";
import { SuiteTree } from "./SuiteTree";
import { Stale, store, useFrame } from "./store";

/** A kind of item as a sentence names one: `continuum model`; `item` for a kind not listed. */
export const oneOf = (kind: string): string => suitebox.kind(kind)?.one ?? "item";

/** A branch's +, where its kind names the command that makes one, run with `{kind}` (WB-110). */
function addOf(kind: string): { label: string; run: () => void } | undefined {
  const listed = suitebox.kind(kind);
  const add = listed?.add;
  if (listed === undefined || add == null) return undefined;
  return {
    label: `New ${listed.one}`,
    run: () => void commands.execute(add, { kind }).catch((error: unknown) => console.warn(error)),
  };
}

/**
 * Delete a model, asked first whatever the setting *Ask before resetting or quitting* says; a model the project uses
 * is refused before the question, its refusal naming what uses it (WB-110). Its views close once it is deleted.
 */
async function deleteModel(item: string): Promise<void> {
  const said = (error: unknown): void => {
    if (!(error instanceof Stale)) notices.notify("frame", reasonOf(error));
  };
  try {
    await store.write("delete-model", { item, check: true });
  } catch (error) {
    said(error);
    return;
  }
  const [kind, name] = [item.slice(0, item.indexOf("/")), item.slice(item.indexOf("/") + 1)];
  store.set({
    dialog: "confirm",
    asking: {
      title: `Delete the ${oneOf(kind)} ${name}?`,
      text: `Its file is removed from the project. Nothing in the project uses ${name}.`,
      action: "Delete",
      always: true,
      run: () =>
        store.write("delete-model", { item }).then(() => {
          workspace.forget(item);
          if (state.selection() === item) state.select(null);
        }, said),
    },
  });
}

/** The ids a row menu gives a plugin's command, apart from the host's own *Clone…*, *Rename…* and *Delete…*. */
const COMMAND = "command:";

/** A name that breaks after a hyphen or an underscore, as at a space, and nowhere else, whole in its tooltip. */
function Name({ name }: { name: string }) {
  const parts = name.split(/(?<=[-_])/);
  return (
    <span className="np-RowLabel" title={name}>
      {parts.map((part, at) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: a name's parts are its own, in their order
        <Fragment key={at}>
          {at > 0 && <wbr />}
          {part}
        </Fragment>
      ))}
    </span>
  );
}

/**
 * An item's row menu: for a managed item, *Clone…* and *Rename…*, which open the frame's dialog, and *Delete…*, which
 * asks first; then the commands of the plugins that list its kind, each run with `{item}` (D8). It opens by its
 * button, and by a right-click on the row or Shift+F10 there, which the rail hands it as `open`, and Shift+F10 as
 * `byKey` too, which focuses its first entry.
 */
function RowMenu({
  item,
  name,
  managed,
  listed,
  open,
  byKey,
  onOpenChange,
}: {
  item: string;
  name: string;
  managed: boolean;
  listed: Command[];
  open: boolean;
  byKey: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  return (
    <MenuTrigger isOpen={open} onOpenChange={onOpenChange}>
      <span className="np-RowMenuPlace">
        <Button
          className="np-HeadAdd np-RowMenu"
          aria-label={managed ? `Clone, rename or delete ${name}` : `The menu of ${name}`}
          data-model-menu={item}
        >
          <Icon name="more" size={14} />
        </Button>
      </span>
      <Popover className="np-Popover" placement="bottom end">
        <Menu
          className="np-Menu"
          // Opened by Shift+F10, the menu's first entry takes the focus, as its button's Enter gives it.
          {...(open && byKey ? { autoFocus: "first" as const } : {})}
          aria-label={`The ${oneOf(item.slice(0, item.indexOf("/")))} ${name}`}
          disabledKeys={listed.filter((each) => !commands.enabled(each.id)).map((each) => `${COMMAND}${each.id}`)}
          onAction={(key) => {
            const chosen = String(key);
            if (chosen === "clone") store.set({ dialog: "clone-model", opening: item });
            else if (chosen === "rename") store.set({ dialog: "rename-model", opening: item });
            else if (chosen === "delete") void deleteModel(item);
            else if (chosen.startsWith(COMMAND)) {
              void commands
                .execute(chosen.slice(COMMAND.length), { item })
                .catch((error: unknown) => notices.notify("frame", reasonOf(error)));
            }
          }}
        >
          {managed && (
            <MenuItem id="clone" className="np-MenuItem">
              Clone…
            </MenuItem>
          )}
          {managed && (
            <MenuItem id="rename" className="np-MenuItem">
              Rename…
            </MenuItem>
          )}
          {managed && (
            <MenuItem id="delete" className="np-MenuItem">
              Delete…
            </MenuItem>
          )}
          {managed && listed.length > 0 && <Separator className="np-MenuSeparator" />}
          {listed.map((each) => (
            <MenuItem key={each.id} id={`${COMMAND}${each.id}`} className="np-MenuItem" textValue={each.label}>
              {each.label}
            </MenuItem>
          ))}
        </Menu>
      </Popover>
    </MenuTrigger>
  );
}

/**
 * The item whose row a right-click or Shift+F10 asks the menu of: the row's own `data-item`, whether the event is on
 * the row's content or, from the keyboard, on the row itself; null where it is on no item's row.
 */
function rowItemOf(target: EventTarget | null): string | null {
  if (!(target instanceof Element)) return null;
  const row = target.closest('[role="row"]');
  const marked = target.closest<HTMLElement>("[data-item]") ?? row?.querySelector<HTMLElement>(":scope [data-item]");
  return marked?.dataset.item ?? null;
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

/** The glyph of each state a tool's row shows; a dash where the tool builds nothing. */
export const GLYPHS: Record<ToolState["state"], string> = {
  none: "–",
  empty: "○",
  building: "●",
  built: "✓",
  stale: "↻",
  blocked: "✕",
};

// The states the tree last read, by item and tool id, for the properties pane's footer, which reads none itself.
let shownStates: Record<string, Record<string, ToolState>> = {};
const statesHeard = new Set<() => void>();

/** A tool's state for an item as its row in the tree shows it; undefined where the tree shows no such row. */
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

/**
 * Each served tool's state for each item, by item and tool id, read from the tools' `served.states` and read again
 * on their topics; an item whose read is refused shows none.
 */
function useToolStates(tools: Tool[], items: string[]): Record<string, Record<string, ToolState>> {
  const [found, setFound] = useState<Record<string, Record<string, ToolState>>>({});
  const [revision, setRevision] = useState(0);
  const reads = [
    ...new Set(
      tools.flatMap((tool) =>
        tool.served?.states ? [`${toolbox.owner(tool.id) ?? tool.id.split(":")[0]}\n${tool.served.states}`] : [],
      ),
    ),
  ];
  const topics = [...new Set(tools.filter((tool) => tool.served?.states).flatMap((tool) => tool.topics ?? []))];
  const key = `${reads.join("\t")}\v${items.join("\t")}`;
  const heard = topics.join("\t");
  // biome-ignore lint/correctness/useExhaustiveDependencies: the topics are listened to by their names alone
  useEffect(() => {
    const again = (): void => setRevision((n) => n + 1);
    const stops = topics.map((topic) => server.on(topic, again));
    return () => {
      for (const stop of stops) stop();
    };
  }, [heard]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: the reads are named by their key alone
  useEffect(() => {
    let live = true;
    // One read a plugin answers every item's states; a read refused answers none.
    const each = reads.map(async (read) => {
      const [owner, name] = read.split("\n");
      try {
        return await server.read<Record<string, Record<string, ToolState>>>(owner, name);
      } catch {
        return {};
      }
    });
    Promise.all(each).then((answers) => {
      if (!live) return;
      const next: Record<string, Record<string, ToolState>> = {};
      for (const states of answers) {
        for (const item of items) {
          if (states[item]) next[item] = { ...next[item], ...states[item] };
        }
      }
      setFound(next);
      shownStates = next;
      for (const listener of [...statesHeard]) listener();
    });
    return () => {
      live = false;
    };
  }, [key, revision]);
  return found;
}

/** A tool's state on its row: the glyph, the word for a reader and in the tooltip, and a bar while it builds. */
function StateMark({ found }: { found: ToolState | undefined }) {
  if (found === undefined) return null;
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

/** A branch head's +, where its kind has one: an item is made in the frame's dialog, from the head of its branch. */
function adds(kind: string) {
  const add = addOf(kind);
  if (add === undefined) return null;
  return (
    <TooltipTrigger delay={300}>
      <Button className="np-HeadAdd" aria-label={add.label} onPress={add.run}>
        <Icon name="add" size={14} />
      </Button>
      <Tooltip className="np-Tooltip" placement="end" offset={6}>
        {add.label}
      </Tooltip>
    </TooltipTrigger>
  );
}

/** A tool row's key: its item's, then `#` and the tool's id. */
const toolKey = (item: string, tool: string): string => `${item}#${tool}`;

export function Rail({ head = true, hidden = false }: { head?: boolean; hidden?: boolean }) {
  useTools();
  useSuites();
  const { project, changedOnly, suite, tool } = useFrame();
  const kinds = suitebox.kinds();
  // The changed values' filter keeps the items with a changed value (WB-36).
  const itemsOf = (kind: string) => (project?.items[kind] ?? []).filter((item) => !changedOnly || item.changed);
  const selection = useSyncExternalStore((listener) => state.on("selection", listener), state.selection);
  const toolKind = suitebox.kindOf(suite);
  const tools = toolKind === undefined ? [] : toolbox.of(suite);
  const toolStates = useToolStates(
    tools,
    toolKind === undefined ? [] : itemsOf(toolKind).map((item) => `${toolKind}/${item.name}`),
  );
  // Every branch and item is open but those the user closed.
  const [closed, setClosed] = useState<Set<string>>(new Set());
  // The item whose row menu is open, by its button, a right-click or Shift+F10; Shift+F10 focuses its first entry.
  const [menuOf, setMenuOf] = useState<string | null>(null);
  const [menuByKey, setMenuByKey] = useState(false);
  const hasMenu = (item: string): boolean => {
    const kind = item.slice(0, item.indexOf("/"));
    return suitebox.kind(kind)?.managed === true || commands.ofKind(kind).length > 0;
  };
  const askMenu = (
    event: { target: EventTarget | null; preventDefault(): void; stopPropagation(): void },
    byKey = false,
  ): void => {
    const item = rowItemOf(event.target);
    if (item === null || !hasMenu(item)) return;
    event.preventDefault();
    event.stopPropagation();
    setMenuByKey(byKey);
    setMenuOf(item);
  };
  const keys = [
    ...kinds.map(({ kind }) => kind),
    ...kinds.flatMap(({ kind }) => itemsOf(kind).map((item) => `${kind}/${item.name}`)),
  ];
  const selected =
    selection === null
      ? []
      : tool !== null && selection.startsWith(`${toolKind}/`) && tools.some((each) => each.id === tool)
        ? [toolKey(selection, tool)]
        : [selection];
  return (
    <aside
      className="np-Rail"
      data-region="rail"
      aria-label="Project"
      hidden={hidden}
      onContextMenu={askMenu}
      onKeyDownCapture={(event) => {
        if (event.key === "F10" && event.shiftKey && !event.ctrlKey && !event.altKey && !event.metaKey)
          askMenu(event, true);
      }}
    >
      {head && <PaneHead size="rail_px" title={project?.name ?? "Project"} />}
      {project?.name != null && <ChangedOnlyNote />}
      {project?.name == null ? (
        <p className="np-Empty">No project is open. Start one in the view area.</p>
      ) : treebox.of(suite).length > 0 ? (
        // A suite that serves its own tree shows it in place of the project's items (WB-54).
        <SuiteTree suite={suite} selection={selection} />
      ) : (
        <Tree
          aria-label="Project items"
          className="np-Tree"
          selectionMode="single"
          // A pointer opens a row on its release over it, not on the press (WCAG 2.5.2).
          shouldSelectOnPressUp
          // The selection is the frame's, never emptied here: Escape passes on, so it closes the drawer.
          escapeKeyBehavior="none"
          selectedKeys={selected}
          expandedKeys={keys.filter((key) => !closed.has(key))}
          onExpandedChange={(open) => setClosed(new Set(keys.filter((key) => !open.has(key))))}
          onSelectionChange={(chosen) => {
            const [key] = [...chosen];
            const id = key === undefined ? null : String(key);
            if (id === null || !id.includes("/")) return;
            const [item, toolId = null] = id.split("#", 2);
            selectItem(item, toolId);
          }}
        >
          {kinds.map(({ kind, title, managed }) => {
            const listed = commands.ofKind(kind);
            return (
              <TreeItem key={kind} id={kind} textValue={title}>
                <TreeItemContent>
                  <span className="np-Row np-RowHead">
                    <Button slot="chevron" className="np-Chevron" aria-label={`Show or hide ${title}`}>
                      <Icon name="chevron" size={14} />
                    </Button>
                    {title}
                    <span className="np-Count">{itemsOf(kind).length}</span>
                    {adds(kind)}
                  </span>
                </TreeItemContent>
                {itemsOf(kind).map((item) => {
                  const id = `${kind}/${item.name}`;
                  const open = project.current === id;
                  const rows = kind === toolKind ? tools : [];
                  return (
                    <TreeItem key={id} id={id} textValue={item.name}>
                      <TreeItemContent>
                        <span className="np-Row" data-item={id} data-open={open || undefined}>
                          {rows.length > 0 ? (
                            <Button
                              slot="chevron"
                              className="np-Chevron"
                              aria-label={`Show or hide the tools of ${item.name}`}
                            >
                              <Icon name="chevron" size={14} />
                            </Button>
                          ) : (
                            // A row with nothing under it keeps the chevron's place, so that each level's icons
                            // stand in one column and the guide line hangs from them.
                            <span className="np-ChevronSlot" aria-hidden="true" />
                          )}
                          <KindIcon kind={kind} />
                          <Name name={item.name} />
                          {open && <span className="sr-only">, open</span>}
                          {item.changed && (
                            <span className="np-Mark" title="Values changed from their defaults">
                              <span aria-hidden="true">◆</span>
                              <span className="sr-only">, changed</span>
                            </span>
                          )}
                          {item.refused && (
                            <span className="np-Refused" title="Blocked: see Problems">
                              <span aria-hidden="true">✕</span>
                              <span className="sr-only">, blocked</span>
                            </span>
                          )}
                          {(managed || listed.length > 0) && (
                            <RowMenu
                              item={id}
                              name={item.name}
                              managed={managed}
                              listed={listed}
                              open={menuOf === id}
                              byKey={menuByKey}
                              onOpenChange={(opened) => {
                                setMenuByKey(false);
                                setMenuOf(opened ? id : null);
                              }}
                            />
                          )}
                        </span>
                      </TreeItemContent>
                      {rows.map((each) => {
                        const found = toolStates[id]?.[each.id];
                        return (
                          <TreeItem
                            key={toolKey(id, each.id)}
                            id={toolKey(id, each.id)}
                            textValue={`${each.title}, ${item.name}${found?.word ? `, ${found.word}` : ""}`}
                          >
                            <TreeItemContent>
                              <span
                                className="np-Row np-ToolRow"
                                data-tool-row={toolKey(id, each.id)}
                                data-state={found?.state}
                                title={found?.word ? `${each.title}: ${found.tip ?? found.word}` : undefined}
                              >
                                <span className="np-ChevronSlot" aria-hidden="true" />
                                <span className="np-RowLabel">{each.title}</span>
                                <StateMark found={found} />
                              </span>
                            </TreeItemContent>
                          </TreeItem>
                        );
                      })}
                    </TreeItem>
                  );
                })}
              </TreeItem>
            );
          })}
        </Tree>
      )}
    </aside>
  );
}
