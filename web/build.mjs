// Build the workbench's front end into src/nanopnp/gui/workbench/static/, which git ignores and the
// sdist and the wheel carry (SPECIFICATION.md ADR-004's packaging NOTE; CON-07, CON-09).
//
// In order: build the host; build each folder of plugins/ as one ES module, its dynamic imports as
// chunks beside it, then copy what its plugin.json names and write the built plugin.json; copy the
// design's tokens, KaTeX, the plugin interface's files and the licence texts. Last, refuse a package the
// builds bundled whose licence is off licences/index.json's list or whose text licences/ lacks, and
// remove what they built: a package npm installed and no build rendered ships nothing. `npm run
// build` type-checks first.
//
// A plugin's source plugin.json may hold `styles`, its style sheets relative to its folder, which are
// copied as they are, and `copy`, a list of `{ from, to }`: `from` relative to the repository's root,
// a file or a folder; `to` relative to the plugin's built folder, or to the built front end's own
// folder where it starts with `/`. A missing `from` refuses the build.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "vite";

const web = dirname(fileURLToPath(import.meta.url));
const root = resolve(web, "..");
const out = join(root, "src", "nanopnp", "gui", "workbench", "static");
const API = 0;

/** The folder of the package a module id lies in: the last `node_modules/<package>` of its path. */
function packageOf(id) {
  const parts = id.split("?")[0].split(/[\\/]/);
  const at = parts.lastIndexOf("node_modules");
  if (at < 0 || at + 1 >= parts.length) return undefined;
  const scoped = parts[at + 1].startsWith("@");
  return parts.slice(0, at + (scoped ? 3 : 2)).join(sep);
}

/** The folders of the packages whose modules, style sheets or files a build put into its output. */
function rendered(results) {
  const found = new Set();
  const add = (id) => {
    const folder = packageOf(id);
    if (folder !== undefined) found.add(folder);
  };
  for (const result of [results].flat()) {
    for (const item of result.output ?? []) {
      if (item.type === "asset") {
        for (const file of item.originalFileNames ?? []) add(file);
        continue;
      }
      for (const [id, module] of Object.entries(item.modules)) {
        // A style sheet's module renders no script, but the sheet ships in the build's CSS.
        if (module.renderedLength > 0 || /\.css$/.test(id.split("?")[0])) add(id);
      }
    }
  }
  return found;
}

/** Whether an SPDX expression is allowed: itself, or either side of an `OR`. */
function allowed(policy, licence) {
  if (typeof licence !== "string") return false;
  if (policy.allowed.includes(licence)) return true;
  const sides = licence.replace(/^\((.*)\)$/, "$1").split(" OR ");
  return sides.length > 1 && sides.some((side) => policy.allowed.includes(side.trim()));
}

/** The bundled packages, each with its licence and the text that licences/ keeps for it. */
function licences(folders) {
  const policy = JSON.parse(readFileSync(join(web, "licences", "index.json"), "utf8"));
  const packages = new Map();
  const refused = [];
  for (const folder of [...folders].sort()) {
    const { name, version, license } = JSON.parse(readFileSync(join(folder, "package.json"), "utf8"));
    if (packages.has(`${name}@${version}`)) continue;
    const key = Object.keys(policy.texts)
      .filter((prefix) => (prefix.endsWith("/") ? name.startsWith(prefix) : name === prefix))
      .sort((a, b) => b.length - a.length)[0];
    const text = key === undefined ? undefined : policy.texts[key];
    if (!allowed(policy, license)) refused.push(`${name} ${version} is under ${license}, off the list`);
    else if (text === undefined || !existsSync(join(web, "licences", text)))
      refused.push(`${name} ${version}: web/licences/ keeps no text of its licence`);
    else packages.set(`${name}@${version}`, { name, version, licence: license, text });
  }
  if (refused.length > 0) throw new Error(`The front end bundles packages it may not ship:\n  ${refused.join("\n  ")}`);
  return [...packages.values()].sort((a, b) => a.name.localeCompare(b.name));
}

/** Copy one file or folder, refusing a missing one. */
function copied(from, to, plugin) {
  const source = join(root, from);
  if (!existsSync(source)) throw new Error(`The plugin ${plugin} copies ${from}, which is missing`);
  mkdirSync(dirname(to), { recursive: true });
  cpSync(source, to, { recursive: statSync(source).isDirectory() });
}

const quiet = { configFile: false, logLevel: "warn" };

const folders = new Set();
const host = await build({
  ...quiet,
  root: web,
  base: "./",
  publicDir: false,
  // The host is one module of about 750 kB, 215 kB compressed, served from the machine itself.
  build: { outDir: out, emptyOutDir: true, chunkSizeWarningLimit: 1000 },
});
for (const folder of rendered(host)) folders.add(folder);

const pluginsDir = join(web, "plugins");
const plugins = existsSync(pluginsDir) ? readdirSync(pluginsDir).sort() : [];
for (const name of plugins) {
  const source = join(pluginsDir, name);
  const dir = join(out, "plugins", name);
  const manifest = existsSync(join(source, "plugin.json"))
    ? JSON.parse(readFileSync(join(source, "plugin.json"), "utf8"))
    : {};
  const built = await build({
    ...quiet,
    root: web,
    base: "./",
    publicDir: false,
    build: {
      outDir: dir,
      emptyOutDir: true,
      // A renderer's chunk is a few megabytes, loaded only where its view opens.
      chunkSizeWarningLimit: 5000,
      lib: { entry: join(source, "index.ts"), formats: ["es"], fileName: () => "index.js" },
      rolldownOptions: { output: { minify: true } },
    },
  });
  for (const folder of rendered(built)) folders.add(folder);
  const styles = manifest.styles ?? [];
  for (const sheet of styles) copied(join("web", "plugins", name, sheet), join(dir, sheet), name);
  for (const { from, to } of manifest.copy ?? [])
    copied(from, to.startsWith("/") ? join(out, to) : join(dir, to), name);
  writeFileSync(join(dir, "plugin.json"), `${JSON.stringify({ api: API, module: "index.js", styles }, null, 2)}\n`);
}

let packages;
try {
  packages = licences(folders);
} catch (error) {
  // A refused build leaves nothing for the package to carry.
  rmSync(out, { recursive: true, force: true });
  throw error;
}
copied(join("docs", "design", "tokens.css"), join(out, "tokens.css"), "host");
// The host's mathematics, `workbench.math`, which the page loads at its first formula.
const katex = join("src", "nanopnp", "gui", "web", "assets", "katex");
for (const file of ["katex.min.js", "katex.min.css", "fonts"])
  copied(join(katex, file), join(out, "katex", file), "host");
copied(join(katex, "LICENSE.katex"), join(out, "licences", "LICENSE.katex"), "host");
copied(join("web", "src", "workbench-api.d.ts"), join(out, "workbench-api.d.ts"), "host");
copied(join("web", "src", "scenes.d.ts"), join(out, "scenes.d.ts"), "host");
mkdirSync(join(out, "licences"), { recursive: true });
for (const text of new Set(packages.map((p) => p.text)))
  copied(join("web", "licences", text), join(out, "licences", text), "host");
writeFileSync(join(out, "licences", "packages.json"), `${JSON.stringify(packages, null, 2)}\n`);
console.log(`web: built the host and ${plugins.length} plugin(s) into ${out}; ${packages.length} bundled packages`);
