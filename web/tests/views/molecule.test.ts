// VER-103 (g), (l), (o), (w) and (x), on the page's side: the shared molecule, drawn by Mol*, over the gallery's
// recorded scenes. A molecule moved between the page's areas is linked.test.ts's.

import { beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { commands, userEvent } from "vitest/browser";
import type { MoleculeScene } from "../../src/scenes";
import { type Answers, answersOf } from "../answers";
import { frames, press, saved, scheme } from "../browser";
import { type Mounted, mountView } from "../mount";
import {
  all,
  answering,
  contextOf,
  eventually,
  inked,
  leadsOn,
  NEXT,
  one,
  pixels,
  pointerAway,
  probeOf,
  refuseContexts,
  shot,
  still,
  TOPIC,
  takeContext,
  tool,
} from "./helpers";

const SCENE = "gallery/molecule";
const RESIDUES = ["A:1", "A:2", "A:3"];
/** How far a camera that is kept, or stood at a point, may be from it, in Å. */
const KEPT_A = 1e-6;
/** The frames without a draw after which the molecule's camera has stopped. */
const RESTED = 20;
/** A pixel is drawn where its colour lies this far from the background's, its channels summed. */
const INK = 60;
/** A pixel is deep in the drawing where each pixel within this of it is drawn too. */
const DEPTH = 3;
/** A panel large enough for the small helix, a strip some pixels wide, to be drawn deeper than that. */
const LARGE: [number, number] = [860, 860];
const SPACING_PX = 8;

type Point = [number, number, number];
interface Camera {
  position: Point;
  target: Point;
  up: Point;
}

interface Probe {
  camera: Camera;
  linked: boolean;
  builds: number;
  busy: boolean;
  canvases: number;
  draws: number;
  loads: number;
  picked: string[];
  background: string;
  switches: { id: string; on: boolean }[];
  contextLost: number;
  clicks: number;
  clicked: string | null;
}

let answers: Answers;
beforeEach(async () => {
  await pointerAway();
  answers = await answersOf("gallery/solved");
});

const scene = (): MoleculeScene => answers[SCENE] as MoleculeScene;
const probe = (view: Mounted): Probe => probeOf<Probe>(view);

/** Wait until the molecule is loaded and its camera has stopped. */
async function rested(view: Mounted): Promise<Probe> {
  await eventually(() => probe(view).busy).toBe(false);
  await still(() => [probe(view).draws, probe(view).camera], RESTED);
  return probe(view);
}
async function molecule(size: [number, number] = [640, 480]): Promise<Mounted> {
  const view = await mountView("views:molecule", { source: SCENE }, answers, size);
  expect(view.refusal()).toBeNull();
  await eventually(() => probe(view).loads).toBeGreaterThan(0);
  await rested(view);
  return view;
}
/** Change the scene the server answers and name its topic: the view reads it again. */
function changed(view: Mounted, change: Partial<MoleculeScene>): void {
  Object.assign(scene(), change);
  view.changed(TOPIC);
}

test("test_ver103_g_the_molecule_view_builds_its_viewer_once", { tags: ["ci"] }, async () => {
  const view = await molecule();
  view.changed(TOPIC);
  await rested(view);
  const { builds, canvases, draws } = probe(view);
  expect([builds, canvases]).toEqual([1, 1]);
  expect(draws).toBeGreaterThanOrEqual(1);
});

// -- VER-124 (i), (j): the graphics memory given up and taken back -------------------------------------------------------

/** The molecule turned, so that its camera is no scene's own, and what it then draws. */
async function posed(view: Mounted): Promise<{ camera: Camera; ink: number }> {
  one(view, ".np-views-molecule-holder").focus();
  await userEvent.keyboard("{ArrowRight}{ArrowUp}");
  const { camera } = await rested(view);
  return { camera, ink: await inked(view) };
}
/** Check that the molecule draws again by a context of its own, its camera as it was and no scene read. */
async function drawnAgain(view: Mounted, { camera, ink }: { camera: Camera; ink: number }): Promise<void> {
  await eventually(() => contextOf(view).isContextLost()).toBe(false);
  const found = await rested(view);
  for (const each of ["position", "target", "up"] as const)
    for (const [axis, value] of found.camera[each].entries())
      expect(Math.abs(value - camera[each][axis])).toBeLessThanOrEqual(KEPT_A);
  expect(found.canvases).toBe(1);
  // Mol*'s own smoothing of the edges may move a few pixels between two drawings of one scene.
  expect(Math.abs((await inked(view)) - ink)).toBeLessThanOrEqual(0.05 * ink);
  expect(view.asked.filter((each) => each === SCENE)).toHaveLength(1);
  expect(view.refusal()).toBeNull();
}

for (const [given, builds] of [
  ["given_back", 1],
  ["not_given_back", 2],
] as const) {
  test(`test_ver124_j_a_molecule_whose_context_the_browser_took_and_${given}_is_drawn_again`, {
    tags: ["ci"],
  }, async () => {
    const view = await molecule();
    const before = await posed(view);
    expect(before.ink).toBeGreaterThan(200);
    const extension = contextOf(view).getExtension("WEBGL_lose_context");
    if (builds === 2 && extension !== null) vi.spyOn(extension, "restoreContext").mockImplementation(() => undefined);
    takeContext(view);
    await eventually(() => probe(view).contextLost).toBe(1);
    await drawnAgain(view, before);
    expect(probe(view).builds).toBe(builds);
  });
}

test("test_ver124_j_a_molecule_given_no_context_is_built_when_it_is_next_shown", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const before = await posed(view);
  // The lost context's own extension is held, and gives nothing back.
  const extension = contextOf(view).getExtension("WEBGL_lose_context");
  if (extension !== null) vi.spyOn(extension, "restoreContext").mockImplementation(() => undefined);
  takeContext(view);
  await eventually(() => probe(view).contextLost).toBe(1);
  const given = refuseContexts();
  await expect.poll(() => view.refusal(), { timeout: 5000 }).toContain("no graphics memory");
  await eventually(() => probe(view).busy).toBe(false);
  expect(all(view, "canvas")).toHaveLength(0);
  given();
  view.handle.wake?.();
  view.handle.resize?.();
  await eventually(() => all(view, "canvas").length).toBe(1);
  await drawnAgain(view, before);
});

