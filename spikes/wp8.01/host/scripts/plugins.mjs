// npm run plugins: build each plugin's front end into its Python package, then its wheel into ../wheels/.
import { execSync } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";

const run = (command, cwd) => execSync(command, { cwd, stdio: "inherit" });
run("node scripts/shared.mjs", ".");
for (const name of readdirSync("../plugins")) {
  const dir = `../plugins/${name}`;
  if (!existsSync(`${dir}/node_modules`)) run("npm ci", dir);
  run("npm run build", dir);
  run("uv build --wheel --out-dir ../../wheels", dir);
}
