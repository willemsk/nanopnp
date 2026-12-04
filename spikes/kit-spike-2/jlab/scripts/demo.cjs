// After the DEMO build of the host into demo/: each plugin's prebuilt extension under demo/plugins/<name>/,
// and demo/plugins.json listing them with relative bases, as the server's /api/plugins would.
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, ".."), out = path.join(root, "demo");
const list = [];
for (const name of ["fields", "table", "volume"]) {
  const statics = path.join(root, "plugins", name, `kitspike_${name}`, "static");
  const built = JSON.parse(fs.readFileSync(path.join(statics, "package.json"), "utf8"));
  fs.cpSync(statics, path.join(out, "plugins", name), { recursive: true });
  list.push({ name, version: built.version, base: `./plugins/${name}/`, package: built.name, api: built.kitspike.api, ...built.jupyterlab._build });
}
fs.writeFileSync(path.join(out, "plugins.json"), JSON.stringify(list, null, 2));
console.log(`demo/: ${list.map((p) => p.name).join(", ")}`);
