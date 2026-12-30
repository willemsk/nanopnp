// The suites' trees the plugins serve: each drawn in the project tree's place while its suite is shown (WB-54,
// WB-103). A tree is a read of its plugin's side that returns its branches and nodes, a write that takes a row's or
// a head's action, and the topics on which the host reads it again.

import type { Note, Suite, TreeLayout } from "../workbench-api";

/** A tree as its plugin registered it, with the plugin whose reads and writes it names by default. */
export interface ServedTree {
  suite: Suite;
  read: string;
  write: string;
  topics: string[];
  /** The suite's own layout, which the host runs where the suite's arrangement is empty. */
  layOut?: (shown: () => boolean) => void | Promise<void>;
  /** The suite's other layouts, each run by a command the host registers. */
  layouts?: TreeLayout[];
  owner: string;
}

/** What the frame keeps of a node the shown tree's read listed: its label, its icon and its tool. */
export interface KnownNode {
  label: string;
  icon?: string;
  tool?: string;
}

/** A note of a tree's read shown in place of the views, with the tree its actions are written to. */
export interface EmptyTree {
  tree: ServedTree;
  note: Note;
}

const trees: ServedTree[] = [];
let empties: { suite: string; found: EmptyTree[] } = { suite: "", found: [] };
let closed: { suite: string; found: EmptyTree[] } = { suite: "", found: [] };
let known = new Map<string, KnownNode>();
const listeners = new Set<() => void>();

function changed(): void {
  for (const listener of [...listeners]) {
    try {
      listener();
    } catch (error) {
      console.error("a listener of the trees failed", error);
    }
  }
}

export const treebox = {
  /** Register a tree of `owner`'s for its suite; returns what removes it. */
  register(tree: Omit<ServedTree, "owner">, owner: string): () => void {
    if (typeof tree.suite !== "string" || tree.suite === "" || !tree.read || !tree.write) {
      throw new Error(`a tree of ${owner} names no suite, read or write`);
    }
    for (const layout of tree.layouts ?? []) {
      if (!/^[a-z][a-z0-9-]*$/.test(layout.id) || typeof layout.layOut !== "function") {
        throw new Error(`a layout of ${owner}'s tree, "${layout.id}", is no id with a layOut`);
      }
    }
    const entry: ServedTree = {
      ...tree,
      topics: [...(tree.topics ?? [])],
      layouts: [...(tree.layouts ?? [])],
      owner,
    };
    trees.push(entry);
    changed();
    return () => {
      const at = trees.indexOf(entry);
      if (at >= 0) trees.splice(at, 1);
      changed();
    };
  },

  /** Every tree, in the order they were registered. */
  all: (): ServedTree[] => [...trees],

  /** The trees of one suite, in the order they were registered. */
  of: (suite: string): ServedTree[] => trees.filter((tree) => tree.suite === suite),

  on(listener: () => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },

  /** Keep the nodes the shown tree's last read listed; returns the ids it listed before and lists no longer. */
  know(nodes: Map<string, KnownNode>): string[] {
    const dropped = [...known.keys()].filter((id) => !nodes.has(id));
    known = nodes;
    changed();
    return dropped;
  },

  /** Keep the notes of the shown suite's trees that hold no node, as their last reads gave them. */
  keepEmpty(suite: string, found: EmptyTree[]): void {
    if (suite === empties.suite && found.length === 0 && empties.found.length === 0) return;
    empties = { suite, found };
    changed();
  },

  /** Keep the notes of the shown suite's trees that hold nodes, for while no view is open. */
  keepClosed(suite: string, found: EmptyTree[]): void {
    if (suite === closed.suite && JSON.stringify(found) === JSON.stringify(closed.found)) return;
    closed = { suite, found };
    changed();
  },

  /** The notes of a suite's trees that hold nodes, which the view area shows while no view is open. */
  closedOf: (suite: string): EmptyTree[] => (closed.suite === suite ? closed.found : []),

  /** The notes of a suite's trees that hold no node, which the view area shows while no view is open. */
  emptyOf: (suite: string): EmptyTree[] => (empties.suite === suite ? empties.found : []),

  /** A node the shown tree's last read listed; undefined where it listed none of that id. */
  node: (id: string): KnownNode | undefined => known.get(id),
};

/**
 * Whether a selection is a tree's node, `<plugin>/<branch>:<id>`, rather than a project item, `<kind>/<name>` or a
 * plugin's `<plugin>:<noun>/<name>`: a node's first "/" stands before its first ":". An item's name holds no ":".
 */
export function isNode(id: string | null): boolean {
  if (typeof id !== "string") return false;
  const slash = id.indexOf("/");
  const colon = id.indexOf(":");
  return slash >= 0 && colon > slash;
}
