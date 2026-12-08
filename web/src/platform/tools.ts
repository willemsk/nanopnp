// The suites' tools the plugins list: each with its suite, its title, its case paths and its form, a pane the host
// draws or one its plugin serves.

import type { Tool } from "../workbench-api";

const tools = new Map<string, { tool: Tool; owner: string }>();
const listeners = new Set<() => void>();

function changed(): void {
  for (const listener of [...listeners]) {
    try {
      listener();
    } catch (error) {
      console.error("a listener of the tools failed", error);
    }
  }
}

export const toolbox = {
  /** List a tool of `owner`'s; returns what removes it. */
  register(tool: Tool, owner: string): () => void {
    if (!tool.id.startsWith(`${owner}:`) || !/^[a-z][a-z0-9-]*:[\w-]+$/.test(tool.id)) {
      throw new Error(`the tool id "${tool.id}" is not ${owner}:<noun>`);
    }
    const taken = tools.get(tool.id);
    if (taken) throw new Error(`the tool ${tool.id} is already registered by ${taken.owner}`);
    tools.set(tool.id, { tool, owner });
    changed();
    return () => {
      tools.delete(tool.id);
      changed();
    };
  },

  /** The tools of one suite, in the order they were listed. */
  of: (suite: string): Tool[] => [...tools.values()].filter(({ tool }) => tool.suite === suite).map(({ tool }) => tool),

  get: (id: string): Tool | undefined => tools.get(id)?.tool,

  /** The plugin that listed the tool, whose reads and writes a served tool's are by default. */
  owner: (id: string): string | undefined => tools.get(id)?.owner,

  on(listener: () => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },
};
