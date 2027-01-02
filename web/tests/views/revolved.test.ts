// VER-112 (d), on the page's side: a field revolved about the axis, over the gallery's recorded scene.

import { beforeEach, expect, test } from "vitest";
import { userEvent } from "vitest/browser";
import type { RevolvedHead } from "../../src/scenes";
import type { Arrays } from "../../src/workbench-api";
import { type Answers, answersOf } from "../answers";
import { frames as animated } from "../browser";
import { type Mounted, mountView } from "../mount";
import { eventually, inked, makes, one, pointerAway, probeOf, TOPIC, takeContext } from "./helpers";

/** The grey a part the field does not map takes on the light theme's canvas, #bcb8ae. */
const LIGHT_GREY = [0xbc / 255, 0xb8 / 255, 0xae / 255];

type Point = [number, number, number];

interface Probe {
  parts: { id: string; mapped: boolean; opacity: number; shown: boolean; triangles: number; colours: Point | null }[];
  camera: { position: Point; focal: Point; angle: number };
  frames: number;
  contextLost: number;
}

let answers: Answers;
beforeEach(async () => {
  await pointerAway();
  answers = await answersOf("gallery/solved");
});

const probe = (view: Mounted): Probe => probeOf<Probe>(view);
async function turned(): Promise<Mounted> {
  const view = await mountView(
    "views:revolved",
    { source: "gallery/revolved", quantity: "c_Na+_mol_m3" },
    answers,
    [800, 600],
  );
  await eventually(() => probe(view).frames).toBeGreaterThan(0);
  return view;
}

test("test_ver112_d_the_revolution_draws_each_part_of_the_librarys_scene", async () => {
  // A part dropped, drawn from the wrong array or coloured by the bar where the field does not map it differs from
  // the scene.
  const view = await turned();
  const { head, arrays } = answers["gallery/revolved?quantity=c_Na+_mol_m3"] as Arrays;
  const { parts } = head as unknown as RevolvedHead;
  const drawn = probe(view);
  expect(drawn.parts.map(({ id, triangles, mapped, opacity }) => ({ id, triangles, mapped, opacity }))).toEqual(
    parts.map(({ id, triangles, values }) => ({
      id,
      triangles: arrays[triangles].values.length / 3,
      mapped: values !== null,
      opacity: 1,
    })),
  );
  expect(drawn.parts.every((part) => part.shown)).toBe(true);
  const grey = drawn.parts.filter((part) => !part.mapped);
  for (const { colours } of grey) {
    for (const [k, channel] of (colours ?? [0, 0, 0]).entries()) expect(channel).toBeCloseTo(LIGHT_GREY[k], 6);
  }
  expect(grey.map((part) => part.id)).toContain("boundary");
  expect(grey.length).toBeLessThan(drawn.parts.length);
  expect(drawn.contextLost).toBe(0);
});

test("test_ver124_g_a_revolution_read_again_keeps_the_objects_of_unchanged_parts_and_deletes_the_others", async () => {
  const { head, arrays } = answers["gallery/revolved?quantity=c_Na+_mol_m3"] as Arrays;
  head.topics = [TOPIC];
  const made = makes();
  const view = await turned();
  const { parts, bars } = head as unknown as RevolvedHead;
  const ids = parts.map((part) => part.id);
  const measured = <T>(name: string): T => view.handle.measures?.[name]() as T;
  const objects = measured<number>("objects");
  // An actor, a mapper, a normals' filter and its input for each part, and the field's table.
  expect(objects).toBe(4 * parts.length + 1);
  const readAgain = async (): Promise<void> => {
    const { frames } = probe(view);
    const reads = view.leftOut.length;
    view.changed(TOPIC);
    await eventually(() => view.leftOut.length).toBe(reads + 1);
    await eventually(() => probe(view).frames).toBeGreaterThan(frames);
  };

  // A part's opacity and the bar's range are drawn on the objects that stand.
  parts[1].opacity = 0.5;
  const [low, high] = bars.field.span;
  bars.field.span = [low, 2 * high];
  const { actors } = made;
  const mapper = actors[0].getMapper();
  await readAgain();
  expect(measured("kept")).toEqual(ids);
  expect(actors).toHaveLength(parts.length);
  expect(probe(view).parts[1].opacity).toBe(0.5);
  expect(mapper?.getScalarRange()).toEqual([low, 2 * high]);

  const triangles = arrays[parts[1].triangles];
  triangles.values = triangles.values.slice(0, triangles.values.length - 3);
  triangles.shape = [triangles.shape[0] - 1, 3];
  await readAgain();
  expect(measured("kept")).toEqual(ids.filter((id) => id !== parts[1].id));
  expect(measured("objects")).toBe(objects);
  expect(actors.map((each) => each.isDeleted())).toEqual([false, true, false, false, false]);

  view.close();
  expect(actors.every((each) => each.isDeleted())).toBe(true);
  expect(mapper?.isDeleted()).toBe(true);
});

