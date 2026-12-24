// The plugin loader. The server lists the plugins; each is an ES module under its own base address,
// imported at run time. A plugin whose files are missing, which was written for another interface
// version, does not evaluate, or fails to activate within ACTIVATE_WITHIN_MS is refused by name, what it
// registered is removed, and its object throws; the host and the other plugins carry on.

import type { ListedPlugin } from "../wire";
import type { Plugin, PluginEntry } from "../workbench-api";
import { reasonOf } from "./words";
import { handTo } from "./workbench";

export const INTERFACE = 0;
const ACTIVATE_WITHIN_MS = 10_000;

const message = reasonOf;

function within<T>(work: Promise<T>, ms: number, what: string): Promise<T> {
  let timer = 0;
  const late = new Promise<never>((_, reject) => {
    timer = window.setTimeout(() => reject(new Error(`${what} took over ${ms / 1000} s`)), ms);
  });
  return Promise.race([work, late]).finally(() => window.clearTimeout(timer));
}

function link(listed: ListedPlugin, base: URL): HTMLLinkElement[] {
  return listed.styles.map((sheet) => {
    const element = Object.assign(document.createElement("link"), {
      rel: "stylesheet",
      href: new URL(sheet, base).href,
    });
    element.dataset.plugin = listed.name;
    document.head.append(element);
    return element;
  });
}

/** A value a module gives, where a number or a name belongs, in words. */
const given = (value: unknown): string =>
  typeof value === "number" || typeof value === "string" ? String(value) : "a value that is not a number or a name";

async function imported(listed: ListedPlugin): Promise<Plugin> {
  if (listed.error !== null) throw new Error(listed.error);
  if (listed.api !== INTERFACE) {
    throw new Error(`it is written for interface ${listed.api}, and this workbench serves ${INTERFACE}`);
  }
  const base = new URL(listed.base, document.baseURI);
  const module = (await import(/* @vite-ignore */ new URL(listed.module, base).href)) as { default?: Plugin };
  const plugin = module.default;
  if (!plugin || typeof plugin.activate !== "function") throw new Error("its module exports no Plugin by default");
  if (plugin.api !== INTERFACE) {
    throw new Error(`its module is written for interface ${given(plugin.api)}, and this workbench serves ${INTERFACE}`);
  }
  if (plugin.name !== listed.name) throw new Error(`its module calls itself ${given(plugin.name)}`);
  return plugin;
}

/** The plugins as the page holds them: the server's listing, with the page's own refusals. */
export const loaded: PluginEntry[] = [];

/** Import every plugin at once, then activate each in the server's order. */
export async function load(listing: ListedPlugin[]): Promise<void> {
  loaded.splice(
    0,
    loaded.length,
    ...listing.map(({ name, package: pkg, version, error }) => ({ name, package: pkg, version, error })),
  );
  const modules = listing.map((listed) => imported(listed));
  for (const module of modules) module.catch(() => undefined); // each is answered below, in order
  for (const [index, listed] of listing.entries()) {
    const handed = handTo(listed.name, () => loaded);
    let styles: HTMLLinkElement[] = [];
    try {
      const plugin = await modules[index];
      styles = link(listed, new URL(listed.base, document.baseURI));
      await within(
        Promise.resolve().then(() => plugin.activate(handed.api)),
        ACTIVATE_WITHIN_MS,
        "its activation",
      );
    } catch (error) {
      const reason = message(error);
      console.warn(`the plugin ${listed.name} of ${listed.package} ${listed.version} is refused: ${reason}`);
      handed.revoke(reason);
      for (const element of styles) element.remove();
      loaded[index] = { ...loaded[index], error: reason };
    }
  }
}