test("test_ver124_j_a_molecule_given_no_context_builds_no_viewer_for_a_scene_until_it_is_given_one", {
  tags: ["ci"],
}, async () => {
  const view = await molecule();
  const extension = contextOf(view).getExtension("WEBGL_lose_context");
  if (extension !== null) vi.spyOn(extension, "restoreContext").mockImplementation(() => undefined);
  takeContext(view);
  await eventually(() => probe(view).contextLost).toBe(1);
  const given = refuseContexts();
  await expect.poll(() => view.refusal(), { timeout: 5000 }).toContain("no graphics memory");
  await eventually(() => probe(view).busy).toBe(false);
  const { builds } = probe(view);

  changed(view, { background: "#204060" });
  await eventually(() => view.asked.filter((each) => each === SCENE)).toHaveLength(2);
  await frames(5);
  await eventually(() => probe(view).busy).toBe(false);
  expect(probe(view).builds).toBe(builds);
  expect(view.refusal()).toContain("no graphics memory");

  given();
  changed(view, { background: "#604020" });
  await eventually(() => probe(view).builds).toBe(builds + 1);
  await rested(view);
  expect(all(view, "canvas")).toHaveLength(1);
  expect(view.refusal()).toBeNull();
});

test("test_ver124_i_a_molecule_that_rests_wakes_to_the_scene_read_meanwhile_and_shows_the_next", {
  tags: ["ci"],
}, async () => {
  const view = await molecule();
  const { camera } = await posed(view);
  const context = contextOf(view);
  view.handle.rest?.();
  await eventually(() => context.isContextLost()).toBe(true);
  await eventually(() => probe(view).busy).toBe(false);
  const { draws } = probe(view);
  changed(view, { background: "#204060" });
  await eventually(() => view.asked.filter((each) => each === SCENE)).toHaveLength(2);
  await frames(5);
  expect([probe(view).draws, probe(view).busy]).toEqual([draws, false]);

  view.handle.wake?.();
  view.handle.resize?.();
  await eventually(() => probe(view).background).toBe("#204060");
  const woken = await rested(view);
  expect(woken.draws).toBeGreaterThan(draws);
  for (const [axis, value] of woken.camera.position.entries())
    expect(Math.abs(value - camera.position[axis])).toBeLessThanOrEqual(KEPT_A);
  expect([woken.builds, woken.contextLost]).toEqual([1, 0]);
  expect(view.asked.filter((each) => each === SCENE)).toHaveLength(2);

  changed(view, { background: "#604020" });
  await eventually(() => probe(view).background).toBe("#604020");
  expect((await rested(view)).draws).toBeGreaterThan(woken.draws);
});

