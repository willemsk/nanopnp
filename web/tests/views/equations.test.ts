// VER-103 (g) and (x), VER-118 (p) and VER-129 (f), on the page's side: the shared equations over the gallery's recorded scene.

import { beforeEach, expect, test } from "vitest";
import { userEvent } from "vitest/browser";
import type { EquationBlock, EquationsScene, EquationTerm, TermSwitch } from "../../src/scenes";
import { type Answers, answersOf } from "../answers";
import { press } from "../browser";
import { type Mounted, mountView } from "../mount";
import { all, answering, copied, eventually, one, pointerAway, probeOf, TOPIC } from "./helpers";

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
    // What the server draws once the term is out: the term among those to add.
    const now = structuredClone(scene());
    const from = now.blocks.find((each) => each.id === block);
    if (from) from.terms = (from.terms ?? []).filter((each) => each.name !== term.name);
    const out: EquationTerm = { ...term, state: "off", why: null, mark: null, write: { field: "out", value: [] } };
    now.offers = [{ term: out, latex: "- u c", goes: "Goes to the flux.", package: "nanopnp" }];
    answers["gallery/equations"] = now;
  });
  await press(() => chip(view, term.name));
  await eventually(() => all(view, "[data-offer]").map((each) => each.dataset.offer)).toEqual([term.name]);
  expect(view.writes).toMatchObject([{ name: writes?.set, values: { ...context, ...term.write } }]);
  await expect.element(chip(view, term.name)).toHaveAccessibleName(`Add ${term.name}`);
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

const drawnWith = async (change: (now: EquationsScene) => void): Promise<Mounted> => {
  const now = structuredClone(scene());
  change(now);
  answers["gallery/equations"] = now;
  return equations();
};
const SWITCH: TermSwitch = {
  field: "physics.flow",
  on: true,
  changed: "value",
  resets: true,
  help: null,
  notes: [],
  tone: null,
};
const chipIn = (block: EquationBlock, given: Partial<EquationTerm>): EquationTerm => ({
  ...(block.terms ?? [])[0],
  state: "off",
  why: null,
  verified: true,
  mark: null,
  write: null,
  leads: null,
  ...given,
});

test("test_ver129_f_the_chips_of_one_equation_are_one_stop_of_the_tab_key", async () => {
  const view = await equations();
  const row = all(view, "[role='toolbar'][aria-label^='Terms of']").find(
    (each) => each.querySelectorAll("button").length > 1,
  );
  if (row === undefined) throw new Error("the recorded gallery has no equation with two chips");
  const chips = [...row.querySelectorAll<HTMLElement>("button")];
  const stops = (): HTMLElement[] => chips.filter((each) => each.tabIndex === 0);
  expect(stops()).toEqual([chips[0]]);
  chips[0].focus();
  for (const [key, to] of [
    ["ArrowRight", 1],
    ["End", chips.length - 1],
    ["ArrowRight", 0],
    ["ArrowLeft", chips.length - 1],
    ["Home", 0],
  ] as const) {
    await userEvent.keyboard(`{${key}}`);
    expect(document.activeElement, key).toBe(chips[to]);
    expect(stops()).toEqual([chips[to]]);
  }
});

test("test_ver129_f_a_switch_says_its_state_its_mark_its_refusal_and_its_reset", async () => {
  const view = await drawnWith((now) => {
    const [block] = now.blocks;
    const write = { field: SWITCH.field, value: false };
    block.switches = [
      chipIn(block, { name: "Flow", state: "on", write, switch: { ...SWITCH, notes: ["Flow: pnp needs flow off."] } }),
      chipIn(block, {
        name: "Locked",
        state: "fixed",
        why: "The model keeps it.",
        switch: { ...SWITCH, field: "b", on: false, changed: null, resets: false },
      }),
    ];
  });
  await expect.element(chip(view, "Flow")).toHaveAccessibleName("Flow on, changed from its default");
  await expect.element(chip(view, "Locked")).toHaveAccessibleName("Locked off, fixed");
  expect(chip(view, "Locked").getAttribute("aria-description")).toContain("The model keeps it.");
  expect(all(view, "[data-reset]").map((each) => each.dataset.reset)).toEqual([SWITCH.field]);
  expect(one(view, ".np-views-term-note").textContent).toBe("Flow: pnp needs flow off.");
  // A switch has no place in the equation, so it marks none.
  chip(view, "Flow").focus();
  expect(marked(view)).toEqual([]);
});

