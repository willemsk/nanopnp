// Build the workbench's front end into src/nanopnp/gui/workbench/static/, which git ignores and the
// sdist and the wheel carry (SPECIFICATION.md ADR-004's packaging NOTE; CON-07, CON-09).
//
// In order: build the host; build each folder of plugins/ as one ES module, its dynamic imports as
// chunks beside it, then copy what its plugin.json names and write the built plugin.json; copy the
// design's tokens, the fonts, KaTeX, the plugin interface's files and the licence texts. Last, refuse a package the
// builds bundled whose licence is off licences/index.json's list or whose text licences/ lacks, and
// remove what they built: a package npm installed and no build rendered ships nothing. `npm run
// build` first applies patches/, failing on a package that a patch does not fit, and type-checks.
//
// `node build.mjs --watch <file>` builds nothing at its start. On each change under web/src/, web/plugins/,
// web/index.html, web/fonts.css or docs/design/tokens.css it rebuilds the host and the plugins that change
// reaches through their imports, copies the shared files again, and writes into <file>
// the names of what it rebuilt. It checks the licences of what it rebuilt but removes nothing they refuse,
// type-checks nothing, and ends at the end of its standard input or on an interrupt. `nanopnp gui --dev` runs it
// from a checkout.
//
// A plugin's source plugin.json may hold `styles`, its style sheets relative to its folder, which are
// copied as they are, and `copy`, a list of `{ from, to }`: `from` relative to the repository's root,
// a file or a folder; `to` relative to the plugin's built folder, or to the built front end's own
// folder where it starts with `/`. A missing `from` refuses the build.
import {
  cpSync,
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  renameSync,
  rmSync,
  statSync,
  watch,
  writeFileSync,
} from "node:fs";
import { dirname, join, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "vite";

const web = dirname(fileURLToPath(import.meta.url));
const root = resolve(web, "..");
const out = join(root, "src", "nanopnp", "gui", "workbench", "static");
const API = 0;
const watched = process.argv[2] === "--watch" ? process.argv[3] : undefined;
if (process.argv[2] === "--watch" && !watched) throw new Error("Usage: node build.mjs --watch <file>");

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
const pluginsDir = join(web, "plugins");
const tokens = join(root, "docs", "design", "tokens.css");
const faces = join(web, "fonts.css");

/**
 * Build the host. Under --watch it replaces its own files alone, as emptying its folder would remove the plugins: once
 * the build has written its files, it removes those of its folder `assets/` that the build did not write, so that a
 * build that fails leaves the files it found, which the page in `index.html` names.
 */
async function buildHost() {
  const result = await build({
    ...quiet,
    root: web,
    base: "./",
    publicDir: false,
    // The host is one module of about 750 kB, 215 kB compressed, served from the machine itself.
    build: { outDir: out, emptyOutDir: watched === undefined, chunkSizeWarningLimit: 1000 },
  });
  if (watched !== undefined) {
    const written = new Set([result].flat().flatMap((each) => each.output.map((item) => item.fileName)));
    for (const name of readdirSync(join(out, "assets")))
      if (!written.has(`assets/${name}`)) rmSync(join(out, "assets", name), { recursive: true, force: true });
  }
  return result;
}

/** Build one folder of plugins/, then copy what its plugin.json names and write the built plugin.json. */
async function buildPlugin(name) {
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
  const styles = manifest.styles ?? [];
  for (const sheet of styles) copied(join("web", "plugins", name, sheet), join(dir, sheet), name);
  for (const { from, to } of manifest.copy ?? [])
    copied(from, to.startsWith("/") ? join(out, to) : join(dir, to), name);
  writeFileSync(join(dir, "plugin.json"), `${JSON.stringify({ api: API, module: "index.js", styles }, null, 2)}\n`);
  return built;
}

/** Copy the design's tokens, the fonts and the plugin interface's files, which no build renders. */
function copyShared() {
  copied(join("docs", "design", "tokens.css"), join(out, "tokens.css"), "host");
  // The faces that the page draws in, and their licences beside the other licence texts.
  const fonts = join("web", "vendor", "fonts");
  copied(join("web", "fonts.css"), join(out, "fonts.css"), "host");
  for (const file of readdirSync(join(root, fonts))) {
    if (file.endsWith(".woff2")) copied(join(fonts, file), join(out, "fonts", file), "host");
    else if (file.startsWith("LICENSE.")) copied(join(fonts, file), join(out, "licences", file), "host");
  }
  copied(join("web", "src", "workbench-api.d.ts"), join(out, "workbench-api.d.ts"), "host");
  copied(join("web", "src", "scenes.d.ts"), join(out, "scenes.d.ts"), "host");
}

const plugins = () => (existsSync(pluginsDir) ? readdirSync(pluginsDir).sort() : []);

// The watch. A change reaches the host or a plugin through the imports from its entry, found by reading the sources:
// web/index.html's scripts for the host, plugins/<name>/index.ts for a plugin. An import of a declaration file
// renders nothing and is not followed. A file no import reaches inside a plugin's folder, its plugin.json or a
// style sheet it copies, is that plugin's.

const SCRIPT = /\.(?:[cm]?[jt]sx?|css)$/;
const IMPORTS = [
  /\bfrom\s*["']([^"']+)["']/g,
  /\bimport\s*["']([^"']+)["']/g,
  /\bimport\(\s*["']([^"']+)["']\s*\)/g,
  /@import\s+(?:url\()?["']([^"']+)["']/g,
  /<script[^>]*\bsrc="([^"]+)"/g,
];