// -- (l): the residues picked ---------------------------------------------------------------------------------------

/** The window's points deep inside what the canvas draws, the nearest its middle first: a click there lands on it. */
async function drawnPoints(view: Mounted, count = 24): Promise<{ x: number; y: number }[]> {
  const canvas = one<HTMLCanvasElement>(view, "canvas");
  const { data, width, height } = await shot(canvas);
  const colour = (at: number): number => (data[4 * at] << 16) | (data[4 * at + 1] << 8) | data[4 * at + 2];
  const counts = new Map<number, number>();
  for (let at = 0; at < width * height; at += 1) counts.set(colour(at), (counts.get(colour(at)) ?? 0) + 1);
  // The background is the canvas's commonest colour.
  const [back] = [...counts].reduce((most, each) => (each[1] > most[1] ? each : most));
  const inked = (x: number, y: number): boolean => {
    if (x < 0 || y < 0 || x >= width || y >= height) return false;
    const found = colour(y * width + x);
    const away = [16, 8, 0].map((shift) => Math.abs(((found >> shift) & 255) - ((back >> shift) & 255)));
    return away[0] + away[1] + away[2] > INK;
  };
  const deep: { x: number; y: number }[] = [];
  const span = [...Array(2 * DEPTH + 1).keys()].map((each) => each - DEPTH);
  for (let y = 0; y < height; y += 1)
    for (let x = 0; x < width; x += 1)
      if (inked(x, y) && span.every((dy) => span.every((dx) => inked(x + dx, y + dy)))) deep.push({ x, y });
  const mean = (axis: "x" | "y"): number => deep.reduce((sum, each) => sum + each[axis], 0) / deep.length;
  const [mx, my] = [mean("x"), mean("y")];
  deep.sort((a, b) => Math.hypot(a.x - mx, a.y - my) - Math.hypot(b.x - mx, b.y - my));
  const box = canvas.getBoundingClientRect();
  const scale = width / box.width;
  const points: { x: number; y: number }[] = [];
  for (const each of deep) {
    const point = { x: box.x + (each.x + 0.5) / scale, y: box.y + (each.y + 0.5) / scale };
    if (points.every((kept) => Math.hypot(kept.x - point.x, kept.y - point.y) >= SPACING_PX)) points.push(point);
    if (points.length === count) break;
  }
  expect(points.length).toBeGreaterThan(0);
  return points;
}

/** Answer the pick's write as the server does: the residue picked, and its key the answer. */
function picking(view: Mounted): void {
  answering<{ key: string }>(answers, view, "pick-residue", ({ key }) => {
    scene().picked = [key];
    return key;
  });
}
const pick = (key: string | null) => ({ name: "gallery/pick-residue", values: { source: "gallery", key }, files: {} });

test("test_ver103_l_a_residue_clicked_in_the_molecule_is_written_with_its_key", { tags: ["ci"] }, async () => {
  const view = await molecule(LARGE);
  picking(view);
  for (const point of await drawnPoints(view)) {
    const { clicks } = probe(view);
    await commands.mouse([{ do: "click", ...point }]);
    await eventually(() => probe(view).clicks).toBeGreaterThan(clicks);
    if (probe(view).clicked !== null) break;
  }
  const { clicked } = probe(view);
  expect(RESIDUES).toContain(clicked);
  expect(view.writes).toEqual([pick(clicked)]);
  await eventually(() => probe(view).picked).toEqual([clicked]);
});

/**
 * Click a molecule at the start of Mol*'s read of what it drew, and wait until the click is handled. The pointer's move
 * starts the read, whose fence is the sign to click at once; `answered` false has the graphics card never answer it.
 */
