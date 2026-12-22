// A study's charge map, opened: it stands over the study's pair of models, so it asks first where the pair would change,
// then the write `open` pairs them and answers the item and tool to show, or the study's setup where it names no
// continuum model of the project.

import type { WorkbenchApi } from "../../src/workbench-api";

/** The study's own map, as far as a press needs it: each cell's id and the question it asks first. */
interface Asked {
  cells: { id: string; question: string }[];
  context: Record<string, string>;
}

/** Show the charge map of `study`; a question answered no shows nothing. */
export async function showChargeMap(workbench: WorkbenchApi, study: string): Promise<void> {
  const read = await workbench.server.read<Asked>("map", { study });
  const question = read.cells.find(({ id }) => id === `charge@${study}`)?.question ?? "";
  if (question !== "") {
    const asked = await workbench.commands.execute("app:ask", { question, label: "Pair the models" });
    if (asked !== true) return;
  }
  const { select, tool } = await workbench.server.write<{ select: string; tool: string }>("open", {
    root: read.context.root,
    study,
    pair: question !== "",
  });
  await workbench.commands.execute("app:show-tool", { item: select, tool });
}