test("test_ver129_f_an_equation_not_solved_keeps_its_card_and_says_why", async () => {
  const id = scene().blocks[0].id;
  const view = await drawnWith((now) => {
    const lead = { item: "physics/tube", field: "physics.flow", label: "Flow" };
    const [block] = now.blocks;
    Object.assign(block, { latex: "", marked: "", defines: [], unverified: [], notes: ["Flow is off."] });
    block.terms = [chipIn(block, { name: "Momentum", why: "Flow is off.", leads: lead })];
  });
  const card = one(view, `[data-block='${id}']`);
  expect(card.querySelector(".np-views-equation-math")).toBeNull();
  expect(card.textContent).toContain("Flow is off.");
  await expect.element(chip(view, "Momentum")).toHaveAccessibleName("Momentum, not in force");
  expect(await copied(view, "copy-latex")).toBe(
    `${scene()
      .blocks.slice(1)
      .map((each) => each.latex)
      .join("\n\n")}\n`,
  );
});

test("test_ver129_f_the_column_shows_each_term_with_its_equation_its_place_its_package_and_its_button", async () => {
  const view = await drawnWith((now) => {
    const [block] = now.blocks;
    const lead = { item: "physics/tube", field: "physics.flow", label: "Flow" };
    const offer = (term: Partial<EquationTerm>, from: string) => ({
      term: chipIn(block, term),
      latex: "- \\mathbf{u} c_i",
      goes: "Goes to Momentum.",
      package: from,
    });
    now.offers = [
      offer({ name: "One", write: { field: "out", value: null } }, "nanopnp"),
      offer({ name: "Two", why: "Flow is off.", leads: lead }, "nanopnp"),
      offer({ name: "Three", state: "fixed", why: "It needs the flow.", verified: false }, "my-terms 1.0"),
    ];
  });
  const rows = all(view, "[data-offer]");
  expect(rows.map((each) => each.querySelectorAll("math").length)).toEqual([1, 1, 1]);
  expect(all(view, ".np-views-offers h4").map((each) => each.textContent)).toEqual(["nanopnp", "my-terms 1.0"]);
  expect(rows.map((each) => each.querySelector("p")?.textContent)).toEqual([
    "Goes to Momentum.",
    "Goes to Momentum. Flow is off.",
    "Goes to Momentum. It needs the flow.",
  ]);
  expect(rows.map((each) => /Unverified/.test(each.textContent ?? ""))).toEqual([false, false, true]);
  expect(rows.map((each) => each.querySelector("button")?.textContent ?? null)).toEqual(["Add", "Go to Flow", null]);
  // The path that a press writes names the row, by which a link to the terms finds it.
  expect(rows.map((each) => each.dataset.control ?? null)).toEqual(["out", null, null]);
  await press(() => chip(view, "Two"));
  await eventually(() => view.executed).toEqual([
    { id: "app:show-field", args: { item: "physics/tube", path: "physics.flow" } },
  ]);
});

test("test_ver129_f_a_model_with_no_term_to_add_keeps_its_column_and_says_so", async () => {
  // A column that came with the first term taken out would move the model from under the pointer.
  const view = await equations();
  expect(scene().offers).toEqual([]);
  expect(all(view, "[data-offer]")).toEqual([]);
  expect(one(view, ".np-views-offers").textContent).toContain("every term that it can take");
});

test("test_ver129_f_the_column_stands_beside_the_equations_and_above_them_in_a_narrow_view", async () => {
  const view = await drawnWith((now) => {
    const [block] = now.blocks;
    // More terms than the view is high, whose rows would else be drawn over by the equations.
    now.offers = Array.from({ length: 8 }, (_, k) => {
      const term = chipIn(block, { name: `Term ${k}`, write: { field: "out", value: null } });
      return { term, latex: "x", goes: "Goes to Momentum.", package: "nanopnp" };
    });
  });
  const boxes = (): DOMRect[] =>
    [".np-views-offers", ".np-views-cards"].map((each) => one(view, each).getBoundingClientRect());
  const body = one(view, ".np-views-equations-body");
  body.style.width = "1000px";
  await eventually(() => boxes()[0].right <= boxes()[1].left).toBe(true);
  expect(boxes()[0].top).toBe(boxes()[1].top);
  body.style.width = "500px";
  const last = (): number => one(view, "[data-offer='Term 7']").getBoundingClientRect().bottom;
  await eventually(() => boxes()[0].bottom <= boxes()[1].top && last() <= boxes()[1].top).toBe(true);
  expect(boxes()[0].height).toBeGreaterThan(body.getBoundingClientRect().height);
});