async function clickedAsItReads(given: { answered: boolean; turned?: boolean }): Promise<Mounted> {
  const view = await molecule(LARGE);
  picking(view);
  const [{ x, y }] = await drawnPoints(view);
  const { clicks } = probe(view);
  const canvas = one<HTMLCanvasElement>(view, "canvas");
  const context = WebGL2RenderingContext.prototype;
  const { clientWaitSync, fenceSync } = context;
  onTestFinished(() => {
    Object.assign(context, { clientWaitSync, fenceSync });
  });
  let atFence = false;
  if (!given.answered) context.clientWaitSync = () => context.TIMEOUT_EXPIRED;
  context.fenceSync = function (this: WebGL2RenderingContext, ...asked: Parameters<typeof fenceSync>) {
    context.fenceSync = fenceSync;
    queueMicrotask(() => {
      const mouse = { clientX: x, clientY: y, bubbles: true };
      canvas.dispatchEvent(new MouseEvent("mousedown", { ...mouse, buttons: 1 }));
      canvas.dispatchEvent(new MouseEvent("mouseup", { ...mouse, buttons: 0 }));
      if (given.turned) canvas.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }));
      atFence = true;
    });
    return fenceSync.apply(this, asked);
  };
  await commands.mouse([{ do: "move", x, y }]);
  await eventually(() => atFence).toBe(true);
  await eventually(() => probe(view).clicks).toBeGreaterThan(clicks);
  return view;
}

const AS_IT_READS = "test_ver103_l_a_click_made_while_the_molecule_reads_what_it_drew_picks_its_residue";

// After a redraw Mol* reads the residues under the pointer in the background, a few frames and longer on a busy
// computer, and gives up where the graphics card does not answer. A click made meanwhile found nothing, and nothing
// said so.
async function picksItsResidue(answered: boolean): Promise<void> {
  const view = await clickedAsItReads({ answered });
  const { clicked } = probe(view);
  expect(RESIDUES).toContain(clicked);
  expect(view.writes).toEqual([pick(clicked)]);
}

test("test_ver103_l_a_click_made_while_the_molecule_reads_what_it_drew_picks_its_residue", { tags: ["ci"] }, () =>
  picksItsResidue(true),
);

test(`${AS_IT_READS}_where_the_graphics_card_never_answers`, { tags: ["ci"] }, () => picksItsResidue(false));

test("test_ver103_l_a_click_whose_molecule_turns_before_it_is_read_picks_no_other_residue", {
  tags: ["ci"],
}, async () => {
  // The point clicked shows another residue once the molecule has turned.
  const view = await clickedAsItReads({ answered: false, turned: true });
  expect(probe(view).clicked).toBeNull();
  expect(view.writes).toEqual([]);
});

test("test_ver103_l_the_scenes_picked_residues_are_drawn_selected_with_no_file_read_again", {
  tags: ["ci"],
}, async () => {
  const view = await molecule();
  const { loads } = probe(view);
  const files = (): string[] => view.asked.filter((key) => key.includes("structure.pdb"));
  expect(files()).toHaveLength(1);
  changed(view, { picked: ["A:2"] });
  await eventually(() => probe(view).picked).toEqual(["A:2"]);
  await rested(view);
  expect(probe(view).loads).toBe(loads);
  expect(files()).toHaveLength(1);
  expect(probe(view).builds).toBe(1);
});

test("test_ver103_l_the_molecules_bar_shows_the_scenes_texts", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const text = (selector: string): string | null => one(view, `[data-bar] ${selector}`).textContent;
  const { bar } = scene();
  expect(bar?.title).toBe("Charge");
  expect(text(".np-views-molecule-bar-title")).toBe(bar?.title);
  expect(text("[data-end='low']")).toBe(bar?.low);
  expect(text("[data-end='high']")).toBe(bar?.high);
});

test("test_ver103_l_a_theme_background_follows_the_theme", { tags: ["ci"] }, async () => {
  const canvas = (): string =>
    getComputedStyle(document.documentElement).getPropertyValue("--canvas-plot").trim().toLowerCase();
  scene().background = "theme";
  const view = await molecule();
  const shown = [];
  for (const theme of ["dark", "light"] as const) {
    await scheme(theme);
    await eventually(() => probe(view).background).toBe(canvas());
    shown.push(probe(view).background);
  }
  expect(shown[0]).not.toBe(shown[1]);
});

