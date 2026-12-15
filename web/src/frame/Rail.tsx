// The project rail: the project's items by kind as a tree, each with its kind's icon, its changed and
// blocked marks, and the open item marked; under each item of the shown suite's kind, a row per tool of the
// suite (WB-75); the heads of Studies, Continuum models and Physics models hold a + that opens the frame's dialog
// making one, and each model's row a menu that clones, renames or deletes it (WB-110). Folded, it is hidden, and the
// suites' bar shows its branches' counts and states (WB-103). A comparison is a Data node of Analysis's tree of
// results, not a project item (WB-54).

import { useEffect, useState, useSyncExternalStore } from "react";
import {
  Button,
  Menu,
  MenuItem,
  MenuTrigger,
  Popover,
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
import { toolbox } from "../platform/tools";
import { treebox } from "../platform/trees";
import { reasonOf } from "../platform/words";
import { workspace } from "../platform/workspace";
import type { Tool, ToolState } from "../workbench-api";
import { ChangedOnlyNote } from "./ChangedOnly";
import { SUITE_KINDS, selectItem } from "./commands";
import { Icon } from "./icons";
import { PaneHead } from "./PaneHead";
import { SuiteTree } from "./SuiteTree";
import { Stale, store, useFrame } from "./store";

export const KINDS: [string, string][] = [
  ["molecular", "Molecular models"],
  ["continuum", "Continuum models"],
  ["physics", "Physics models"],
  ["study", "Studies"],
];

/** The kinds of model, each as a sentence names one. */
export const MODEL_WORDS: Record<string, string> = {
  molecular: "molecular model",
  continuum: "continuum model",
  physics: "physics model",
};

/** The branches whose head holds a +, with what it makes: a study, or a continuum or physics model (WB-110). */
const ADDS: Record<string, { label: string; run: () => void }> = {
  study: { label: "New study", run: () => void commands.execute("app:new-study").catch(() => undefined) },
  continuum: { label: "New continuum model", run: () => store.set({ dialog: "new-model", opening: "continuum" }) },
  physics: { label: "New physics model", run: () => store.set({ dialog: "new-model", opening: "physics" }) },
};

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
      title: `Delete the ${MODEL_WORDS[kind] ?? "model"} ${name}?`,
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

/** A model row's menu: *Clone…* and *Rename…* open the frame's dialog, *Delete…* asks first. */
function ModelMenu({ item, name }: { item: string; name: string }) {
  return (
    <MenuTrigger>
      <Button className="np-HeadAdd np-RowMenu" aria-label={`Clone, rename or delete ${name}`} data-model-menu={item}>
        <Icon name="more" size={14} />
      </Button>
      <Popover className="np-Popover" placement="bottom end">
        <Menu
          className="np-Menu"
          aria-label={`The model ${name}`}
          onAction={(key) => {
            if (key === "clone") store.set({ dialog: "clone-model", opening: item });
            else if (key === "rename") store.set({ dialog: "rename-model", opening: item });
            else if (key === "delete") void deleteModel(item);
          }}
        >
          <MenuItem id="clone" className="np-MenuItem">
            Clone…
          </MenuItem>
          <MenuItem id="rename" className="np-MenuItem">
            Rename…
          </MenuItem>
          <MenuItem id="delete" className="np-MenuItem">
            Delete…
          </MenuItem>
        </Menu>
      </Popover>
    </MenuTrigger>
  );
}

export function KindIcon({ kind, size = 14 }: { kind: string; size?: number }) {
  return <Icon name={kind} size={size} className="np-KindIcon" />;
}

// The tools and trees listed: the tree draws again as a plugin lists or removes one.
function useTools(): void {
  const [, tick] = useState(0);
  useEffect(() => toolbox.on(() => tick((n) => n + 1)), []);
  useEffect(() => treebox.on(() => tick((n) => n + 1)), []);
}

/** The glyph of each state a tool's row shows; a dash where the tool builds nothing. */
export const GLYPHS: Record<ToolState["state"], string> = {
  none: "–",
  empty: "○",
  building: "●",
  built: "✓",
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
      <span className="np-ToolState" data-state={found.state} title={found.word} aria-hidden="true">
        {GLYPHS[found.state]}
      </span>
      {found.word && <span className="sr-only">, {found.word}</span>}
      {found.state === "building" && <span className="np-ToolBar" aria-hidden="true" />}
    </>
  );
}

/** A tool row's key: its item's, then `#` and the tool's id. */
const toolKey = (item: string, tool: string): string => `${item}#${tool}`;

export function Rail({ head = true, hidden = false }: { head?: boolean; hidden?: boolean }) {
  useTools();
  const { project, changedOnly, suite, tool } = useFrame();
  // The changed values' filter keeps the items with a changed value (WB-36).
  const itemsOf = (kind: string) => (project?.items[kind] ?? []).filter((item) => !changedOnly || item.changed);
  const selection = useSyncExternalStore((listener) => state.on("selection", listener), state.selection);
  const toolKind = SUITE_KINDS[suite];
  const tools = toolKind === undefined ? [] : toolbox.of(suite);
  const toolStates = useToolStates(
    tools,
    toolKind === undefined ? [] : itemsOf(toolKind).map((item) => `${toolKind}/${item.name}`),
  );
  // Every branch and item is open but those the user closed.
  const [closed, setClosed] = useState<Set<string>>(new Set());
  const keys = [
    ...KINDS.map(([kind]) => kind),
    ...KINDS.flatMap(([kind]) => itemsOf(kind).map((item) => `${kind}/${item.name}`)),
  ];
  const selected =
    selection === null
      ? []
      : tool !== null && selection.startsWith(`${toolKind}/`) && tools.some((each) => each.id === tool)
        ? [toolKey(selection, tool)]
        : [selection];
  return (
    <aside className="np-Rail" data-region="rail" aria-label="Project" hidden={hidden}>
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
          {KINDS.map(([kind, title]) => (
            <TreeItem key={kind} id={kind} textValue={title}>
              <TreeItemContent>
                <span className="np-Row np-RowHead">
                  <Button slot="chevron" className="np-Chevron" aria-label={`Show or hide ${title}`}>
                    <Icon name="chevron" size={14} />
                  </Button>
                  {title}
                  <span className="np-Count">{itemsOf(kind).length}</span>
                  {ADDS[kind] && (
                    // A study or a model is made in the frame's dialog, from the head of its branch.
                    <TooltipTrigger delay={300}>
                      <Button className="np-HeadAdd" aria-label={ADDS[kind].label} onPress={ADDS[kind].run}>
                        <Icon name="add" size={14} />
                      </Button>
                      <Tooltip className="np-Tooltip" placement="end" offset={6}>
                        {ADDS[kind].label}
                      </Tooltip>
                    </TooltipTrigger>
                  )}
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
                        <span className="np-RowLabel">{item.name}</span>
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
                        {kind in MODEL_WORDS && <ModelMenu item={id} name={item.name} />}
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
                              title={found?.word ? `${each.title}: ${found.word}` : undefined}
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
          ))}
        </Tree>
      )}
    </aside>
  );
}
