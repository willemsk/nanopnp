// VER-120 (i)'s two walks of the project tree, which each recorded state of a project takes: every row pressed and
// *Back* over them all, and the marks of what is changed or refused.

import { expect } from "vitest";
import { userEvent } from "vitest/browser";
import type { OpenPage } from "../page";
import { all, button, eventually, found, items, pressed } from "./frame";

export const TREE = "[data-region='rail'] [data-project-tree]";
export const STUDIES = `${TREE} .np-StudyRow`;
export const MODELS = ["molecular", "continuum", "physics"] as const;
export const CHARGE_MAP = "meso:charge";
const OVERVIEW = "study:overview";
const OPEN_STUDIES = `${TREE} [role='row'][aria-expanded='true']:has(.np-StudyRow)`;

/** Where the tab stands: its suite, its selected item and the tool the row pressed named. */
export interface Place {
  suite: string;
  item: string | null;
  tool: string | null;
}
export const placeOf = (page: OpenPage): Place => {
  const { suite, selection, tool } = page.state() as { suite: string; selection: string | null; tool: string | null };
  return { suite, item: selection, tool };
};
export const stands = async (page: OpenPage, suite: string, item: string, tool: string): Promise<void> =>
  eventually(() => placeOf(page)).toEqual({ suite, item, tool });
export const back = (): Promise<void> => userEvent.keyboard("{Alt>}{ArrowLeft}{/Alt}");

export interface Model {
  name: string;
  item: string;
  fork: boolean;
  users: number;
}
export interface Study {
  name: string;
  models: Record<string, Model>;
}
export const treeOf = (page: OpenPage) => page.answers["frame/tree"] as { studies: Study[]; unused: number };

/** The row `<item>#<tool>` of the tree; *Overview* is the study's own. */
export function toolRow(row: string): string {
  const [item, tool] = row.split("#");
  return tool === OVERVIEW ? `${TREE} [data-item='${item}'] .np-StudyName` : `[data-tool-row='${row}']`;
}

/** Unfold `study` in the tree, where it is not the one unfolded. */
export async function unfold(page: OpenPage, study: string): Promise<void> {
  if (page.state().study !== study) await pressed(`${TREE} [data-item='study/${study}'] .np-Chevron`);
  await found(`${TREE} [data-results='${study}']`);
}

async function pressRow(page: OpenPage, row: string): Promise<void> {
  if (!row.includes("#")) return pressed(`${TREE} [data-item='${row}'] .np-RowLabel`);
  await pressed(toolRow(row));
  // *Charge map* asks before it pairs the study's two models.
  if (!row.endsWith(`#${CHARGE_MAP}`)) return;
  const asked = (): boolean => all("[role='alertdialog']").length > 0;
  await eventually(() => asked() || page.state().tool === CHARGE_MAP).toBe(true);
  if (asked()) await button("Pair the models", "[role='alertdialog']");
}

/** How long a walk may take: it shows some 50 places, each with its form and views, which took up to 68 s on CI; and the
 * mark that leaves it to CI (RUL-0.1015-4). */
export const WALK = { timeout: 180_000, tags: ["ci"] };