// -- (o): the switches and the keys ---------------------------------------------------------------------------------

const SWITCH = "[data-switches] button[data-tool='one']";

test("test_ver103_o_a_molecules_switch_pressed_is_written_and_drawn_as_the_scene_says", { tags: ["ci"] }, async () => {
  const view = await molecule();
  answering<{ on: boolean }>(answers, view, "switch", ({ on }) => {
    for (const each of scene().switches ?? []) each.on = on;
  });
  const pressed = (): string | null => one(view, SWITCH).getAttribute("aria-pressed");
  expect(pressed()).toBe("false");
  await press(() => one(view, SWITCH));
  await eventually(() => probe(view).switches).toEqual([{ id: "one", on: true }]);
  expect(view.writes).toEqual([
    { name: "gallery/switch", values: { source: "gallery", id: "one", on: true }, files: {} },
  ]);
  await eventually(pressed).toBe("true");
});

test("test_ver103_o_the_molecules_keys_stand_under_its_canvas", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const texts = all(view, "[data-keys] .np-views-molecule-key").map((each) => each.textContent);
  expect(texts.length).toBeGreaterThan(0);
  expect(texts).toEqual(scene().keys?.map((each) => each.text));
  const canvas = one(view, "canvas").getBoundingClientRect();
  expect(one(view, "[data-keys]").getBoundingClientRect().top).toBeGreaterThanOrEqual(canvas.bottom - 1);
});

// -- (w): the camera, the strip and an empty scene ------------------------------------------------------------------

const distance = (a: Point, b: Point): number => Math.hypot(...a.map((each, at) => each - b[at]));
const apart = (a: Camera, b: Camera): number =>
  Math.max(distance(a.position, b.position), distance(a.target, b.target), distance(a.up, b.up));

/** Turn the molecule by two of its strip's tools; return the camera once it has stopped. */
async function turned(view: Mounted): Promise<Camera> {
  const before = probe(view).camera;
  await press(() => tool(view, "turn-left"));
  await press(() => tool(view, "turn-up"));
  const { camera } = await rested(view);
  expect(distance(camera.position, before.position)).toBeGreaterThan(1e-3);
  return camera;
}

test("test_ver103_w_a_molecule_keeps_its_camera_through_a_new_look_of_the_same_framing", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const { loads } = probe(view);
  const camera = await turned(view);
  answers[SCENE] = answers[`${SCENE}?representation=ball_and_stick`];
  view.changed(TOPIC);
  await eventually(() => probe(view).loads).toBeGreaterThan(loads);
  expect(apart((await rested(view)).camera, camera)).toBeLessThanOrEqual(KEPT_A);
});

test("test_ver103_w_a_molecule_fits_again_once_its_framing_changes", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const fitted = probe(view).camera;
  const camera = await turned(view);
  changed(view, { framing: "tiny-1" });
  await eventually(() => distance(probe(view).camera.position, camera.position)).toBeGreaterThan(1e-3);
  const after = (await rested(view)).camera;
  expect(apart(after, camera)).toBeGreaterThan(KEPT_A);
  expect(apart(after, fitted)).toBeLessThanOrEqual(1e-3);
});

test("test_ver103_w_top_stands_the_camera_on_the_axis_on_the_cis_side", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const before = probe(view).camera;
  await press(() => tool(view, "top"));
  const { camera } = await rested(view);
  const [low, high] = scene().axis ?? [Number.NaN, Number.NaN];
  const middle = (low + high) / 2;
  expect(distance(camera.target, [0, 0, middle])).toBeLessThanOrEqual(KEPT_A);
  expect(Math.hypot(camera.position[0], camera.position[1])).toBeLessThanOrEqual(KEPT_A);
  expect(camera.position[2]).toBeGreaterThan(middle);
  const away = distance(before.position, before.target);
  expect(Math.abs(distance(camera.position, camera.target) / away - 1)).toBeLessThanOrEqual(1e-9);
});