test("test_ver124_j_a_revolution_whose_context_the_browser_took_and_one_that_rested_are_drawn_again", async () => {
  const view = await turned();
  await keyed(view, "{ArrowRight}");
  const { camera, parts } = probe(view);
  const ink = await inked(view);
  expect(ink).toBeGreaterThan(1000);
  const asked = view.asked.length;
  const same = async (): Promise<void> => {
    expect(probe(view).camera).toEqual(camera);
    expect(probe(view).parts).toEqual(parts);
    expect(await inked(view)).toBe(ink);
    expect(view.asked).toHaveLength(asked);
  };
  let { frames } = probe(view);
  takeContext(view);
  await eventually(() => probe(view).contextLost).toBe(1);
  await eventually(() => probe(view).frames).toBeGreaterThan(frames);
  await same();

  ({ frames } = probe(view));
  view.handle.rest?.();
  expect(view.element.querySelector("canvas")).toBeNull();
  view.handle.wake?.();
  view.handle.resize?.();
  await eventually(() => probe(view).frames).toBeGreaterThan(frames);
  await same();
  expect(probe(view).contextLost).toBe(1);
});

test("test_ver124_i_a_revolution_first_shown_a_part_while_it_rests_fits_once_a_part_is_drawn", async () => {
  // Fitted with nothing visible, the camera would stand 1 nm from the origin, inside the pore.
  const { camera } = probe(await turned());
  const { head } = answers["gallery/revolved?quantity=c_Na+_mol_m3"] as Arrays;
  head.topics = [TOPIC];
  const { parts } = head as unknown as RevolvedHead;
  const show = (shown: boolean): void => {
    for (const part of parts) part.shown = shown;
  };
  show(false);
  const view = await turned();
  const readAgain = async (shown: boolean): Promise<void> => {
    show(shown);
    const reads = view.leftOut.length;
    view.changed(TOPIC);
    await eventually(() => view.leftOut.length).toBe(reads + 1);
    await animated(2);
  };
  view.handle.rest?.();
  await readAgain(true);
  await readAgain(false);
  view.handle.wake?.();
  await readAgain(true);
  expect(probe(view).camera).toEqual(camera);
});

/** Press a key and return the camera of the frame drawn after it. */
async function keyed(view: Mounted, key: string): Promise<Probe["camera"]> {
  const { frames } = probe(view);
  one(view, ".np-revolved").focus();
  await userEvent.keyboard(key);
  await eventually(() => probe(view).frames).toBeGreaterThan(frames);
  return probe(view).camera;
}
/** Whether each coordinate stands within `relative` of its own size. */
const close = (a: Point, b: Point, relative: number): boolean =>
  a.every((each, at) => Math.abs(each - b[at]) <= relative * Math.abs(b[at]) + 1e-8);

test("test_ver112_d_the_revolutions_keys_turn_and_zoom_it_and_0_fits_it_again", async () => {
  const view = await turned();
  const fitted = probe(view).camera;
  for (const key of ["{ArrowRight}", "{ArrowUp}"]) {
    const camera = await keyed(view, key);
    expect(close(camera.position, fitted.position, 1e-5), key).toBe(false);
    expect(close(camera.focal, fitted.focal, 1e-5), key).toBe(true);
  }
  expect((await keyed(view, "+")).angle).toBeLessThan(fitted.angle);
  const again = await keyed(view, "0");
  expect(close(again.position, fitted.position, 1e-6)).toBe(true);
  expect(again.angle).toBeCloseTo(fitted.angle, 6);
});