/** Every file under a folder, as absolute paths. */
function filesUnder(folder) {
  if (!existsSync(folder)) return [];
  return readdirSync(folder, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => join(entry.parentPath, entry.name));
}

/** The file an import names, or undefined for a package's or one that is missing. */
function resolved(importer, specifier) {
  if (!specifier.startsWith(".") && !specifier.startsWith("/")) return undefined;
  const base = specifier.startsWith("/") ? join(web, specifier) : resolve(dirname(importer), specifier);
  const bare = base.replace(/\.[cm]?js$/, "");
  const candidates = [base, `${bare}.ts`, `${bare}.tsx`, `${base}.ts`, `${base}.tsx`, `${base}.js`, `${base}.css`];
  candidates.push(`${base}.d.ts`, join(base, "index.ts"), join(base, "index.tsx"));
  return candidates.find((candidate) => existsSync(candidate) && statSync(candidate).isFile());
}

/** Each source file's importers. */
function importers() {
  const found = new Map();
  const html = join(web, "index.html");
  for (const file of [html, ...filesUnder(join(web, "src")), ...filesUnder(pluginsDir)]) {
    if (file !== html && !SCRIPT.test(file)) continue;
    let text;
    try {
      text = readFileSync(file, "utf8");
    } catch {
      continue; // removed since the folder was listed
    }
    for (const pattern of IMPORTS) {
      for (const [, specifier] of text.matchAll(pattern)) {
        const target = resolved(file, specifier);
        if (target === undefined || target.endsWith(".d.ts")) continue;
        if (!found.has(target)) found.set(target, new Set());
        found.get(target).add(file);
      }
    }
  }
  return found;
}

/** The host, `host`, or the plugin whose entry a file is. */
function entryOf(file) {
  if (file === join(web, "index.html")) return "host";
  const parts = relative(pluginsDir, file).split(sep);
  return parts.length === 2 && parts[1] === "index.ts" && !parts[0].startsWith("..") ? parts[0] : undefined;
}

/** What a change of these files rebuilds: the host and the plugins whose imports reach one. */
function targetsOf(files) {
  const by = importers();
  const targets = new Set();
  for (const file of files) {
    const seen = new Set([file]);
    const todo = [file];
    let reached = false;
    while (todo.length > 0) {
      const next = todo.pop();
      const entry = entryOf(next);
      if (entry !== undefined) {
        targets.add(entry);
        reached = true;
      }
      for (const importer of by.get(next) ?? []) {
        if (seen.has(importer)) continue;
        seen.add(importer);
        todo.push(importer);
      }
    }
    const parts = relative(pluginsDir, file).split(sep);
    const plugin = parts.length > 1 && !parts[0].startsWith("..") ? parts[0] : undefined;
    if (!reached && plugin !== undefined && existsSync(join(pluginsDir, plugin, "index.ts"))) targets.add(plugin);
  }
  return [...targets].sort((a, b) => (a === "host" ? -1 : b === "host" ? 1 : a.localeCompare(b)));
}

/**
 * Write the names of what a round rebuilt into the watched file whole, so that no reader sees it half written. On
 * Windows a file a reader holds open cannot be replaced, so the rename is tried again for a while.
 */
async function announce(file, count, built) {
  const partial = `${file}.partial`;
  writeFileSync(partial, `${JSON.stringify({ count, built })}\n`);
  for (let attempt = 1; ; attempt += 1) {
    try {
      renameSync(partial, file);
      return;
    } catch (error) {
      if (attempt >= 50 || !["EPERM", "EBUSY", "EACCES"].includes(error?.code)) throw error;
      await new Promise((done) => setTimeout(done, 20));
    }
  }
}

