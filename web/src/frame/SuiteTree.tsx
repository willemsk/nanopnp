// A suite's served tree, drawn in the project tree's place while its suite is shown (WB-54, WB-103): each branch a
// head with its count and its +, each node a row with its icon, its mark and its menu, its own nodes under it. The
// tree is its plugins' reads, read again on their topics; a node selected shows its tool's form and views, and a node
// a read no longer lists closes its views.

import { type ReactNode, useEffect, useState } from "react";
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
import { STACKED } from "../platform/narrow";
import { notices } from "../platform/notices";
import { server } from "../platform/server";
import { state } from "../platform/state";
import { type KnownNode, type ServedTree, treebox } from "../platform/trees";
import { reasonOf } from "../platform/words";
import { workspace } from "../platform/workspace";
import type { Action, Note, TreeBranch, TreeNode } from "../workbench-api";
import { timed } from "./breaks";
import { FormNoteView } from "./FormNote";
import { Icon } from "./icons";
import { useMedia } from "./media";
import { GLYPHS } from "./RowStates";
import { foldTree, selectItem } from "./selecting";
import { NUMBERS } from "./served";
import { store } from "./store";

/** A tree's read: its branches, the note shown where none holds a node, and the one shown while no view is open. */
interface Read {
  branches: TreeBranch[];
  empty: Note | null;
  closed?: Note | null;
}

/** One registered tree's read, with the tree it came from. */
interface Found {
  tree: ServedTree;
  read: Read;
}

/**
 * Send a row's or a head's action to its tree's write; an answer `{select}` selects that node or item, with `tool` its
 * tool, after showing `suite` where one is named.
 */
async function act(tree: ServedTree, node: string | null, action: string): Promise<void> {
  try {
    const { value } = await server.send<unknown>(tree.owner, tree.write, { root: store.laidOut(), node, action });
    const answer = (value as Record<string, unknown> | null) ?? {};
    const { select, tool, suite } = answer;
    if (typeof suite === "string" && suite !== "") store.set({ suite });
    if (typeof select === "string" && select !== "") selectItem(select, typeof tool === "string" ? tool : null);
  } catch (error) {
    notices.notify(tree.owner, reasonOf(error));
  }
}

/** Run an action, asked first where it names a question. */
function run(tree: ServedTree, node: string | null, action: Action): void {
  // An action that names a command leads elsewhere, as an empty tree's to the first study, and writes nothing.
  const { command, args } = action as Action & { command?: string | null; args?: Record<string, unknown> };
  const go = (): void => {
    if (command) void commands.execute(command, args).catch((error) => notices.notify(tree.owner, reasonOf(error)));
    else void act(tree, node, action.id);
  };
  if (action.confirm) {
    store.askFirst({ title: `${action.label}?`, text: action.confirm, action: action.label, run: go });
  } else go();
}

