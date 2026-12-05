// npm run shared: copy each file of ../shared/web, the one source, over its copy in the host's and each
// plugin's src/shared/. A bundle reads its own copy; a tree holds only the files it imports.
import { copyFileSync, existsSync, readdirSync } from "node:fs";

const source = "../shared/web";
const trees = ["src/shared", ...readdirSync("../plugins").map((name) => `../plugins/${name}/src/shared`)];
for (const tree of trees.filter((tree) => existsSync(tree))) {
  for (const file of readdirSync(tree).filter((file) => existsSync(`${source}/${file}`))) {
    copyFileSync(`${source}/${file}`, `${tree}/${file}`);
  }
}
