// The plugin loader. The server lists the installed plugins (api.plugins()); each is an ES module
// served from its own base URL, imported at run time. A plugin that cannot be found, does not
// evaluate, was written for another interface version or fails to activate is refused and reported;
// the host and the other plugins carry on.

import type { PluginInfo } from "../shared/api";
import type { Plugin, WorkbenchApi } from "../shared/workbench-api";

export const API_VERSION = 1;
const ACTIVATE_TIMEOUT_MS = 10_000;

export interface Outcome { name: string; version: string; error?: string }

function withTimeout<T>(work: Promise<T>, ms: number, what: string): Promise<T> {
  return Promise.race([work, new Promise<T>((_, reject) => setTimeout(() => reject(new Error(`${what} took over ${ms / 1000} s`)), ms))]);
}

function addStyles(info: PluginInfo, base: URL): void {
  for (const sheet of Array.isArray(info.styles) ? (info.styles as string[]) : []) {
    const link = Object.assign(document.createElement("link"), { rel: "stylesheet", href: new URL(sheet, base).href });
    link.dataset.plugin = info.name;
    document.head.append(link);
  }
}

async function fetchModule(info: PluginInfo): Promise<Plugin> {
  // The server lists a plugin it could not describe with the reason.
  if (typeof info.error === "string") throw new Error(info.error);
  // The manifest may state the interface version, so a plugin for another one is refused unloaded.
  if (info.api !== undefined && info.api !== API_VERSION) throw new Error(`written for interface ${info.api}; this host serves ${API_VERSION}`);
  if (typeof info.module !== "string") throw new Error("its manifest names no module");
  const base = new URL(info.base, document.baseURI);
  const module = await import(/* @vite-ignore */ new URL(info.module, base).href);
  const plugin = module.default as Plugin | undefined;
  if (!plugin || typeof plugin.activate !== "function") throw new Error("its module exports no Plugin by default");
  if (plugin.api !== API_VERSION) throw new Error(`written for interface ${plugin.api}; this host serves ${API_VERSION}`);
  if (plugin.name !== info.name) throw new Error(`its module calls itself ${plugin.name}`);
  addStyles(info, base);
  return plugin;
}

/** Import every plugin at once, then activate them one by one in the server's order. */
export async function loadPlugins(infos: PluginInfo[], workbenchFor: (name: string) => WorkbenchApi): Promise<Outcome[]> {
  const modules = infos.map((info) => fetchModule(info));
  modules.forEach((module) => module.catch(() => undefined)); // handled below, in order
  const outcomes: Outcome[] = [];
  for (const [i, info] of infos.entries()) {
    try {
      const plugin = await modules[i];
      await withTimeout(Promise.resolve(plugin.activate(workbenchFor(info.name))), ACTIVATE_TIMEOUT_MS, "activation");
      outcomes.push({ name: info.name, version: info.version });
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      console.warn(`plugin ${info.name} ${info.version} refused: ${message}`);
      outcomes.push({ name: info.name, version: info.version, error: message });
    }
  }
  return outcomes;
}
