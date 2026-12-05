// npm run static -- <frozen dir>, after vite has built the host into static/: copy the files the
// server's --freeze wrote into static/frozen/, copy each installed plugin's files beside them, and list
// the plugins in static/plugins.json with relative bases. Discovery is the server's: the entry points
// of the group nanopnp_trial.plugins in ../.venv, so the page carries exactly what the measured build loads.
import { execFileSync } from "node:child_process";
import { cpSync, existsSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

const frozen = process.argv[2];
if (!frozen || !existsSync(`${frozen}/frozen`)) throw new Error("usage: npm run static -- <dir the server's --freeze wrote>");
cpSync(`${frozen}/frozen`, "static/frozen", { recursive: true });
const list = `
import json; from importlib.metadata import entry_points
print(json.dumps([{**p, "path": str(p["path"])} for p in (e.load()() for e in entry_points(group="nanopnp_trial.plugins"))]))`;
const plugins = JSON.parse(execFileSync(resolve("../.venv/bin/python"), ["-c", list], { encoding: "utf8" }));
const listed = plugins
  .sort((a, b) => a.name.localeCompare(b.name))
  .map(({ name, version, path, manifest }) => {
    cpSync(path, `static/plugins/${name}`, { recursive: true });
    return { name, version, base: `plugins/${name}/`, ...manifest };
  });
writeFileSync("static/plugins.json", JSON.stringify(listed, null, 2));
console.log(`static: ${listed.map((p) => p.name).join(", ")}`);
