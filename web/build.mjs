// Build the workbench's front end into src/nanopnp/gui/workbench/static/, which git ignores and the
// sdist and the wheel carry (SPECIFICATION.md ADR-004's packaging NOTE; CON-07, CON-09).
//
// In order: refuse a bundled package whose licence is off licences/index.json's list or whose text
// licences/ lacks; build the host; build each folder of plugins/ as one ES module beside its
// plugin.json; copy the design's tokens, the plugin interface file and the licence texts.
// `npm run build` type-checks first, then runs this.
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "vite";

const web = dirname(fileURLToPath(import.meta.url));
const root = resolve(web, "..");
const out = join(root, "src", "nanopnp", "gui", "workbench", "static");
const API = 0;

/** The bundled packages, each with its licence and the text that licences/ keeps for it. */
function licences() {
  const policy = JSON.parse(readFileSync(join(web, "licences", "index.json"), "utf8"));
  const listing = execFileSync("npm", ["ls", "--omit=dev", "--all", "--parseable"], {
    cwd: web,
    encoding: "utf8",
    shell: process.platform === "win32",
  });
  const packages = [];
  const refused = [];
  for (const path of listing.split(/\r?\n/).filter(Boolean)) {
    if (resolve(path) === web) continue;
    const { name, version, license } = JSON.parse(readFileSync(join(path, "package.json"), "utf8"));
    const key = Object.keys(policy.texts)
      .filter((prefix) => (prefix.endsWith("/") ? name.startsWith(prefix) : name === prefix))
      .sort((a, b) => b.length - a.length)[0];
    const text = key === undefined ? undefined : policy.texts[key];
    if (!policy.allowed.includes(license)) refused.push(`${name} ${version} is under ${license}, off the list`);
    else if (text === undefined || !existsSync(join(web, "licences", text)))
      refused.push(`${name} ${version}: web/licences/ keeps no text of its licence`);
    else packages.push({ name, version, licence: license, text });
  }
  if (refused.length > 0) throw new Error(`The front end bundles packages it may not ship:\n  ${refused.join("\n  ")}`);
  return packages.sort((a, b) => a.name.localeCompare(b.name));
}

const quiet = { configFile: false, logLevel: "warn" };

const packages = licences();
await build({
  ...quiet,
  root: web,
  base: "./",
  publicDir: false,
  // The host is one module of about 750 kB, 215 kB compressed, served from the machine itself.
  build: { outDir: out, emptyOutDir: true, chunkSizeWarningLimit: 1000 },
});

const pluginsDir = join(web, "plugins");
const plugins = existsSync(pluginsDir) ? readdirSync(pluginsDir).sort() : [];
for (const name of plugins) {
  const dir = join(out, "plugins", name);
  await build({
    ...quiet,
    root: web,
    publicDir: false,
    build: {
      outDir: dir,
      emptyOutDir: true,
      lib: { entry: join(pluginsDir, name, "index.ts"), formats: ["es"], fileName: () => "index.js" },
    },
  });
  writeFileSync(join(dir, "plugin.json"), `${JSON.stringify({ api: API, module: "index.js", styles: [] }, null, 2)}\n`);
}

copyFileSync(join(root, "docs", "design", "tokens.css"), join(out, "tokens.css"));
copyFileSync(join(web, "src", "workbench-api.d.ts"), join(out, "workbench-api.d.ts"));
mkdirSync(join(out, "licences"), { recursive: true });
for (const text of new Set(packages.map((p) => p.text)))
  copyFileSync(join(web, "licences", text), join(out, "licences", text));
writeFileSync(join(out, "licences", "packages.json"), `${JSON.stringify(packages, null, 2)}\n`);
console.log(`web: built the host and ${plugins.length} plugin(s) into ${out}; ${packages.length} bundled packages`);