/** Press each row of the study at `at` and check where the tab then stands, then *Back* over them all. */
export async function walked(page: OpenPage, at: number): Promise<void> {
  const { studies } = treeOf(page);
  const study = studies[at];
  const item = `study/${study.name}`;
  const named = MODELS.map((kind) => `${kind}/${study.models[kind].name}`);
  // The pair the study's own row opens, as the server's write answers it.
  page.answers["write/study/open"] = { select: named[1], tool: CHARGE_MAP };
  await unfold(page, study.name);
  await eventually(() => all(OPEN_STUDIES).length).toBe(1);

  const others = studies.map((each) => `study/${each.name}`).filter((each) => each !== item);
  await page.quiet();
  const listed = all(`${TREE} [role='row'] .np-Row`)
    .map(({ dataset }) => dataset.toolRow ?? dataset.item ?? (dataset.results === undefined ? null : "results"))
    .filter((row): row is string => row !== null && !others.includes(row));
  expect(listed.filter((row) => !row.includes("#"))).toEqual([item, ...named, "results"]);
  // Meso's tools stand before Continuum's under the continuum model, and the study's own last.
  expect(listed.filter((row) => row.startsWith(`${named[1]}#`)).map((row) => row.split("#")[1].split(":")[0])).toEqual([
    "meso",
    "meso",
    "continuum",
    "continuum",
    "continuum",
    "meso",
  ]);
  expect(listed.slice(-5, -1)).toEqual([
    `${named[1]}#${CHARGE_MAP}`,
    ...["setup", "sweep", "runs"].map((tool) => `${item}#study:${tool}`),
  ]);

  // Each model's own row is pressed again last, once another of its tools was shown.
  const rows = listed.filter((row) => row !== "results");
  const shown = new Map<string, string>();
  const states = Object.assign(
    {},
    ...MODELS.map((kind) => page.answers[`${kind}/states`]),
    page.answers["meso/states"],
  ) as Record<string, Record<string, { held?: boolean }>>;
  const places: Place[] = [];
  for (const row of [...rows, ...named]) {
    const [of, pressedTool] = row.split("#");
    // A model's own row opens the first of its tools whose form is not held (WB-152).
    const tools = rows.filter((each) => each.startsWith(`${of}#`)).map((each) => each.split("#")[1]);
    const first = tools.find((each) => states[of]?.[each]?.held !== true) ?? "";
    const tool = pressedTool ?? (of === item ? OVERVIEW : (shown.get(of) ?? first));
    await pressRow(page, row);
    const place = { suite: tool.split(":")[0], item: of, tool };
    await eventually(() => placeOf(page)).toEqual(place);
    await found(`[data-region='properties'] [data-tool='${tool}']`);
    if (tool !== CHARGE_MAP) shown.set(of, tool);
    if (JSON.stringify(places.at(-1)) !== JSON.stringify(place)) places.push(place);
  }
  for (const place of places.slice(0, -1).reverse()) {
    await back();
    await eventually(() => placeOf(page)).toEqual(place);
  }
  await eventually(() => all(OPEN_STUDIES).length).toBe(1);
  await page.quiet();
  expect(page.errors).toEqual([]);
}

/** Check each row's marks against the project's items, and what *Changed only* leaves of the tree. */
export async function marked(page: OpenPage): Promise<void> {
  const holding = (mark: "changed" | "refused"): Set<string> =>
    new Set(
      Object.entries(items(page)).flatMap(([kind, held]) =>
        held.filter((each) => each[mark]).map((each) => `${kind}/${each.name}`),
      ),
    );
  const [changed, refused] = [holding("changed"), holding("refused")];
  const { studies } = treeOf(page);
  const modelsOf = (study: Study): string[] => Object.values(study.models).map((each) => each.item);
  for (const study of studies) {
    await unfold(page, study.name);
    for (const each of [`study/${study.name}`, ...modelsOf(study)]) {
      const marks = (kind: string): number => all(`${TREE} [data-item='${each}'] ${kind}`).length;
      await eventually(() => [marks(".np-Mark"), marks(".np-Refused")]).toEqual([
        Number(changed.has(each)),
        Number(refused.has(each)),
      ]);
    }
  }
  await page.execute("app:changed-only");
  const kept = studies.filter(
    (study) => changed.has(`study/${study.name}`) || modelsOf(study).some((each) => changed.has(each)),
  );
  await eventually(() => all(STUDIES).length).toBe(kept.length);
  for (const study of kept) {
    await unfold(page, study.name);
    const rows = (): string[] => all(`${TREE} [data-item]:not(.np-StudyRow)`).map((each) => each.dataset.item ?? "");
    await eventually(() => rows().toSorted()).toEqual(
      [...new Set(modelsOf(study))].filter((each) => changed.has(each)).toSorted(),
    );
  }
  await page.quiet();
  expect(page.errors).toEqual([]);
}
