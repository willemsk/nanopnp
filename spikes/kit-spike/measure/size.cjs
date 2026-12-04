// Counts what a candidate cost: hand-written lines by language (src/shared, the common data layer
// and drawings, excluded), the measured build's files, and what npm installed.
//   node measure/size.cjs <candidate dir>
const fs = require("fs"), path = require("path"), zlib = require("zlib");
const dir = process.argv[2];
const walk = (d) => (fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)])) : []);
const lines = {};
for (const file of walk(path.join(dir, "src"))) {
  if (file.includes(`${path.sep}shared${path.sep}`)) continue;
  const ext = path.extname(file).slice(1) || "other";
  const count = fs.readFileSync(file, "utf8").split("\n").filter((l) => l.trim() && !/^\s*(\/\/|\/\*|\*|<!--)/.test(l)).length;
  lines[ext] = (lines[ext] || 0) + count;
}
for (const extra of ["index.html", "keyboard.json"]) if (fs.existsSync(path.join(dir, extra))) lines[extra] = fs.readFileSync(path.join(dir, extra), "utf8").split("\n").filter((l) => l.trim()).length;
const dist = walk(path.join(dir, "dist")).map((f) => ({ file: path.relative(dir, f), bytes: fs.statSync(f).size, gzip: zlib.gzipSync(fs.readFileSync(f)).length }));
const own = dist.filter((f) => !/plotly/i.test(f.file));
const pkg = JSON.parse(fs.readFileSync(path.join(dir, "package.json"), "utf8"));
const lock = path.join(dir, "package-lock.json");
const installed = fs.existsSync(lock) ? Object.keys(JSON.parse(fs.readFileSync(lock, "utf8")).packages).filter((p) => p).length : null;
const out = {
  handLines: lines, handTotal: Object.entries(lines).filter(([k]) => k !== "keyboard.json").reduce((a, [, v]) => a + v, 0),
  distBytes: dist.reduce((a, f) => a + f.bytes, 0), distGzip: dist.reduce((a, f) => a + f.gzip, 0),
  distFiles: dist.length, largest: dist.sort((a, b) => b.bytes - a.bytes).slice(0, 4),
  note: "distGzip counts every file; Plotly is in all three, so compare ownGzip only if a candidate split it out", ownGzip: own.reduce((a, f) => a + f.gzip, 0),
  dependencies: Object.keys(pkg.dependencies || {}), devDependencies: Object.keys(pkg.devDependencies || {}), packagesInstalled: installed,
};
fs.writeFileSync(path.join(dir, "size.json"), JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
