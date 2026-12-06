// After vite: copy the Mol* files the workbench ships today, byte for byte, beside the module, and check
// each against the sha256 its NOTICE.md records, so the trial measures the bytes users run.
import { createHash } from "node:crypto";
import { copyFileSync, readFileSync } from "node:fs";

const source = "../../../../src/nanopnp/gui/web/assets/molstar";
const notice = readFileSync(`${source}/NOTICE.md`, "utf8");
for (const file of ["molstar.js", "molstar.css"]) {
  const recorded = new RegExp("`" + file.replace(".", "\\.") + "`[^\\n]*sha256 `([0-9a-f]{64})`").exec(notice)?.[1];
  const actual = createHash("sha256").update(readFileSync(`${source}/${file}`)).digest("hex");
  if (actual !== recorded) throw new Error(`${file}: sha256 ${actual}, NOTICE.md records ${recorded}`);
  copyFileSync(`${source}/${file}`, `nanopnp_trial_molecule/static/${file}`);
}
// The licence ends .txt: the artifact host serves only listed extensions (REV-8.01-1).
copyFileSync(`${source}/LICENSE.molstar`, "nanopnp_trial_molecule/static/LICENSE.molstar.txt");
console.log("molstar: molstar.js and molstar.css copied, sha256 as recorded");