test("test_ver125_j_a_switch_is_drawn_as_its_icon_and_as_its_label_where_the_strip_has_no_such_icon", {
  tags: ["ci"],
}, async () => {
  scene().switches = [
    { id: "one", label: "One subunit", on: true, icon: "subunit" },
    { id: "cut", label: "Cut", on: false, icon: "clip" },
    { id: "plain", label: "Plain", on: false },
    { id: "unknown", label: "Unknown", on: true, icon: "constructor" },
  ];
  const view = await molecule();
  const drawn = scene().switches?.map(({ id }) => {
    const button = one(view, `[data-switches] button[data-tool='${id}']`);
    return [
      button.querySelector("svg.lucide-chart-pie, svg.lucide-scissors")?.classList[1] ?? button.textContent,
      button.getAttribute("aria-label"),
      button.getAttribute("aria-pressed"),
    ];
  });
  expect(drawn).toEqual([
    ["lucide-chart-pie", "One subunit", "true"],
    ["lucide-scissors", "Cut", "false"],
    ["Plain", "Plain", "false"],
    ["Unknown", "Unknown", "true"],
  ]);
});

test("test_ver103_w_the_scenes_switches_stand_in_the_tools_one_strip", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const strips = all(view, ".np-views-strip").map((strip) =>
    [...strip.children].map((each) => (each.matches("[role=separator]") ? "|" : (each as HTMLElement).dataset.tool)),
  );
  expect(strips).toHaveLength(1);
  const moves = ["turn-left", "turn-right", "turn-up", "turn-down", "zoom-in", "zoom-out", "fit"];
  expect(strips[0].slice(0, moves.length)).toEqual(moves);
  expect(strips[0].slice(-2)).toEqual(["|", "one"]);
});

test("test_ver103_w_an_empty_scene_shows_its_sentence_in_place_of_the_canvas", { tags: ["ci"] }, async () => {
  const view = await mountView("views:molecule", { source: SCENE, empty: "1" }, answers);
  await eventually(() => one(view, "[data-empty]").checkVisibility()).toBe(true);
  const said = (answers[`${SCENE}?empty=1`] as MoleculeScene).empty;
  expect(said).toBe("No structure yet: choose its file in Prepare structure.");
  expect(one(view, "[data-empty]").textContent).toBe(said);
  expect(all(view, "canvas").filter((each) => each.checkVisibility({ visibilityProperty: true }))).toEqual([]);
});

// -- (x): two molecules linked, and a picture -----------------------------------------------------------------------

test("test_ver103_x_two_molecules_pinned_by_link_share_the_camera_moved_in_either", { tags: ["ci"] }, async () => {
  const [one_, other] = [await molecule([600, 400]), await molecule([600, 400])];
  for (const view of [other, one_]) await press(() => tool(view, "link"));
  await eventually(() => [probe(one_).linked, probe(other).linked]).toEqual([true, true]);
  for (const [moved, follows] of [
    [one_, other],
    [other, one_],
  ]) {
    const camera = await turned(moved);
    await eventually(() => apart(probe(follows).camera, camera)).toBeLessThanOrEqual(KEPT_A);
  }
  await press(() => tool(one_, "link"));
  await eventually(() => probe(one_).linked).toBe(false);
});

test("test_ver103_x_a_molecules_save_png_is_a_picture_of_its_canvas", { tags: ["ci"] }, async () => {
  const view = await molecule();
  const files = saved();
  const { width, height } = one<HTMLCanvasElement>(view, "canvas");
  await press(() => tool(view, "save-png"));
  await eventually(() => files).toHaveLength(1);
  const [{ blob }] = files;
  expect([...new Uint8Array(await blob.slice(1, 4).arrayBuffer())]).toEqual(
    [..."PNG"].map((each) => each.charCodeAt(0)),
  );
  const picture = await pixels(blob);
  expect([picture.width, picture.height]).toEqual([width, height]);
});

test("test_ver126_m_a_molecule_not_drawn_leaves_its_reader_no_button_to_what_is_missing", {
  tags: ["ci"],
}, async () => {
  const key = `${SCENE}?empty=1`;
  answers[key] = { ...(answers[key] as MoleculeScene), next: NEXT };
  const view = await mountView("views:molecule", { source: SCENE, empty: "1" }, answers);
  await leadsOn(view, (answers[key] as MoleculeScene).empty ?? "");
});
