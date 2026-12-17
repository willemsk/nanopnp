// The bottom panel's tabs the plugins add after the frame's four (D7): each a view of a registered kind, listed while
// its suite is shown, or in every suite where it names none.

import type { BottomTab } from "../workbench-api";

const tabs = new Map<string, { tab: BottomTab; owner: string }>();
const listeners = new Set<() => void>();

function changed(): void {
  for (const listener of [...listeners]) {
    try {
      listener();
    } catch (error) {
      console.error("a listener of the bottom tabs failed", error);
    }
  }
}

export const bottombox = {
  /** Add a tab of `owner`'s; returns what removes it. */
  register(tab: BottomTab, owner: string): () => void {
    if (!tab.id.startsWith(`${owner}:`) || !/^[a-z][a-z0-9-]*:[\w-]+$/.test(tab.id) || tab.id.length > 64) {
      throw new Error(`the bottom tab id "${tab.id}" is not ${owner}:<noun>, of at most 64 characters`);
    }
    const taken = tabs.get(tab.id);
    if (taken) throw new Error(`the bottom tab ${tab.id} is already registered by ${taken.owner}`);
    const held: BottomTab = { ...tab, view: { kind: tab.view.kind, subject: { ...(tab.view.subject ?? {}) } } };
    tabs.set(tab.id, { tab: held, owner });
    changed();
    return () => {
      tabs.delete(tab.id);
      changed();
    };
  },

  /** The tabs listed while `suite` is shown, in the order they were added: the suite's and those of none. */
  of: (suite: string): BottomTab[] =>
    [...tabs.values()].map(({ tab }) => tab).filter((tab) => tab.suite === undefined || tab.suite === suite),

  on(listener: () => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },
};
