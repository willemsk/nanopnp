// VER-103 (g) and (x), VER-118 (p) and VER-129 (f), on the page's side: the shared equations over the gallery's recorded scene.

import { beforeEach, expect, test } from "vitest";
import type { EquationsScene, EquationTerm } from "../../src/scenes";
import { type Answers, answersOf } from "../answers";
import { press } from "../browser";
import { type Mounted, mountView } from "../mount";
import { all, answering, copied, eventually, one, pointerAway, probeOf } from "./helpers";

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

// -- VER-129 (f): the terms' chips --------------------------------------------------------------------------------

const chip = (view: Mounted, name: string): HTMLButtonElement => one(view, `[data-chip="${name}"]`);
const placed = (): { block: string; term: EquationTerm }[] =>
  scene().blocks.flatMap((block) => (block.terms ?? []).map((term) => ({ block: block.id, term })));
const joined = (): { block: string; term: EquationTerm } => {
  const [part] = placed().filter(({ term }) => term.mark !== null);
  if (part === undefined) throw new Error("the recorded gallery joins no part to an equation");
  return part;
};
const marked = (view: Mounted): Element[] => all(view, "[data-marked]");

test("test_ver129_f_each_chip_is_a_button_named_by_its_term_and_its_state", async () => {
  const view = await equations();
  for (const { block, term } of placed()) {
    const drawn = one<HTMLButtonElement>(view, `[data-block='${block}'] [data-chip="${term.name}"]`);
    // The name begins with what the chip shows (WCAG 2.2 2.5.3).
    const words = [term.verified ? term.name : `${term.name} Unverified`, "in force"];
    if (term.state === "fixed") words.push("fixed");
    await expect.element(drawn).toHaveRole("button");
    await expect.element(drawn).toHaveAccessibleName(words.join(", "));
    expect(drawn.getAttribute("aria-pressed")).toBe(term.state === "fixed" ? null : String(term.state === "on"));
    if (term.why !== null) expect(drawn.getAttribute("aria-description")).toContain(term.why);
  }
  expect(all(view, "[data-chip]")).toHaveLength(placed().length);
  expect(placed().filter(({ term }) => !term.verified)).toHaveLength(1);
});

test("test_ver129_f_a_press_sends_the_write_the_scene_names_with_its_context_and_keeps_the_focus", async () => {
  const view = await equations();
  const { block, term } = joined();
  const { writes, context } = scene();
  answering(answers, view, "set-term", () => {
    // What the server draws once the term is out: its chip among the terms not used, off.
    const now = structuredClone(scene());
    const from = now.blocks.find((each) => each.id === block);
    if (from) from.terms = (from.terms ?? []).filter((each) => each.name !== term.name);
    now.out = [{ ...term, state: "off", why: "It is out.", mark: null, write: { field: "out", value: [] } }];
    answers["gallery/equations"] = now;
  });
  await press(() => chip(view, term.name));
  await eventually(() => all(view, "[data-terms='out'] [data-chip]").map((each) => each.dataset.chip)).toEqual([
    term.name,
  ]);
  expect(view.writes).toMatchObject([{ name: writes?.set, values: { ...context, ...term.write } }]);
  expect(chip(view, term.name).getAttribute("aria-pressed")).toBe("false");
  expect(one(view, "[data-terms='out'] li").textContent).toContain("It is out.");
  await eventually(() => document.activeElement).toBe(chip(view, term.name));
  // A second press sends the write of the scene drawn since, and never the first one's again.
  await press(() => chip(view, term.name));
  await eventually(() => view.writes.length).toBe(2);
  expect(view.writes[1].values).toEqual({ ...context, field: "out", value: [] });
});

test("test_ver129_f_a_chip_that_leads_shows_its_field_and_sends_no_write", async () => {
  const view = await equations();
  const [lead] = placed().filter(({ term }) => term.leads !== null);
  await press(() => chip(view, lead.term.name));
  await eventually(() => view.executed).toEqual([
    { id: "app:show-field", args: { item: lead.term.leads?.item, path: lead.term.leads?.field } },
  ]);
  expect(view.writes).toEqual([]);
});

test("test_ver129_f_a_fixed_chip_gives_its_reason_and_is_not_pressed", async () => {
  const view = await equations();
  const [fixed] = placed().filter(({ term }) => term.state === "fixed");
  await expect.element(chip(view, fixed.term.name)).toHaveAttribute("aria-disabled", "true");
  await press(() => chip(view, fixed.term.name));
  await eventually(() => one(view, ".np-views-readout").textContent).toContain(fixed.term.why);
  expect(view.writes).toEqual([]);
  expect(view.executed).toEqual([]);
});

test("test_ver129_f_the_focus_marks_the_terms_place_and_nothing_else", async () => {
  const view = await equations();
  const equation = (id: string): Element => one(view, `[data-block='${id}'] > .np-views-equation-math`);
  expect(marked(view)).toEqual([]);
  for (const { block, term } of placed()) {
    chip(view, term.name).focus();
    const place = term.mark === null ? equation(block) : equation(block).querySelector(`[data-term="${term.mark}"]`);
    expect(place, term.name).not.toBeNull();
    expect(marked(view)).toEqual([place]);
  }
  (document.activeElement as HTMLElement).blur();
  expect(marked(view)).toEqual([]);
  // The marks are no part of what is read out or copied.
  expect(probeOf<{ mathml: number }>(view).mathml).toBe(scene().blocks.length);
  expect(await copied(view, "copy-latex")).not.toContain("htmlData");
});
