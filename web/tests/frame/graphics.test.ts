// VER-124 (i): which views keep their graphics memory (WB-146): eight at most, the hidden ones shown longest ago giving
// theirs up, each taking it back as it is shown, by its tab or by a return to its suite, and drawing the newest of what
// it heard meanwhile.

import { beforeAll, beforeEach, expect, onTestFinished, test } from "vitest";
import { commands } from "vitest/browser";
import type { MapHead } from "../../src/scenes";
import type { Arrays, ViewContext, ViewHandle } from "../../src/workbench-api";
import { frames, scheme } from "../browser";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import { eventually, first, pressed } from "./frame";

let page: OpenPage;
let workspace: typeof import("../../src/platform/workspace").workspace;
beforeAll(async () => {
  page = await openPage("continuum/charged-tube");
  // The page's own module, imported after it, as `openPage` imports it.
  ({ workspace } = await import("../../src/platform/workspace"));
});
beforeEach(async () => {
  await commands.mouse([{ do: "move", x: window.innerWidth - 1, y: window.innerHeight - 1 }]);
  await page.fresh();
  workspace.closeAll();
});

/** The graphics views of a kind registered for the test, each by its number: whether it is awake. */
function counted(): Map<number, boolean> {
  const awake = new Map<number, boolean>();
  const mount = (_element: HTMLElement, { subject }: ViewContext): ViewHandle => {
    const n = Number(subject.n);
    awake.set(n, true);
    return { rest: () => awake.set(n, false), wake: () => awake.set(n, true), dispose: () => awake.delete(n) };
  };
  const title = ({ subject }: ViewContext): string => `View ${subject.n}`;
  onTestFinished(workspace.register({ kind: "graphics:counted", title, mount }, "graphics"));
  return awake;
}
const resting = (awake: Map<number, boolean>): number[] => [...awake].filter(([, each]) => !each).map(([n]) => n);

/** Open views of the kind, each a tab of one area, the last in front, each once the one before it is mounted. */
async function opened(awake: Map<number, boolean>, ...numbers: number[]): Promise<void> {
  for (const n of numbers) {
    workspace.open("graphics:counted", { n: String(n) });
    await eventually(() => awake.has(n)).toBe(true);
    await frames(2);
  }
}

test("test_ver124_i_of_nine_graphics_views_the_hidden_one_shown_longest_ago_rests_until_it_is_shown", async () => {
  const awake = counted();
  workspace.show("continuum");
  await opened(awake, 1);
  workspace.show("meso");
  await opened(awake, 2, 3, 4, 5, 6, 7, 8);
  expect(resting(awake)).toEqual([]);
  await opened(awake, 9);
  // Eight are awake, the one in front among them.
  await eventually(() => resting(awake)).toEqual([1]);

  // Back to its suite, the first is awake again and the next longest hidden rests.
  workspace.show("continuum");
  await eventually(() => resting(awake)).toEqual([2]);
  workspace.show("meso");
  await frames(3);
  expect(resting(awake)).toEqual([2]);

  // Shown by its tab, the second is awake: the first was seen after the third.
  await pressed("[role='tab'][title='View 2']");
  await eventually(() => resting(awake)).toEqual([3]);
});

test("test_ver124_i_no_graphics_view_that_is_shown_rests_however_many_are", async () => {
  const awake = counted();
  await opened(awake, 1);
  for (let n = 2; n <= 10; n += 1) {
    await opened(awake, n);
    expect(workspace.split(n % 2 ? "right" : "down")).toBe(true);
    await frames(2);
  }
  expect(workspace.areaCount()).toBe(10);
  expect(resting(awake)).toEqual([]);
});

const MODEL = "charged-tube";
const SUBJECT = { item: `continuum/${MODEL}`, model: MODEL, source: "continuum/mesh", title: "Mesh", tool: "mesh" };
const SCENE = `continuum/mesh?model=${MODEL}&tool=mesh`;

interface Probe {
  layers: string[];
  camera: { centre: number[]; scale: number };
  frames: number;
  scene: number;
  theme: string;
  pixels: [number, number];
  canvasCreated: number;
  contextLost: number;
}

test("test_ver124_i_a_map_hidden_and_rested_draws_the_newest_scene_and_theme_when_its_suite_is_shown", async () => {
  await scheme("light");
  const awake = counted();
  workspace.show("continuum");
  workspace.open("views:map", SUBJECT);
  const id = workspace.active()?.id ?? "";
  const probe = (): Probe => page.probe(id) as unknown as Probe;
  await eventually(() => probe()?.frames).toBeGreaterThan(0);
  await pressed(`[data-view-id='${id}'] [data-tool='zoom-in']`);
  await still(() => [probe().camera, probe().frames]);
  const before = probe();
  expect(before.canvasCreated).toBe(1);

  workspace.show("meso");
  await opened(awake, 1, 2, 3, 4, 5, 6, 7);
  expect(probe().pixels[0]).toBeGreaterThan(0);
  await opened(awake, 8);
  await eventually(() => probe().pixels).toEqual([0, 0]);

  // While it rests its topic and the theme are heard, and nothing is drawn.
  const head = (page.answers[SCENE] as Arrays).head as unknown as MapHead;
  const [topic] = head.topics;
  head.layers = head.layers.slice(0, 1);
  page.changed(topic);
  await eventually(() => probe().scene).toBe(before.scene + 1);
  await scheme("dark");
  await eventually(() => probe().theme).toBe("dark");
  await page.quiet();
  expect([probe().frames, probe().pixels]).toEqual([before.frames, [0, 0]]);
  expect(page.errors).toEqual([]);

  const asked = page.asked.filter((each) => each === SCENE).length;
  workspace.show("continuum");
  await eventually(() => probe().frames).toBeGreaterThan(before.frames);
  await page.quiet();
  const after = probe();
  expect(after.camera).toEqual(before.camera);
  expect(after.layers).toEqual(head.layers.map((each) => each.id));
  expect([after.canvasCreated, after.contextLost]).toEqual([2, 0]);
  expect(page.asked.filter((each) => each === SCENE)).toHaveLength(asked);
  const canvas = first<HTMLCanvasElement>(`[data-view-id='${id}'] canvas`);
  expect(canvas.getContext("webgl2")?.isContextLost()).toBe(false);
  expect(resting(awake)).toHaveLength(1);
});