test("test_ver129_f_a_chip_pressed_below_a_column_that_grows_keeps_its_place", async () => {
  const view = await equations();
  one(view, ".np-views-equations-body").style.width = "500px";
  const { term } = joined();
  const { offers } = scene();
  const top = (): number => chip(view, term.name).getBoundingClientRect().top;
  chip(view, term.name).scrollIntoView({ block: "center" });
  const before = top();
  answering(answers, view, "set-term", () => {
    // What a switch turned off does: the terms it governs join the column, and its own chip stays.
    const now = structuredClone(scene());
    now.offers = Array.from({ length: 6 }, (_, k) => ({
      term: { ...term, name: `Term ${k}`, state: "off", mark: null, write: null },
      latex: "x",
      goes: "Goes to Momentum.",
      package: "nanopnp",
    }));
    answers["gallery/equations"] = now;
  });
  expect(offers).toEqual([]);
  await press(() => chip(view, term.name));
  await eventually(() => all(view, "[data-offer]").length).toBe(6);
  await eventually(() => document.activeElement).toBe(chip(view, term.name));
  expect(Math.abs(top() - before)).toBeLessThan(2);
});

test("test_ver129_f_the_tooltip_of_a_chip_at_the_windows_foot_stands_above_it", async () => {
  const view = await equations();
  const button = chip(view, joined().term.name);
  const row = button.closest<HTMLElement>("[role='toolbar']");
  if (row === null) throw new Error("the chip stands in no row");
  Object.assign(row.style, { position: "fixed", bottom: "0px", left: "0px" });
  await userEvent.hover(button);
  const tip = (): HTMLElement | null => document.querySelector(".np-views-tooltip:not([hidden])");
  await eventually(() => tip()?.textContent ?? "").toContain("Press to");
  expect(tip()?.getBoundingClientRect().bottom).toBeLessThanOrEqual(button.getBoundingClientRect().top);
  expect(tip()?.getBoundingClientRect().top).toBeGreaterThanOrEqual(0);
});

test("test_ver129_f_a_listed_term_that_cannot_be_solved_is_removed_and_not_added", async () => {
  const view = await drawnWith((now) => {
    const [block] = now.blocks;
    const term = chipIn(block, { name: "Push", why: "It needs the flow.", write: { field: "out", value: null } });
    now.offers = [{ term, latex: "x", goes: "", package: "my-terms 1.0", drops: true }];
  });
  expect(chip(view, "Push").textContent).toBe("Remove");
  await expect.element(chip(view, "Push")).toHaveAccessibleName("Remove Push from the model's list");
  expect(one(view, "[data-offer='Push'] p").textContent).toBe("It needs the flow.");
});

test("test_ver129_f_the_focus_stays_on_the_row_of_a_removed_term_that_no_button_is_left_for", async () => {
  const why = "The model never solves its equation.";
  const offers = (now: EquationsScene, push: Partial<EquationTerm>, drops: boolean): void => {
    const row = (given: Partial<EquationTerm>) => ({
      term: chipIn(now.blocks[0], given),
      latex: "x",
      goes: "Goes to Momentum.",
      package: "my-terms 1.0",
    });
    const others = Array.from({ length: 12 }, (_, k) =>
      row({ name: `Term ${k}`, write: k === 11 ? null : { field: "out", value: [`Term ${k}`] } }),
    );
    now.offers = [...others.slice(0, 8), { ...row({ name: "Push", why, ...push }), drops }, ...others.slice(8)];
  };
  const view = await drawnWith((now) => offers(now, { write: { field: "out", value: null } }, true));
  answering(answers, view, "set-term", () => {
    const now = structuredClone(scene());
    offers(now, {}, false);
    answers["gallery/equations"] = now;
  });
  const [column, row] = [one(view, ".np-views-offers"), () => one(view, "[data-offer='Push']")];
  column.style.height = "300px";
  row().scrollIntoView({ block: "center" });
  const [scrolled, top] = [column.scrollTop, row().getBoundingClientRect().top];
  expect(scrolled).toBeGreaterThan(0);
  chip(view, "Push").focus({ preventScroll: true });
  await userEvent.keyboard("{Enter}");
  await eventually(() => row().querySelector("button")).toBeNull();
  await eventually(() => document.activeElement).toBe(row());
  expect(Math.abs(column.scrollTop - scrolled)).toBeLessThan(2);
  expect(Math.abs(row().getBoundingClientRect().top - top)).toBeLessThan(2);
  expect(getComputedStyle(row()).outlineStyle).toBe("solid");
  await expect.element(row()).toHaveAccessibleName("Push");
  expect(row().getAttribute("aria-description")).toContain(why);
  // The row is no stop of the Tab key, which goes on to the next term's button.
  expect(row().tabIndex).toBe(-1);
  await userEvent.keyboard("{Tab}");
  expect(document.activeElement).toBe(chip(view, "Term 8"));
  // Drawn again, the row keeps it.
  row().focus();
  const before = row();
  view.changed(TOPIC);
  await eventually(() => row() !== before).toBe(true);
  await eventually(() => document.activeElement).toBe(row());
  // A click on the text of another row with no button gives it no focus, which would hold the column at it.
  expect(one(view, "[data-offer='Term 11']").querySelector("button")).toBeNull();
  await userEvent.click(one(view, "[data-offer='Term 11'] p"));
  expect(document.activeElement).toBe(column);
});