function watchSources(file) {
  const pending = new Set();
  let timer;
  let running = false;
  let ending = false;
  let count = 0;

  async function rebuild(files) {
    const shared = files.some((each) => each === tokens || each === faces || each.endsWith(".d.ts"));
    const targets = targetsOf(files);
    if (targets.length === 0 && !shared) return;
    const started = performance.now();
    const built = [];
    for (const target of targets) {
      try {
        const result = target === "host" ? await buildHost() : await buildPlugin(target);
        licences(rendered(result));
        built.push(target);
      } catch (error) {
        console.error(`web: the rebuild of ${target} failed: ${error instanceof Error ? error.message : error}`);
      }
    }
    copyShared();
    if (built.length === 0 && !shared) return;
    count += 1;
    await announce(file, count, built);
    const what = built.length > 0 ? built.join(", ") : "the shared files";
    console.error(`web: rebuilt ${what} in ${((performance.now() - started) / 1000).toFixed(1)} s`);
  }

  // A round that fails says why and leaves the watch running; one under way when the watch ends is let finish, so
  // that the end leaves no build half written.
  async function round() {
    if (running) return;
    running = true;
    try {
      while (pending.size > 0 && !ending) {
        const files = [...pending];
        pending.clear();
        await rebuild(files);
      }
    } catch (error) {
      console.error(`web: a rebuild failed: ${error instanceof Error ? error.message : error}`);
    } finally {
      running = false;
    }
    if (ending) process.exit(0);
    if (pending.size > 0) later();
  }

  function end() {
    ending = true;
    if (!running) process.exit(0);
  }

  // An editor's save is several events: the round starts once they have settled.
  function later() {
    clearTimeout(timer);
    timer = setTimeout(round, 150);
  }

  function heard(folder, only) {
    return (_event, name) => {
      if (!name) return;
      const path = join(folder, name.toString());
      const base = path.split(sep).at(-1);
      if (only !== undefined && path !== only) return;
      if (base.startsWith(".") || base.endsWith("~")) return;
      pending.add(path);
      later();
    };
  }

  // A folder removed under a watcher, as a checkout of another branch does, ends that watcher alone; it is said.
  const watchers = [
    watch(join(web, "src"), { recursive: true }, heard(join(web, "src"))),
    ...(existsSync(pluginsDir) ? [watch(pluginsDir, { recursive: true }, heard(pluginsDir))] : []),
    watch(web, heard(web, join(web, "index.html"))),
    watch(web, heard(web, faces)),
    watch(dirname(tokens), heard(dirname(tokens), tokens)),
  ];
  for (const watcher of watchers)
    watcher.on("error", (error) => console.error(`web: a folder is no longer watched: ${error.message}`));
  console.log(`web: watching the front end's source; a change builds again what it reaches`);
  process.stdin.on("end", end);
  process.stdin.on("error", end);
  // A terminal's Ctrl+C reaches the watch as it reaches `nanopnp gui --dev`, whose process group it shares.
  process.on("SIGINT", end);
  process.on("SIGTERM", end);
  process.stdin.resume();
}

if (watched === undefined) {
  const folders = new Set();
  for (const folder of rendered(await buildHost())) folders.add(folder);
  const names = plugins();
  for (const name of names) for (const folder of rendered(await buildPlugin(name))) folders.add(folder);
  let packages;
  try {
    packages = licences(folders);
  } catch (error) {
    // A refused build leaves nothing for the package to carry.
    rmSync(out, { recursive: true, force: true });
    throw error;
  }
  copyShared();
  // The host's mathematics, `workbench.math`, which the page loads at its first formula.
  const katex = join("web", "vendor", "katex");
  for (const file of ["katex.min.js", "katex.min.css", "fonts"])
    copied(join(katex, file), join(out, "katex", file), "host");
  copied(join(katex, "LICENSE.katex"), join(out, "licences", "LICENSE.katex"), "host");
  mkdirSync(join(out, "licences"), { recursive: true });
  for (const text of new Set(packages.map((p) => p.text)))
    copied(join("web", "licences", text), join(out, "licences", text), "host");
  writeFileSync(join(out, "licences", "packages.json"), `${JSON.stringify(packages, null, 2)}\n`);
  console.log(`web: built the host and ${names.length} plugin(s) into ${out}; ${packages.length} bundled packages`);
} else {
  watchSources(watched);
}
