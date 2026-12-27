// The object a plugin is handed: WorkbenchApi, made of the host's parts. Each plugin gets its own, so
// what it registers is kept by its owner, and a refused plugin's registrations go with it.

import { typeset } from "../frame/Math";
import { store } from "../frame/store";
import { termElement } from "../frame/Term";
import type { PluginEntry, WorkbenchApi } from "../workbench-api";
import { bottombox } from "./bottom";
import { bus } from "./bus";
import { commands } from "./commands";
import { notices } from "./notices";
import { picture } from "./picture";
import { server } from "./server";
import { state } from "./state";
import { toolbox } from "./tools";
import { treebox } from "./trees";
import { revs, workspace } from "./workspace";

/** One plugin's object, what it registered, and the means to refuse it. */
export interface Handed {
  api: WorkbenchApi;
  /** Remove all it registered and make each member of its object throw. */
  revoke(reason: string): void;
}

// Every member, however reached and whenever kept, throws once its plugin is refused.
function guarded<T extends object>(target: T, refusal: () => string | null): T {
  return new Proxy(target, {
    get(object, key) {
      const reason = refusal();
      if (reason !== null) throw new Error(reason);
      const value: unknown = Reflect.get(object, key);
      if (typeof value === "function") {
        return (...args: unknown[]) => {
          const now = refusal();
          if (now !== null) throw new Error(now);
          return (value as (...a: unknown[]) => unknown).apply(object, args);
        };
      }
      return value !== null && typeof value === "object" ? guarded(value, refusal) : value;
    },
    set() {
      return false;
    },
  });
}

export function handTo(owner: string, plugins: () => PluginEntry[]): Handed {
  const registered: (() => void)[] = [];
  let refused: string | null = null;
  const keep = (remove: () => void): void => void registered.push(remove);

  const api: WorkbenchApi = {
    version: 0,
    plugin: {
      name: owner,
      asset: (path) => new URL(path, new URL(`plugins/${owner}/`, document.baseURI)).href,
    },
    plugins: () => plugins().map((each) => ({ ...each })),
    server: {
      read: (name, parameters) => server.read(owner, name, parameters),
      arrays: (name, parameters, held) => server.arrays(owner, name, parameters, held),
      write: (name, values) => server.write(owner, name, values),
      upload: async (name, values, files, sending) =>
        (await server.upload<never>(owner, name, values, files, sending)).value,
      on: (topic, listener) => {
        const stop = server.on(topic, listener);
        keep(stop);
        return stop;
      },
      heard: () => server.heard(),
      stream: (channel, listener) => {
        const stop = server.stream(channel, listener);
        keep(stop);
        return stop;
      },
    },
    views: {
      register: (kind) => keep(workspace.register(kind, owner)),
      open: (kind, subject) => workspace.open(kind, subject),
      active: () => workspace.active(),
      changed: (viewId) => workspace.changed(viewId),
      refused: (viewId, reason) => workspace.refused(viewId, reason),
      retitle: (viewId, title) => workspace.retitle(viewId, title),
    },
    commands: {
      register: (command) => keep(commands.register(command, owner)),
      execute: (id, args) => commands.execute(id, args),
      list: () => commands.list(),
    },
    state: {
      get: (key) => state.get(owner, key),
      set: (key, value) => state.set(owner, key, value),
      shared: {
        get: (key) => state.shared.get(owner, key),
        set: (key, value) => state.shared.set(owner, key, value),
      },
      theme: () => state.theme(),
      selection: () => state.selection(),
      select: (id) => state.select(id),
      on: (event, listener) => {
        const stop = state.on(event, listener);
        keep(stop);
        return stop;
      },
    },
    tools: {
      register: (tool) => keep(toolbox.register(tool, owner)),
    },
    trees: {
      register: (tree) => keep(treebox.register(tree, owner)),
    },
    bottom: {
      register: (tab) => keep(bottombox.register(tab, owner)),
    },
    bus: {
      publish: (topic, value) => bus.publish(topic, value, owner),
      on: (topic, listener) => {
        const stop = bus.on(topic, listener);
        keep(stop);
        return stop;
      },
    },
    settings: {
      get: (id) => store.setting(id),
      on: (listener) => {
        let held = store.get().settings;
        const stop = store.subscribe(() => {
          const now = store.get().settings;
          if (now === held) return;
          held = now;
          listener();
        });
        keep(stop);
        return stop;
      },
    },
    notify: (text, link) => void notices.notify(owner, text, link),
    term: (id, text) => termElement(id, text),
    drawn(viewId) {
      revs[viewId] = (revs[viewId] ?? 0) + 1;
    },
    math: (latex, display) => typeset(latex, display === true),
    picture: () => picture(),
  };

  return {
    api: guarded(api, () => refused),
    revoke(reason) {
      if (refused !== null) return;
      refused = `the plugin ${owner} was refused: ${reason}`;
      for (const remove of registered.splice(0).reverse()) {
        try {
          remove();
        } catch (error) {
          console.error(`removing what ${owner} registered failed`, error);
        }
      }
    },
  };
}