test("test_ver129_f_a_part_that_no_mark_can_hold_is_set_without_its_mark", async () => {
  // An alignment in a braced group is refused by KaTeX: the card would show the marked source.
  const id = scene().blocks[0].id;
  const view = await drawnWith((now) => {
    const [block] = now.blocks;
    const part = "+ a \\\\ &\\qquad + b";
    block.latex = `\\begin{aligned} x &= y ${part} \\end{aligned}`;
    block.marked = `\\begin{aligned} x &= y \\htmlData{term=0}{${part}} \\end{aligned}`;
  });
  const equation = one(view, `[data-block='${id}'] > .np-views-equation-math`);
  expect(equation.querySelectorAll("math")).toHaveLength(1);
  expect(equation.querySelector("[data-error]")).toBeNull();
});

test("test_ver129_f_a_scene_that_composes_no_model_has_no_column", async () => {
  const view = await drawnWith((now) => {
    now.offers = [];
    now.writes = { set: null };
  });
  const [column, cards] = [one(view, ".np-views-offers"), one(view, ".np-views-cards")];
  expect(column.offsetParent).toBeNull();
  expect(cards.offsetWidth).toBe(one(view, ".np-views-composer").offsetWidth);
});

test("test_ver129_f_the_focus_stays_on_the_chip_of_its_equation_where_two_share_a_name", async () => {
  // Moved to the other, a second press on Enter would switch what the user only read.
  const view = await drawnWith((now) => {
    const [first, second] = now.blocks;
    first.switches = [chipIn(first, { name: "Shared", switch: SWITCH })];
    second.terms = [...(second.terms ?? []), chipIn(second, { name: "Shared" })];
  });
  const second = `[data-block='${scene().blocks[1].id}'] [data-chip='Shared']`;
  const before = one(view, second);
  before.focus();
  view.changed(TOPIC);
  await eventually(() => one(view, second) !== before).toBe(true);
  await eventually(() => document.activeElement).toBe(one(view, second));
});

const MATHS = ".np-views-equation-math, .np-views-offer-math";
const wider = (box: HTMLElement): boolean => box.scrollWidth > box.clientWidth;

test("test_ver129_f_a_wide_equation_is_a_named_stop_of_the_tab_key_that_the_arrows_scroll_while_it_is_wide", async () => {
  const view = await mountView("views:equations", { source: "gallery/equations" }, answers, [320, 256]);
  const boxes = (): HTMLElement[] => all(view, MATHS);
  const wide = (): HTMLElement[] => boxes().filter(wider);
  await eventually(() => wide().length).toBeGreaterThan(0);
  await eventually(() => wide().filter((box) => box.tabIndex !== 0)).toEqual([]);
  for (const box of wide()) {
    await expect.element(box).toHaveRole("group");
    expect(box.getAttribute("aria-label")).toMatch(/ equation$/);
  }
  // An equation that fits takes no stop, or the keys would stop at each of them.
  expect(boxes().filter((box) => !wider(box) && box.hasAttribute("tabindex"))).toEqual([]);
  const [first] = wide().filter((box) => box.matches(".np-views-equation-math"));
  first.focus();
  await userEvent.keyboard("{ArrowRight}");
  await eventually(() => first.scrollLeft).toBeGreaterThan(0);
  // The scene read again draws the equation anew, and the new one holds the focus.
  const own = first.closest<HTMLElement>("[data-block]")?.dataset.block;
  expect(own).toBeDefined();
  view.changed(TOPIC);
  await eventually(() => first.isConnected).toBe(false);
  await eventually(() => document.activeElement?.closest<HTMLElement>("[data-block]")?.dataset.block).toBe(own);
  (document.activeElement as HTMLElement).blur();
  view.element.style.width = "1600px";
  await eventually(() => boxes().filter((box) => !wider(box) && box.hasAttribute("tabindex"))).toEqual([]);
});