/** The trees of the shown suite, each read, and read again on its topics; a tree whose read is refused shows why. */
function useServedTrees(suite: string): { found: Found[]; refusals: string[] } {
  const [, tick] = useState(0);
  useEffect(() => treebox.on(() => tick((n) => n + 1)), []);
  const trees = treebox.of(suite);
  const [found, setFound] = useState<{ found: Found[]; refusals: string[] }>({ found: [], refusals: [] });
  const [revision, setRevision] = useState(0);
  const key = trees.map((tree) => `${tree.owner}\n${tree.read}`).join("\t");
  const topics = [...new Set(trees.flatMap((tree) => [...tree.topics, NUMBERS]))].join("\t");
  useEffect(() => {
    const again = (): void => setRevision((n) => n + 1);
    const stops = topics === "" ? [] : topics.split("\t").map((topic) => server.on(topic, again));
    return () => {
      for (const stop of stops) stop();
    };
  }, [topics]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: the reads are named by their key alone
  useEffect(() => {
    let live = true;
    const reads = trees.map(async (tree): Promise<Found | { tree: ServedTree; refusal: string }> => {
      try {
        return { tree, read: await server.read<Read>(tree.owner, tree.read) };
      } catch (error) {
        return { tree, refusal: reasonOf(error) };
      }
    });
    Promise.all(reads).then((answers) => {
      if (!live) return;
      const next: Found[] = [];
      const refusals: string[] = [];
      for (const answer of answers) {
        if ("read" in answer) next.push({ tree: answer.tree, read: answer.read });
        else refusals.push(answer.refusal);
      }
      const nodes = new Map<string, KnownNode>();
      const walk = (each: TreeNode[]): void => {
        for (const node of each) {
          nodes.set(node.id, { label: node.label, icon: node.icon ?? undefined, tool: node.tool ?? undefined });
          walk(node.nodes ?? []);
        }
      };
      for (const { read } of next) for (const branch of read.branches) walk(branch.nodes);
      // A node a read no longer lists was deleted, here or in another tab: its views close. A refused read lists
      // nothing and deletes nothing, so the nodes known stay until every read answers.
      if (refusals.length === 0) {
        for (const id of treebox.know(nodes)) {
          workspace.forget(id);
          if (state.selection() === id) state.select(null);
        }
      }
      setFound({ found: next, refusals });
      const bare = ({ read }: Found): boolean => read.branches.every((branch) => branch.nodes.length === 0);
      const notes = (each: Found, note: Note | null | undefined) => (note ? [{ tree: each.tree, note }] : []);
      treebox.keepEmpty(
        suite,
        next.flatMap((each) => (bare(each) ? notes(each, each.read.empty) : [])),
      );
      treebox.keepClosed(
        suite,
        next.flatMap((each) => (bare(each) ? [] : notes(each, each.read.closed))),
      );
    });
    return () => {
      live = false;
    };
  }, [key, revision]);
  return found;
}

/** A node's mark beside its label, with its count where it has one, said in words to a reader and in its tooltip. */
function Mark({ node }: { node: TreeNode }) {
  if (!node.mark) return null;
  const word = node.word ?? (node.mark === "blocked" ? "blocked" : "warning");
  return (
    <span className={node.mark === "blocked" ? "np-Refused" : "np-TreeMark"} data-mark={node.mark} title={word}>
      <span aria-hidden="true">
        {node.mark === "blocked" ? "✕" : "▲"}
        {node.count != null && ` ${node.count}`}
      </span>
      <span className="sr-only">, {word}</span>
    </span>
  );
}

/** The mark of a run out of date, its glyph the tools' rows' (WB-20), with why in its tooltip. */
function StaleMark({ node }: { node: TreeNode }) {
  if (!node.stale) return null;
  return (
    <span className="np-TreeMark" data-stale title={`Out of date. ${node.stale}`}>
      <span aria-hidden="true">{GLYPHS.stale}</span>
      <span className="sr-only">, out of date</span>
    </span>
  );
}

/** A node row's menu: its actions, each sent to the tree's write. */
function NodeMenu({ tree, node }: { tree: ServedTree; node: TreeNode }) {
  const actions = node.actions ?? [];
  if (actions.length === 0) return null;
  return (
    <MenuTrigger>
      <span className="np-RowMenuPlace">
        <Button className="np-HeadAdd np-RowMenu" aria-label={`Actions of ${node.label}`} data-node-menu={node.id}>
          <Icon name="more" size={14} />
        </Button>
      </span>
      <Popover className="np-Popover" placement="bottom end">
        <Menu
          className="np-Menu"
          aria-label={node.label}
          disabledKeys={actions.filter((each) => each.held).map((each) => each.id)}
          onAction={(key) => {
            const action = actions.find((each) => each.id === String(key));
            if (action) run(tree, node.id, action);
          }}
        >
          {actions.map((action) => (
            <MenuItem key={action.id} id={action.id} className="np-MenuItem" textValue={action.label}>
              {action.label}
              {action.held && <span className="sr-only">, {action.held}</span>}
            </MenuItem>
          ))}
        </Menu>
      </Popover>
    </MenuTrigger>
  );
}

function nodeItem(tree: ServedTree, node: TreeNode, icon: string | undefined): ReactNode {
  const children = node.nodes ?? [];
  const shown = node.icon ?? icon;
  const counted = !node.mark && node.count !== undefined && node.count !== null;
  return (
    <TreeItem
      key={node.id}
      id={node.id}
      textValue={[node.label, node.word, node.stale && "out of date"].filter(Boolean).join(", ")}
    >
      <TreeItemContent>
        <span className="np-Row" data-node={node.id}>
          {children.length > 0 ? (
            <Button slot="chevron" className="np-Chevron" aria-label={`Show or hide the contents of ${node.label}`}>
              <Icon name="chevron" size={14} />
            </Button>
          ) : (
            <span className="np-ChevronSlot" aria-hidden="true" />
          )}
          {shown && <Icon name={shown} size={14} className="np-KindIcon" />}
          {/* The marks and the menu float at the row's end, and the name wraps round them (WB-160). */}
          <span className="np-RowText">
            {(node.mark || node.stale || counted) && (
              <span className="np-RowEnd">
                <Mark node={node} />
                <StaleMark node={node} />
                {counted && <span className="np-Count">{node.count}</span>}
              </span>
            )}
            <NodeMenu tree={tree} node={node} />
            <span className="np-RowLabel">{timed(node.label)}</span>
          </span>
        </span>
      </TreeItemContent>
      {children.map((child) => nodeItem(tree, child, shown))}
    </TreeItem>
  );
}

/** An empty tree's note, its actions sent to the tree's write with no node. */
export function EmptyNote({ tree, note }: { tree: ServedTree; note: Note }) {
  const actions = (note.actions ?? []).map((action) => ({ ...action, run: () => run(tree, null, action) }));
  return <FormNoteView note={{ ...note, lines: note.lines ?? [], actions }} />;
}

/** What an empty tree says in its own place: a word while the view area shows its note, the note itself where it does not. */
function EmptyWord({ tree, note }: { tree: ServedTree; note: Note }) {
  const [, tick] = useState(0);
  useEffect(() => workspace.onLayout(() => tick((n) => n + 1)), []);
  if (workspace.empty() && note.title) return <p className="np-Empty">{note.title}</p>;
  return <EmptyNote tree={tree} note={note} />;
}

/** The shown suite's served trees in the project tree's place. */
export function SuiteTree({ suite, selection }: { suite: string; selection: string | null }) {
  const { found, refusals } = useServedTrees(suite);
  const [closed, setClosed] = useState<Set<string>>(new Set());
  const branches = found.flatMap(({ tree, read }) => read.branches.map((branch) => ({ tree, branch })));
  const keys: string[] = [];
  const walk = (nodes: TreeNode[]): void => {
    for (const node of nodes) {
      if ((node.nodes ?? []).length > 0) keys.push(node.id);
      walk(node.nodes ?? []);
    }
  };
  for (const { tree, branch } of branches) {
    keys.push(`${tree.owner}/${branch.id}`);
    walk(branch.nodes);
  }
  // Where one head has a +, each keeps its place, so that the heads' counts stand in one column.
  const adds = branches.some(({ branch }) => branch.add);
  // The node selected stays in view, whatever selected it: a layout, a link or a view's tab, as in the project's tree.
  const stacked = useMedia(STACKED);
  const drawn = keys.length > 0;
  // biome-ignore lint/correctness/useExhaustiveDependencies: a tree first read draws the selected row
  useEffect(() => {
    if (selection === null || stacked) return;
    const asked = requestAnimationFrame(() =>
      document.querySelector('[data-suite-tree] [aria-selected="true"]')?.scrollIntoView({ block: "nearest" }),
    );
    return () => cancelAnimationFrame(asked);
  }, [selection, drawn, stacked]);
  const empties = found.filter(({ read }) => read.branches.every((branch) => branch.nodes.length === 0));
  return (
    <>
      {refusals.map((refusal) => (
        <p key={refusal} className="np-Refusal" role="alert">
          {refusal}
        </p>
      ))}
      {empties.map(({ tree, read }) =>
        read.empty ? <EmptyWord key={`${tree.owner}\n${tree.read}`} tree={tree} note={read.empty} /> : null,
      )}
      <Tree
        aria-label="Tree of the suite"
        className="np-Tree"
        data-suite-tree={suite}
        selectionMode="single"
        shouldSelectOnPressUp
        escapeKeyBehavior="none"
        selectedKeys={selection === null ? [] : [selection]}
        expandedKeys={keys.filter((key) => !closed.has(key))}
        onExpandedChange={(open) => setClosed(new Set(keys.filter((key) => !open.has(key))))}
        onSelectionChange={(chosen) => {
          const [key] = [...chosen];
          // A press on the selected row empties the selection: it selects that row again, so its views open again.
          const id = key === undefined ? selection : String(key);
          if (!id?.includes(":")) return;
          selectItem(id);
          foldTree();
        }}
      >
        {branches.map(({ tree, branch }) => {
          const id = `${tree.owner}/${branch.id}`;
          return (
            <TreeItem key={id} id={id} textValue={branch.title}>
              <TreeItemContent>
                <span className="np-Row np-RowHead" data-branch={id}>
                  <Button slot="chevron" className="np-Chevron" aria-label={`Show or hide ${branch.title}`}>
                    <Icon name="chevron" size={14} />
                  </Button>
                  <span className="np-HeadTitle" title={branch.title}>
                    {branch.title}
                  </span>
                  {/* Nodes that count what they stand for are not counted themselves. */}
                  {!branch.nodes.some((node) => typeof node.count === "number" && !node.mark) && (
                    <span className="np-Count">{branch.nodes.length}</span>
                  )}
                  {adds && !branch.add && <span className="np-AddSlot" aria-hidden="true" />}
                  {branch.add && (
                    <TooltipTrigger delay={300}>
                      <Button
                        className="np-HeadAdd"
                        aria-label={branch.add.label}
                        isDisabled={Boolean(branch.add.held)}
                        onPress={() => branch.add && run(tree, id, branch.add)}
                      >
                        <Icon name="add" size={14} />
                      </Button>
                      <Tooltip className="np-Tooltip" placement="end" offset={6}>
                        {branch.add.held ?? branch.add.label}
                      </Tooltip>
                    </TooltipTrigger>
                  )}
                </span>
              </TreeItemContent>
              {branch.nodes.map((node) => nodeItem(tree, node, undefined))}
            </TreeItem>
          );
        })}
      </Tree>
    </>
  );
}
