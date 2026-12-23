// VER-106 (k), on the page's side: Molecular over a model of a PQR file, the recorded charged tube.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { all, eventually, type Field, found, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";

const MODEL = "charged-tube";
const ITEM = `molecular/${MODEL}`;
/** The tools that build a molecular model, which a PQR file leaves nothing to. */
const BUILDING = ["prepare", "ensemble", "protonation", "edit"];
const STRUCTURE = `views:molecule?${Object.entries({
  item: ITEM,
  model: MODEL,
  part: "structure",
  source: "molecular/scene",
  title: `Structure, ${MODEL}`,
})
  .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
  .join("&")}`;
const row = (tool: string): string => `[data-tool-row='${ITEM}#molecular:${tool}']`;
const form = (tool: string, inner: string): string =>
  `[data-region='properties'] [data-tool='molecular:${tool}'] ${inner}`;

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("molecular/charged-tube");
});
beforeEach(() => page.fresh());

type Held = Field & { held: string | null };
const fields = (tool: string): Held[] =>
  (page.answers[`molecular/pane?item=${ITEM}&tool=molecular:${tool}`] as { sections: { fields: Held[] }[] }).sections
    .flatMap((each) => each.fields)
    .filter(({ id }) => !id.startsWith("look."));

test("test_ver106_k_a_pqr_models_building_rows_show_no_state_their_values_held_and_view_draws", {
  tags: ["ci"],
}, async () => {
  await page.execute("app:suite-molecular");
  await eventually(() => page.state().selection).toBe(ITEM);
  const states = page.answers["molecular/states"] as Record<string, Record<string, { state: string; word: string }>>;
  const titles = Object.fromEntries(
    (page.answers["molecular/tools"] as { id: string; title: string }[]).map((each) => [each.id, each.title]),
  );
  for (const tool of BUILDING) {
    const { state, word } = states[ITEM][`molecular:${tool}`];
    expect(state).toBe("none");
    expect(word).not.toBe("");
    await pressed(`${row(tool)}[data-state='none']`);
    await eventually(() => all(row(tool))[0]?.title).toBe(`${titles[`molecular:${tool}`]}: ${word}`);
    await found(form(tool, "[data-table='built']"));
    expect(fields(tool).length).toBeGreaterThan(0);
    for (const { id, held } of fields(tool)) {
      expect(held).toBeTruthy();
      await eventually(() => all(form(tool, `[data-field='${id}'] [data-held]`))[0]?.textContent).toBe(held);
    }
  }
  await pressed(row("view"));
  await eventually(() => (page.probe(STRUCTURE) as { loads: number } | undefined)?.loads ?? 0).toBeGreaterThan(0);
  await eventually(() => (page.probe(STRUCTURE) as { busy: boolean }).busy).toBe(false);
  expect(all(".np-ViewRefusal:not([hidden])")).toEqual([]);
  await page.quiet();
  expect(page.errors).toEqual([]);
});
