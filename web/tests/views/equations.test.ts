// VER-103 (g) and (x) and VER-118 (p), on the page's side: the shared equations over the gallery's recorded scene.

import { beforeEach, expect, test } from "vitest";
import type { EquationsScene } from "../../src/scenes";
import { type Answers, answersOf } from "../answers";
import { type Mounted, mountView } from "../mount";
import { all, copied, one, pointerAway } from "./helpers";

let answers: Answers;
beforeEach(async () => {
  await pointerAway();
  answers = await answersOf("gallery/solved");
});

const scene = (): EquationsScene => answers["gallery/equations"] as EquationsScene;
const equations = (): Promise<Mounted> => mountView("views:equations", { source: "gallery/equations" }, answers);

test("test_ver103_g_the_equations_view_draws_each_block_with_mathml", async () => {
  const view = await equations();
  const shown = all(view, ".np-views-equation").map((block) => ({
    id: block.dataset.block,
    mathml: block.querySelectorAll(":scope > .np-views-equation-math math").length,
    errors: block.querySelectorAll(".katex-error, [data-error]").length,
  }));
  expect(shown.length).toBeGreaterThan(0);
  expect(shown).toEqual(scene().blocks.map(({ id }) => ({ id, mathml: 1, errors: 0 })));
});

test("test_ver118_p_an_unverified_block_draws_its_mark_named_by_its_sentence", async () => {
  const view = await equations();
  const marked = scene().blocks.filter((each) => (each.unverified ?? []).length > 0);
  expect(marked).toHaveLength(1);
  const words = `No analytic case verifies ${marked[0].unverified?.[0]}.`;
  const mark = one(view, `[data-block='${marked[0].id}'] [data-unverified]`);
  expect(all(view, "[data-unverified]")).toEqual([mark]);
  await expect.element(mark).toHaveRole("note");
  await expect.element(mark).toHaveAccessibleName(words);
  expect(mark.textContent).toBe("Unverified");
  expect(mark.title).toBe(words);
});

test("test_ver103_x_the_equations_copy_latex_holds_each_blocks_latex", async () => {
  const view = await equations();
  expect(await copied(view, "copy-latex")).toBe(
    `${scene()
      .blocks.map((each) => each.latex)
      .join("\n\n")}\n`,
  );
});
