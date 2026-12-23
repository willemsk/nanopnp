// VER-107 (n), on the page's side: Meso over a model that supplies its outline, the recorded charged tube.

import { beforeAll, beforeEach, expect, test } from "vitest";
import type { Marks } from "../../src/scenes";
import { all, eventually, type Field, found, pressed } from "../frame/frame";
import { type OpenPage, openPage } from "../page";

const MODEL = "charged-tube";
const ITEM = `continuum/${MODEL}`;
const MARKS = `meso/marks?model=${MODEL}`;
const MAP_VIEW = `views:map?${Object.entries({ item: ITEM, model: MODEL, source: "meso/map", title: `Map, ${MODEL}` })
  .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
  .join("&")}`;
const row = (tool: string): string => `[data-tool-row='${ITEM}#meso:${tool}']`;
const form = (tool: string, inner: string): string => `[data-region='properties'] [data-tool='meso:${tool}'] ${inner}`;

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("meso/charged-tube");
});
beforeEach(() => page.fresh());

/** The fields of a tool's form that a build would read, which the outline supplied leaves unread. */
const building = (tool: string): (Field & { held: string | null })[] =>
  (page.answers[`meso/pane?item=${ITEM}&tool=meso:${tool}`] as { sections: { fields: never[] }[] }).sections
    .flatMap((each) => each.fields as (Field & { held: string | null })[])
    .filter(({ id }) => id !== "built-over" && !id.startsWith("look.") && !id.startsWith("point."));

test("test_ver107_n_a_supplied_outlines_rows_show_no_state_held_and_edit_opens_its_loop", {
  tags: ["ci"],
}, async () => {
  const loop: [number, number][] = [
    [2.5, -5.2],
    [7.5, -5.2],
    [7.5, 5.2],
    [2.5, 5.2],
  ];
  page.answers["write/meso/set"] = () => {
    const marks = page.answers[MARKS] as Marks;
    marks.vertices = { points: loop, closed: true, layer: "contour", chosen: null, selected: [] };
    marks.writes = { vertex: "meso/vertex", choose: "meso/choose" };
    const topics = ["continuum:model", "meso:look"];
    queueMicrotask(() => page.changed(...topics));
    return new Blob([JSON.stringify({ value: true, topics })]);
  };
  await page.execute("app:suite-meso");
  await eventually(() => page.state().selection).toBe(ITEM);
  for (const [tool, title] of [
    ["density", "Density"],
    ["outline", "Outline"],
  ]) {
    await pressed(`${row(tool)}[data-state='none']`);
    await eventually(() => all(row(tool))[0]?.title).toBe(`${title}: outline supplied`);
    await found(form(tool, "[data-field='built-over']"));
    const fields = building(tool);
    expect(fields.length).toBeGreaterThan(0);
    for (const { id, held } of fields) {
      expect(held).toBeTruthy();
      await eventually(() => all(form(tool, `[data-field='${id}'] [data-held]`))[0]?.textContent).toBe(held);
    }
  }
  await found(`${row("charge")}[data-state='built']`);
  await pressed(form("outline", "button[data-action='edit']"));
  await eventually(() => (page.probe(MAP_VIEW) as { vertices: unknown } | undefined)?.vertices).toEqual(loop);
  expect(page.writes.filter((each) => each.name === "meso/set").map((each) => each.values)).toEqual([
    { root: "/project", item: ITEM, tool: "meso:outline", action: "edit" },
  ]);
  await page.quiet();
  expect(page.errors).toEqual([]);
});
