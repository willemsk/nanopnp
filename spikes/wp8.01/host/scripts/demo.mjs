// npm run demo, after vite has built the host into demo/: copy each installed plugin's files beside it
// and list them in demo/plugins.json with relative bases. Discovery is the server's: the entry points
// of the group nanopnp_trial.plugins in ../.venv, so the demo carries exactly what the measured build loads.
import { execFileSync } from "node:child_process";
import { cpSync, writeFileSync } from "node:fs";

const list = `
import json; from importlib.metadata import entry_points
print(json.dumps([{**p, "path": str(p["path"])} for p in (e.load()() for e in entry_points(group="nanopnp_trial.plugins"))]))`;
const plugins = JSON.parse(execFileSync("../.venv/bin/python", ["-c", list], { encoding: "utf8" }));
const listed = plugins
  .sort((a, b) => a.name.localeCompare(b.name))
  .map(({ name, version, path, manifest }) => {
    cpSync(path, `demo/plugins/${name}`, { recursive: true });
    return { name, version, base: `plugins/${name}/`, ...manifest };
  });
writeFileSync("demo/plugins.json", JSON.stringify(listed, null, 2));
console.log(`demo: ${listed.map((p) => p.name).join(", ")}`);
