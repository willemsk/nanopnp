// The entry: JupyterLab's own federation loader (jupyterlab/staging/bootstrap.js), with the page config it
// reads from a server-written template replaced by the plugin list. Each remote entry is loaded and joined
// to the share scope before the application's own code, which consumes the shared singletons, is imported.

import { api, type PluginInfo } from "./shared/api";

declare const __webpack_init_sharing__: (scope: string) => Promise<void>;
declare const __webpack_share_scopes__: { default: unknown };
interface Container { init(scope: unknown): Promise<void>; get(module: string): Promise<() => any> }
declare global { interface Window { _JUPYTERLAB: Record<string, Container> } }

/** What a plugin's manifest holds here: the `jupyterlab._build` of its prebuilt extension. */
export interface Federated extends PluginInfo { package: string; load: string; extension: string; api: number }

const API = 1;
window._JUPYTERLAB ??= {};

function loadScript(url: string): Promise<void> {
  return new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.onerror = () => reject(new Error(`could not load ${url}`));
    script.onload = () => resolve();
    script.async = true;
    document.head.appendChild(script);
    script.src = url;
  });
}

async function join(info: Federated): Promise<Federated> {
  if (info.api !== API) throw new Error(`${info.name} ${info.version} is written for workbench API ${info.api}; this host serves ${API}`);
  await loadScript(new URL(info.load, new URL(info.base, location.href)).href);
  await __webpack_init_sharing__("default");
  await window._JUPYTERLAB[info.package].init(__webpack_share_scopes__.default);
  return info;
}

void (async () => {
  let listed: Federated[] = [];
  try { listed = (await api.plugins()) as Federated[]; } catch (error) { console.error(error); }
  const joined = await Promise.allSettled(listed.map(join));
  const ok = joined.flatMap((p) => (p.status === "fulfilled" ? [p.value] : (console.error(p.reason), [])));
  const { main } = await import("./main");
  await main(ok);
})();
