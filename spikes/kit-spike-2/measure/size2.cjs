// What a candidate cost: hand-written lines of the host and of each plugin (src/shared excluded), the
// host's built files, each plugin's built files, and what npm installed.
//   node measure/size2.cjs <candidate dir>
const fs = require("fs"), path = require("path"), zlib = require("zlib");
const dir = process.argv[2];
const SKIP = new Set(["node_modules", "dist", "demo", "static", ".venv", ".build-venv", "shared", "lib", "labextension", "__pycache__"]);
const walk = (d, skip = false) => (fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? (skip && SKIP.has(e.name) ? [] : walk(path.join(d, e.name), skip)) : [path.join(d, e.name)])) : []);
const CODE = new Set([".ts", ".tsx", ".js", ".jsx", ".cjs", ".mjs", ".css", ".vue", ".html", ".py"]);
const count = (files) => {
  const by = {};
  for (const file of files) {
    const ext = path.extname(file);
    if (!CODE.has(ext) || /\.d\.ts$|\.config\.|lock/.test(file)) continue;
    const n = fs.readFileSync(file, "utf8").split("\n").filter((l) => l.trim() && !/^\s*(\/\/|\/\*|\*|<!--|#)/.test(l)).length;
    by[ext.slice(1)] = (by[ext.slice(1)] || 0) + n;
  }
  return { ...by, total: Object.values(by).reduce((a, b) => a + b, 0) };
};
const built = (d) => { const files = walk(d); return { files: files.length, bytes: files.reduce((a, f) => a + fs.statSync(f).size, 0), gzip: files.reduce((a, f) => a + zlib.gzipSync(fs.readFileSync(f)).length, 0) }; };
const locks = walk(dir, true).filter((f) => path.basename(f) === "package-lock.json" || path.basename(f) === "yarn.lock");
const packages = (lock) => (lock.endsWith(".json") ? Object.keys(JSON.parse(fs.readFileSync(lock, "utf8")).packages || {}).filter(Boolean).length : (fs.readFileSync(lock, "utf8").match(/^"?[^\s#].*:$/gm) || []).length);
const plugins = {};
for (const name of fs.existsSync(path.join(dir, "plugins")) ? fs.readdirSync(path.join(dir, "plugins")) : []) {
  const root = path.join(dir, "plugins", name);
  if (!fs.statSync(root).isDirectory()) continue;
  const statics = walk(root).filter((f) => f.includes(`${path.sep}static${path.sep}`));
  plugins[name] = { handLines: count(walk(root, true)), built: { files: statics.length, bytes: statics.reduce((a, f) => a + fs.statSync(f).size, 0), gzip: statics.reduce((a, f) => a + zlib.gzipSync(fs.readFileSync(f)).length, 0) } };
}
const out = {
  host: { handLines: count([...walk(path.join(dir, "src"), true), ...["index.html"].map((f) => path.join(dir, f)).filter(fs.existsSync)]), built: built(path.join(dir, "dist")) },
  plugins,
  npm: Object.fromEntries(locks.map((l) => [path.relative(dir, l), packages(l)])),
  hostDependencies: fs.existsSync(path.join(dir, "package.json")) ? Object.keys(JSON.parse(fs.readFileSync(path.join(dir, "package.json"), "utf8")).dependencies || {}) : [],
};
fs.writeFileSync(path.join(dir, "size.json"), JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
