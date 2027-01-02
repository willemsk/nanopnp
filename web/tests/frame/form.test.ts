// VER-102 (j), (l) to (p), (s) and (aa), on the page's side: a served form's parts, what it writes, its actions, its file
// field and its notes said, and its table's groups, over the fixture plugin `panes`'s recorded forms.

import { beforeAll, beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { commands, userEvent, page as window_ } from "vitest/browser";
import { onceReleased } from "../../src/frame/pointer";
import { store } from "../../src/frame/store";
import { isNumber } from "../../src/platform/words";
import { aim, focus, frames, press } from "../browser";
import { type OpenPage, openPage } from "../page";
import { PATIENCE_MS } from "../patience";
import {
  all,
  button,
  eventually,
  FILE_FORM,
  FORM,
  first,
  focusedField as focused,
  found,
  items,
  note,
  pressed,
  STUDY,
  section,
  servedForm,
  settled,
} from "./frame";

const SERVED = "[data-tool='panes:served']";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});
beforeEach(async () => {
  await page.fresh();
  await servedForm(page);
  await page.quiet();
});

function part<T extends HTMLElement = HTMLElement>(selector: string): T {
  const found = document.querySelector<T>(`${SERVED} ${selector}`);
  if (found === null) throw new Error(`the form holds no ${selector}`);
  return found;
}
const one = <T extends HTMLElement = HTMLElement>(path: string, selector = ""): T =>
  part<T>(`[data-field='${path}'] ${selector}`);

test("test_ver102_z_a_served_forms_names_stand_above_until_it_is_wide_and_its_explanation_behind_the_symbol", async () => {
  // Drawn under its box, or its hint behind the symbol, a plugin's field would read unlike the workbench's own.
  Object.assign(section(page).fields[0], { help: "How many are kept." });
  const { tables } = section(page) as unknown as { tables: { id: string; rows: { fields: object[] }[] }[] };
  const [row] = tables.find((each) => each.id === "parts")?.rows ?? [];
  row.fields.push({ ...row.fields[0], id: "panes.parts.reach", label: "Reach", help: "How far it reaches." });
  page.changed("panes:form");
  const box = await found(`${SERVED} [data-field='panes.count'] .np-InfoBox`);
  expect(box.textContent).toBe("How many are kept.");
  expect(box.checkVisibility()).toBe(false);
  expect(one("panes.count").innerText).not.toContain("How many are kept.");
  expect(one("panes.count", "[data-hint]").checkVisibility()).toBe(true);
  // In a table's row, a further box's explanation stands by the name drawn over it, and describes the box.
  const size = first<HTMLElement>(
    "[data-row='alpha'] .np-TablePart .np-LabelLine .np-InfoBox",
    part("[data-table='parts']"),
  );
  expect(size.textContent).toBe("How far it reaches.");
  const input = one("panes.parts.reach", "input");
  expect(input.getAttribute("aria-describedby")?.split(" ")).toContain(size.id);
  expect(all("[data-info]", one("panes.parts.reach"))).toHaveLength(0);
  const host = part(".np-Form");
  const above = (): boolean =>
    one("panes.count", ".np-Label").getBoundingClientRect().bottom <=
    one("panes.count", ".np-FieldControl").getBoundingClientRect().top + 1;
  await eventually(above).toBe(true);
  onTestFinished(() => {
    host.style.width = "";
  });
  host.style.width = "480px";
  await eventually(above).toBe(false);
});

test("test_ver142_m_a_label_that_names_a_term_explains_it_behind_the_symbol_with_a_link_to_the_guide", async () => {
  // A term whose meaning stood only in the glossary would send the user off the form to read its label.
  const terms = page.answers["frame/glossary"] as { id: string; name: string; meaning: string; page?: string }[];
  const term = terms.find((each) => each.id === "isolevel");
  if (term?.page === undefined) throw new Error("the glossary's entry of the isolevel names no page");
  const [count, salt] = section(page).fields;
  Object.assign(count, { term: term.id });
  Object.assign(salt, { term: term.id, help: "How salty." });
  page.changed("panes:form");
  const box = await found(`${SERVED} [data-field='panes.count'] .np-InfoBox`);
  expect(first("[data-meaning] .np-InfoTerm", box).textContent).toBe(term.name);
  expect(first("[data-meaning]", box).textContent).toBe(`${term.name}${term.meaning}`);
  // A marker over the meaning would offer the same words in a second box.
  expect(all(`[data-term='${term.id}']`, box)).toEqual([]);
  const link = first<HTMLAnchorElement>("a", box);
  expect(link.textContent).toMatch(/^Read more/);
  expect(link.getAttribute("href")).toBe(`https://nanopnp.readthedocs.io/en/latest/${term.page}`);
  expect(link.target).toBe("_blank");
  // The help comes first, and a label with neither has no symbol.
  const parts = all(".np-InfoPart", one("panes.salt")).map((each) => each.textContent);
  expect(parts).toEqual(["How salty.", `${term.name}${term.meaning}`]);
  expect(all("[data-info]", one("panes.mode"))).toEqual([]);
  const input = one("panes.count", "input");
  expect(input.getAttribute("aria-describedby")?.split(" ")).toContain(box.id);
  await press(() => one("panes.count", ".np-Label"));
  await expect.poll(() => document.activeElement).toBe(input);
});

test("test_ver142_m_a_terms_meaning_draws_its_mathematics_and_a_hover_title_has_no_signs", async () => {
  // Its LaTeX between signs would stand as typed in the box, in the glossary or in the title.
  const { glossary } = store.get();
  onTestFinished(() => store.set({ glossary }));
  const meanings: Record<string, string> = {
    isolevel: "The queue at $x^2$ and the queue at $y$ cost 5 $ each.",
    queue: "At $x^2 = \\gamma r_{\\mathrm{in}}$.",
  };
  store.set({ glossary: glossary.map((each) => ({ ...each, meaning: meanings[each.id] ?? each.meaning })) });
  Object.assign(section(page).fields[0], { term: "isolevel", terms: ["queue"] });
  page.changed("panes:form");
  const meaning = await found(`${SERVED} [data-field='panes.count'] [data-meaning]`);
  await expect.poll(() => meaning.querySelectorAll("math").length).toBe(2);
  // The term is marked where it first stands alone, not again after a formula.
  const marked = all("[data-term]", meaning);
  expect(marked.map((each) => each.dataset.term)).toEqual(["queue"]);
  expect(marked[0].title).toBe("At x^2 = \u03b3 r_in.");
  expect(meaning.textContent).toContain("cost 5 $ each.");
  await page.execute("app:glossary");
  const entry = await found("[data-glossary='isolevel'] dd");
  await expect.poll(() => entry.querySelectorAll("math").length).toBe(2);
});

test("test_ver102_j_a_served_form_draws_each_of_its_parts", async () => {
  await expect.poll(() => one<HTMLInputElement>("panes.count", "input").value).toBe("");
  expect(one("panes.count", "[data-hint]").textContent).toMatch(/^Empty: as/);
  await expect.poll(() => one("panes.count", "[data-hint]").querySelectorAll("math").length).toBe(1);
  expect(one("panes.held", "[data-held]").textContent).toBe("The model holds it.");
  expect(one<HTMLInputElement>("panes.held", "input").disabled).toBe(true);
  expect(one("panes.aside", "[data-aside]").textContent).toContain("Not applied here.");
  expect(one("panes.blocks", ".np-Refusal").dataset.tone).toBe("blocks");
  const preview = one("panes.preview", ".np-Refusal");
  expect(preview.dataset.tone).toBe("preview");
  expect(preview.textContent).toContain("●");
  expect(preview.textContent).toContain("It warns.");
  const rows = part("[data-table='rows']");
  expect(rows.querySelectorAll("[data-row]")).toHaveLength(2);
  expect([...rows.querySelectorAll("[aria-pressed='true']")].map((each) => each.textContent)).toEqual(["One"]);
  const actions = part("[data-note='status']").querySelectorAll<HTMLElement>("[data-action]");
  expect([...actions].map((each) => each.dataset.action)).toEqual(["undo", "dismiss"]);
  await press(() => one("panes.mode", "button"));
  const option = await vi.waitFor(() => {
    const found = document.querySelector("[role='option'][data-key='b']");
    if (found === null) throw new Error("the choice b is not offered");
    return found;
  }, PATIENCE_MS);
  expect(option.getAttribute("aria-disabled")).toBe("true");
  expect(option.textContent).toContain("B needs flow.");
  await userEvent.keyboard("{Escape}");
});

test("test_ver102_j_a_served_forms_value_reset_and_action_reach_its_write_naming_the_project", async () => {
  const common = { root: "/project", item: STUDY, tool: "panes:served" };
  const values = (): Record<string, unknown>[] => page.writes.map((each) => each.values);
  // The form as the server answers it with the count set, whose reset the page then offers.
  const count = (value: number | null): void => {
    const field = section(page).fields.find((each) => each.id === "panes.count");
    Object.assign(field ?? {}, { value, changed: value === null ? null : "value" });
    page.changed("panes:form");
  };
  const box = (): HTMLInputElement => one("panes.count", "input");
  const typed = async (text: string): Promise<void> => {
    await userEvent.fill(box(), text);
    await userEvent.keyboard("{Enter}");
  };
  await typed("3");
  await expect.poll(values).toEqual([{ ...common, field: "panes.count", value: "3" }]);
  count(3);
  const reset = (): HTMLElement => {
    const found = [...one("panes.count").querySelectorAll("button")].find((each) =>
      each.textContent?.includes("Reset"),
    );
    if (found === undefined) throw new Error("the count offers no reset");
    return found;
  };
  await press(reset);
  await expect.poll(values).toHaveLength(2);
  expect(values()[1]).toEqual({ ...common, field: "panes.count", reset: true });
  count(null);
  await expect.poll(() => box().value).toBe("");
  await press(() => part("[data-note='status'] [data-action='undo']"));
  await expect.poll(values).toHaveLength(3);
  expect(values()[2]).toEqual({ ...common, action: "undo" });
  page.answers["write/panes/set"] = () => {
    throw { refusal: "A count is not negative." };
  };
  await typed("-5");
  await expect
    .poll(() => document.querySelector(`${SERVED} [data-field='panes.count'] .np-Refusal`)?.textContent)
    .toBe("A count is not negative.");
  expect(values().slice(3)).toEqual([{ ...common, field: "panes.count", value: "-5" }]);
  expect(new Set(page.writes.map((each) => each.name))).toEqual(new Set(["panes/set"]));
});

test("test_ver102_aa_a_form_read_again_under_a_press_moves_nothing_until_the_release", async () => {
  // The press saves the field it leaves, whose form comes back a line longer: drawn at once, that line pushed the
  // button from under the pointer, and the release beside it did nothing.
  const pick = (): HTMLElement => part("[data-table='rows'] [aria-pressed]");
  const line = (): Element | null => one("panes.count").querySelector(".np-Default");
  page.answers["write/panes/set"] = (values: Record<string, unknown>) => {
    if (values.field !== "panes.count") return null;
    const field = section(page).fields.find((each) => each.id === "panes.count");
    Object.assign(field ?? {}, { value: 3, changed: "value", default: 1 });
    page.changed("panes:form");
    return null;
  };
  await focus(() => one("panes.count", "input"));
  await userEvent.fill(one("panes.count", "input"), "3");
  const at = await aim(pick);
  const before = pick().getBoundingClientRect().top;
  await commands.mouse([{ do: "move", ...at }, { do: "down" }]);
  await eventually(() => page.asked.filter((each) => each === FORM).length).toBeGreaterThan(0);
  await page.quiet();
  expect(line()).toBeNull();
  expect(pick().getBoundingClientRect().top).toBe(before);
  await commands.mouse([{ do: "up" }]);
  await eventually(() => page.writes.map((each) => each.values.action ?? each.values.field)).toEqual([
    "panes.count",
    "pick:one",
  ]);
  await eventually(() => line()?.textContent).toBe("Default: 1 nm");
  expect(pick().getBoundingClientRect().top).toBeGreaterThan(before);
});

test("test_ver102_aa_a_refusal_under_a_press_moves_nothing_until_the_release", async () => {
  // The refusal's line stands above the button pressed, so drawn at once it pushed the button from under the pointer.
  const pick = (): HTMLElement => part("[data-table='rows'] [aria-pressed]");
  const refused = (): string | undefined => one("panes.count").querySelector(".np-Refusal")?.textContent ?? undefined;
  page.answers["write/panes/set"] = (values: Record<string, unknown>) => {
    if (values.field === "panes.count") throw { refusal: "A count is not negative." };
    return null;
  };
  await focus(() => one("panes.count", "input"));
  await userEvent.fill(one("panes.count", "input"), "-5");
  const at = await aim(pick);
  const before = pick().getBoundingClientRect().top;
  await commands.mouse([{ do: "move", ...at }, { do: "down" }]);
  await eventually(() => page.writes.length).toBe(1);
  await page.quiet();
  expect(refused()).toBeUndefined();
  expect(pick().getBoundingClientRect().top).toBe(before);
  await commands.mouse([{ do: "up" }]);
  await eventually(() => page.writes.map((each) => each.values.action ?? each.values.field)).toEqual([
    "panes.count",
    "pick:one",
  ]);
  await eventually(refused).toBe("A count is not negative.");
  expect(one<HTMLInputElement>("panes.count", "input").value).toBe("-5");
  expect(pick().getBoundingClientRect().top).toBeGreaterThan(before);
});

test("test_ver102_aa_a_press_that_opens_a_menu_or_ends_without_a_mouse_leaves_no_form_held", async () => {
  // A form held for a release that never comes shows old values until the next click.
  const drawn: string[] = [];
  const say = (type: string, init: PointerEventInit): void => {
    window.dispatchEvent(new PointerEvent(type, { pointerId: 9, bubbles: true, ...init }));
  };
  say("pointerdown", { button: 2, pointerType: "mouse" });
  onceReleased(() => drawn.push("another button"));
  expect(drawn).toEqual(["another button"]);
  say("pointerdown", { button: 0, pointerType: "mouse" });
  onceReleased(() => drawn.push("a menu"));
  expect(drawn).toHaveLength(1);
  say("contextmenu", {});
  await eventually(() => drawn).toEqual(["another button", "a menu"]);
  // A finger's click comes in a task after its release: what is read between the two waits for it.
  say("pointerdown", { button: 0, pointerType: "touch" });
  say("pointerup", { button: 0, pointerType: "touch" });
  await new Promise((done) => {
    const between = new MessageChannel();
    between.port1.onmessage = done;
    between.port2.postMessage(null);
  });
  onceReleased(() => drawn.push("a finger"));
  expect(drawn).toHaveLength(2);
  await eventually(() => drawn).toEqual(["another button", "a menu", "a finger"]);
});

test("test_ver125_m_a_number_typed_alone_is_sent_with_the_unit_its_box_reads_it_in", async () => {
  // Sent bare, 150 under a box that shows mol m⁻³ is stored as 150 M.
  const { fields } = section(page);
  const count = fields.find((each) => each.id === "panes.count");
  Object.assign(count ?? {}, { value: 100, unit: "mol m⁻³", reads: "mol/m^3" });
  const list = { ...count, id: "panes.list", label: "Values", kind: "text", value: "100, v" } as (typeof fields)[0];
  fields.push(list);
  page.changed("panes:form");
  await eventually(() => all(`${SERVED} [data-field='panes.list'] .np-Unit`)[0]?.textContent).toBe("mol m⁻³");
  const sent = async (field: string, text: string): Promise<unknown> => {
    const before = page.writes.length;
    await userEvent.fill(one(field, "input"), text);
    await userEvent.keyboard("{Enter}");
    await eventually(() => page.writes.length).toBe(before + 1);
    return page.writes.at(-1)?.values.value;
  };
  expect(await sent("panes.count", "150")).toBe("150 mol/m^3");
  expect(await sent("panes.count", "0.15 M")).toBe("0.15 M");
  expect(await sent("panes.count", "1.5e2")).toBe("1.5e2 mol/m^3");
  // One number's box holds no list: a decimal comma is refused as it was typed.
  expect(await sent("panes.count", "0,15")).toBe("0,15");
  expect(await sent("panes.list", "150, 0.3 M")).toBe("150 mol/m^3, 0.3 M");
  expect(await sent("panes.list", "max(v, 2, 3)")).toBe("max(v, 2, 3)");
  expect(await sent("panes.list", "2 * v, 300")).toBe("2 * v, 300 mol/m^3");
});

test("test_ver125_p_a_choice_with_a_minus_is_found_by_the_hyphen_typed", async () => {
  // The label's minus is U+2212, which no keyboard has: a list that looks for it alone finds no negative choice.
  const { fields } = section(page);
  const choices = [
    { value: "0.05", label: "0.05" },
    { value: "-0.05", label: "\u22120.05" },
  ];
  const mode = fields.find((each) => each.id === "panes.mode");
  Object.assign(mode ?? {}, { value: "0.05", choices });
  fields.push({ ...mode, id: "panes.found", label: "Found", search: true } as (typeof fields)[0]);
  page.changed("panes:form");
  await found(`${SERVED} [data-field='panes.found'] input`);
  const chosen = async (count: number): Promise<unknown> => {
    await eventually(() => page.writes.length).toBe(count);
    return page.writes.at(-1)?.values;
  };
  one("panes.mode", "button").focus();
  await userEvent.keyboard("{Enter}");
  await eventually(() => all("[role='option']")).toHaveLength(2);
  await userEvent.keyboard("-0.05");
  await userEvent.keyboard("{Enter}");
  expect(await chosen(1)).toMatchObject({ field: "panes.mode", value: "-0.05" });
  await userEvent.fill(one("panes.found", "input"), "-0.05");
  await eventually(() => all("[role='option']").map((each) => each.textContent)).toEqual(["\u22120.05"]);
  await userEvent.keyboard("{ArrowDown}{Enter}");
  expect(await chosen(2)).toMatchObject({ field: "panes.found", value: "-0.05" });
});

// A field found by typing, of the residues `LYS 8` to `GLU 129`, holding the first, and what its box sent.
const RESIDUES = [...Array(122).keys()].map((at) => `${["LYS", "GLU", "ASP"][at % 3] ?? ""} ${at + 8}`);
const HELD = "LYS 8";
const TYPED = "GLU 129";
type Fields = ReturnType<typeof section>["fields"];
const residue = (): HTMLInputElement => one("panes.residue", "input");
function residues(): Fields[0] {
  const { fields } = section(page);
  const mode = fields.find((each) => each.id === "panes.mode");
  const choices = RESIDUES.map((name) => ({ value: name, label: name }));
  const field = { ...mode, id: "panes.residue", label: "Residue", search: true, value: HELD, choices } as Fields[0];
  fields.push(field);
  return field;
}
const taken = (): unknown[] => page.writes.map((each) => each.values.value);

test("test_ver125_q_a_box_found_by_typing_that_takes_the_focus_as_it_is_drawn_takes_the_choice_typed", async () => {
  // A box first drawn empty had its held value written behind the focus, unselected: the keys were added after it,
  // matched nothing, and Enter left another residue in the box than the one typed (REV-8.19-7).
  const first: string[] = [];
  const drawn = new MutationObserver(() => {
    const box = document.querySelector<HTMLInputElement>(`${SERVED} [data-field='panes.residue'] input`);
    if (box === null || first.length > 0) return;
    first.push(box.value);
    // As Tab does, which selects what the box holds at that moment.
    box.focus();
    box.select();
  });
  onTestFinished(() => drawn.disconnect());
  drawn.observe(document.body, { subtree: true, childList: true });
  residues();
  page.changed("panes:form");
  await eventually(() => first.length).toBe(1);
  await frames(2);
  await userEvent.keyboard(`${TYPED}{ArrowDown}{Enter}`);
  await eventually(taken).toEqual([TYPED]);
  expect(first).toEqual([HELD]);
});

test("test_ver125_q_a_value_read_into_a_box_that_has_the_focus_is_replaced_by_the_text_typed", async () => {
  // A form drawn from an earlier read has its value a moment later: written behind the caret, it stayed before the keys.
  const field = residues();
  field.value = null;
  page.changed("panes:form");
  await found(`${SERVED} [data-field='panes.residue'] input`);
  await focus(residue);
  expect(residue().value).toBe("");
  field.value = HELD;
  page.changed("panes:form");
  await eventually(() => residue().value).toBe(HELD);
  await userEvent.keyboard(`${TYPED}{ArrowDown}{Enter}`);
  await eventually(taken).toEqual([TYPED]);
  // The box's own choice, read back, leaves the caret where it was.
  field.value = TYPED;
  page.changed("panes:form");
  await page.quiet();
  expect(residue().selectionStart).toBe(residue().selectionEnd);
});

test("test_ver125_q_a_value_read_while_a_choice_is_typed_leaves_the_text_typed", async () => {
  const field = residues();
  page.changed("panes:form");
  await found(`${SERVED} [data-field='panes.residue'] input`);
  await focus(residue);
  residue().select();
  await userEvent.keyboard("GLU");
  // The residue picked in the molecule meanwhile, as a slow read of the form brings it.
  field.value = "ASP 10";
  page.changed("panes:form");
  await page.quiet();
  expect(residue().value).toBe("GLU");
  await userEvent.keyboard(" 129{ArrowDown}{Enter}");
  await eventually(taken).toEqual([TYPED]);
  // Left with a text that names no choice, the box goes back to the value read last.
  await userEvent.keyboard("{Control>}a{/Control}GLU");
  expect(residue().value).toBe("GLU");
  residue().blur();
  await eventually(() => residue().value).toBe("ASP 10");
  expect(taken()).toEqual([TYPED]);
});

test("test_ver120_k_a_choices_list_shows_as_it_gets_its_place_after_the_window_is_made_smaller", async () => {
  // React Aria takes the smaller page for a touch keyboard, and would hide the list for up to 0.6 s.
  const mode = section(page).fields.find((each) => each.id === "panes.mode");
  section(page).fields.push({ ...mode, id: "panes.found", label: "Found", search: true } as typeof mode & object);
  page.changed("panes:form");
  const box = await found<HTMLInputElement>(`${SERVED} [data-field='panes.found'] input`);
  const { innerWidth, innerHeight } = window;
  onTestFinished(() => window_.viewport(innerWidth, innerHeight));
  box.focus();
  await window_.viewport(innerWidth, 256);
  // It measures the page 150 ms after its size last changed.
  await new Promise((done) => setTimeout(done, 300)); // fixed-wait: React Aria's own timer, which no element shows
  await window_.viewport(innerWidth, innerHeight);
  await new Promise((done) => setTimeout(done, 300)); // fixed-wait: React Aria's own timer, which no element shows
  box.blur();
  const seen: [string, string][] = [];
  const watch = (): void => {
    const list = document.querySelector<HTMLElement>(".np-Popover[data-placement]");
    if (list) seen.push([getComputedStyle(list).opacity, getComputedStyle(list).clipPath]);
    if (seen.length < 5) requestAnimationFrame(watch);
  };
  watch();
  await userEvent.fill(box, "B");
  await eventually(() => seen.length).toBe(5);
  expect(new Set(seen.map(String))).toEqual(new Set(["1,none"]));
});

/** Each group of the form's table: whether it is folded, as its header says too, and its rows shown. */
const groups = () =>
  [...part("[data-table='parts']").querySelectorAll<HTMLElement>("[data-group]")].map((group) => ({
    group: group.dataset.group,
    folded: group.dataset.folded !== undefined,
    expanded: group.querySelector("[data-fold]")?.getAttribute("aria-expanded"),
    rows: [...group.querySelectorAll<HTMLElement>("[data-row]")]
      .filter((row) => row.offsetParent !== null)
      .map((row) => row.dataset.row),
  }));

async function fold(group: string, expanded: "true" | "false"): Promise<void> {
  const header = (): HTMLElement => part(`[data-table='parts'] [data-group='${group}'] [data-fold]`);
  await press(header);
  await expect.poll(() => header().getAttribute("aria-expanded")).toBe(expanded);
}

const DOMAINS = { group: "Domains", folded: false, expanded: "true", rows: ["alpha", "beta"] };
const BOUNDARIES = { group: "Boundaries", folded: false, expanded: "true", rows: ["gamma"] };

test("test_ver102_s_a_forms_table_draws_one_header_over_each_groups_rows", async () => {
  await expect.poll(groups).toEqual([DOMAINS, BOUNDARIES]);
});

test("test_ver102_s_a_groups_header_pressed_folds_its_rows_and_shows_them_again", async () => {
  await fold("Domains", "false");
  await expect.poll(groups).toEqual([{ group: "Domains", folded: true, expanded: "false", rows: [] }, BOUNDARIES]);
  await fold("Domains", "true");
  await expect.poll(groups).toEqual([DOMAINS, BOUNDARIES]);
});

test("test_ver102_s_a_link_to_a_field_in_a_folded_group_unfolds_it", async () => {
  await fold("Boundaries", "false");
  await page.execute("app:show-field", { item: STUDY, path: "panes.parts.gamma" });
  await expect.poll(focused).toBe("panes.parts.gamma");
  await expect.poll(() => groups()[1]).toEqual(BOUNDARIES);
});

test("test_wb21_a_rows_line_that_is_one_number_is_set_in_the_numbers_face", async () => {
  // A value left in the text's face, or a sentence set in the monospace, would read unlike its neighbours.
  const numbers = [
    "0°",
    "10.00°",
    "1047",
    "10⁻⁴",
    "71.37\u202fnm²",
    "100.0\u202f%",
    "−4.165\u2009×\u200910⁻¹⁶",
    "1.568\u2009×\u200910⁻¹⁸\u202fe",
  ];
  const words = [
    "3.5.1",
    "0\u202fM to 5.3\u202fM",
    "0.001354° of 1° allowed",
    "5.000\u202fpm, 5.000\u202fpm",
    "1.2\u202fnm below the membrane",
    "6 elements",
  ];
  expect(numbers.filter((text) => !isNumber(text))).toEqual([]);
  expect(words.filter(isNumber)).toEqual([]);

  // A drawn line of each kind, under a row of the served form's table.
  const { tables } = section(page) as unknown as { tables: { id: string; rows: { lines?: string[] }[] }[] };
  const [row] = tables.find((each) => each.id === "parts")?.rows ?? [];
  row.lines = [numbers[4], words[5]];
  page.changed("panes:form");
  const drawn = () =>
    all(`${SERVED} .np-TableLine`)
      .filter((line) => row.lines?.includes(line.textContent ?? ""))
      .map((line) => [line.classList.contains("np-Num"), getComputedStyle(line).fontFamily.split(",")[0]]);
  await expect.poll(drawn).toEqual([
    [true, '"JetBrains Mono"'],
    [false, "Inter"],
  ]);
});

interface FoldingRow {
  id: string;
  label: string;
  fields: { id: string; label: string; value: unknown }[];
  [key: string]: unknown;
}
const LIST = "[data-table='rows']";
const foldingRows = (): FoldingRow[] => {
  const { tables } = section(page) as unknown as { tables: { id: string; rows: FoldingRow[] }[] };
  return tables.find((each) => each.id === "rows")?.rows ?? [];
};

/** A row of one line as a server sends it: its switch, a swatch, two fields and its own removal. */
const foldingRow = (at: number, label: string): FoldingRow => {
  const [like] = section(page).fields;
  const [action] = foldingRows()[0].actions as object[];
  const field = (part: string, more: object) => ({
    ...like,
    id: `panes.parts.${at}.${part}`,
    unit: null,
    hint: null,
    ...more,
  });
  return {
    ...structuredClone(foldingRows()[0]),
    id: String(at),
    label,
    lines: [],
    pressed: null,
    folds: true,
    swatch: ["#4e9ad6", "#e0913a"],
    shown: field("shown", { label: `Show ${label}`, kind: "toggle", value: true }),
    fields: [
      field("size", { label: "Size", kind: "number", value: at + 1 }),
      field("name", { label: "Name", kind: "text", value: label }),
    ],
    actions: [{ ...action, id: `remove:${at}`, label: `Remove ${label}`, icon: "remove" }],
  } as unknown as FoldingRow;
};

/** Each row of the folding table: its label, and the names of its fields in sight under its line. */
const lined = () =>
  all(`${SERVED} ${LIST} [data-row]`).map((row) => [
    first(".np-TableLabel", row).textContent,
    ...all("[data-field]:not(.np-FoldLine *)", row)
      .filter((each) => each.checkVisibility())
      .map((each) => first(".np-Label", each).textContent),
  ]);

async function foldingTable(...labels: string[]): Promise<void> {
  const rows = labels.map((label, at) => foldingRow(at, label));
  foldingRows().splice(0, Number.POSITIVE_INFINITY, ...rows);
  page.changed("panes:form");
  await expect.poll(lined).toEqual(labels.map((label) => [label]));
}
const chevron = (row: string) => (): HTMLElement => part(`${LIST} [data-row='${row}'] [data-fold]`);

test("test_ver142_j_a_row_that_folds_is_one_line_until_its_chevron_opens_it_and_stays_open_through_a_read", async () => {
  // A row that shut at each read would close under the user's hand with every value set in it.
  await foldingTable("Core", "Shell");
  const row = part(`${LIST} [data-row='0']`);
  expect(all("[role='switch'], input[type='checkbox']", first(".np-FoldLine", row))).toHaveLength(1);
  expect(all("[data-swatch] > *", row).map((each) => getComputedStyle(each).backgroundColor)).toEqual([
    "rgb(78, 154, 214)",
    "rgb(224, 145, 58)",
  ]);
  // The label has the line's room: the row's own action waits under its fields.
  expect(all("[data-action]", first(".np-FoldLine", row))).toEqual([]);
  expect(first("[data-action='remove:0']", row).checkVisibility()).toBe(false);
  expect(chevron("0")().getAttribute("aria-expanded")).toBe("false");
  await press(chevron("0"));
  await expect.poll(lined).toEqual([["Core", "Size", "Name"], ["Shell"]]);
  expect(chevron("0")().getAttribute("aria-expanded")).toBe("true");
  foldingRows()[0].label = "Core, larger";
  foldingRows()[0].fields[0].value = 7;
  page.changed("panes:form");
  await expect.poll(lined).toEqual([["Core, larger", "Size", "Name"], ["Shell"]]);
  await press(chevron("0"));
  await expect.poll(lined).toEqual([["Core, larger"], ["Shell"]]);
});

test("test_ver142_j_a_row_opens_where_an_action_of_the_page_added_it_and_not_where_a_read_did", async () => {
  await foldingTable("Core");
  // Another window's row, or an undo's, stands shut.
  foldingRows().push(foldingRow(1, "Shell"));
  page.changed("panes:form");
  await expect.poll(lined).toEqual([["Core"], ["Shell"]]);
  page.answers["write/panes/set"] = ({ action }: Record<string, unknown>) => {
    if (action === "build") foldingRows().push(foldingRow(2, "Halo"));
    else foldingRows().splice(0, 2, { ...foldingRows()[1], id: "0" }, { ...foldingRows()[2], id: "1" });
    if (action !== "build") foldingRows().pop();
    queueMicrotask(() => page.changed("panes:form"));
    return null;
  };
  await pressed(`${SERVED} [data-action='build']`);
  await expect.poll(lined).toEqual([["Core"], ["Shell"], ["Halo", "Size", "Name"]]);
  // The rows are named by their places: the first one gone, the open one keeps its own state under its new name.
  await press(chevron("0"));
  await pressed(`${SERVED} [data-action='remove:0']`);
  await expect.poll(lined).toEqual([["Shell"], ["Halo", "Size", "Name"]]);
});

test("test_ver142_j_a_link_to_a_field_in_a_shut_row_opens_it", async () => {
  await foldingTable("Core", "Shell");
  await page.execute("app:show-field", { item: STUDY, path: "panes.parts.1.name" });
  await expect.poll(focused).toBe("panes.parts.1.name");
  expect(lined()).toEqual([["Core"], ["Shell", "Size", "Name"]]);
});

test("test_ver102_l_a_held_action_is_disabled_with_its_reason_and_a_primary_one_is_the_main", async () => {
  const build = part<HTMLButtonElement>("[data-action='build']");
  const cancel = part<HTMLButtonElement>("[data-action='cancel']");
  expect(build.dataset.primary).toBe("true");
  expect(build.classList).toContain("np-Primary");
  expect(cancel.classList).not.toContain("np-Primary");
  expect(cancel.disabled).toBe(true);
  // The reason's id is the form's own, so that two forms showing one action repeat no id.
  const described = cancel.getAttribute("aria-describedby") ?? "";
  expect(described).toMatch(/-cancel-held$/);
  expect(part(`[id='${described}']`).textContent).toBe("Nothing is building.");
  expect(getComputedStyle(build).backgroundColor).not.toBe(getComputedStyle(cancel).backgroundColor);
});

const FILE_TOOL = "[data-tool='panes:file']";
const FILE_FIELD = `${FILE_TOOL} [data-field='panes.file']`;
const FOLDER = "frame/folders?path=/project";
// The writes of the form, less the tool's own `shown`, which says that its row was selected.
const wrote = (): Record<string, unknown>[] =>
  page.writes.filter((each) => each.name === "panes/set").map((each) => each.values);

async function fileTool(): Promise<void> {
  await page.execute("app:show-field", { item: STUDY, path: "panes.file" });
  await found(FILE_FIELD);
}

test("test_ver102_m_a_file_field_lists_its_suffixes_files_alone_and_writes_the_path_chosen", async () => {
  const listed = page.answers[FOLDER] as { files: string[] };
  listed.files = ["a.pdb", "b.txt", ...listed.files];
  page.answers["write/panes/set"] = ({ value }: Record<string, unknown>) => {
    section(page, FILE_FORM).fields[0].value = value;
    return null;
  };
  await fileTool();
  await pressed(`${FILE_FIELD} [data-browse]`);
  const file = (): HTMLElement => {
    const each = all("[role='dialog'] .np-Folders button").find((one) => one.textContent?.includes("a.pdb"));
    if (each === undefined) throw new Error("the dialog lists no a.pdb");
    return each;
  };
  await vi.waitFor(file, PATIENCE_MS);
  expect(page.asked).toContain(FOLDER);
  expect(all("[role='dialog'] .np-Folders button").filter((one) => one.textContent?.includes("b.txt"))).toEqual([]);
  await press(file);
  await button("Choose", "[role='dialog']");
  await eventually(() => all(`${FILE_FIELD} [data-file-name]`)[0]?.textContent).toBe("a.pdb");
  expect(wrote()).toEqual([
    { root: "/project", item: STUDY, tool: "panes:file", field: "panes.file", value: "/project/a.pdb" },
  ]);
});

test("test_ver102_m_a_file_from_this_computer_reaches_the_write_with_its_bytes", async () => {
  await fileTool();
  const data = new Uint8Array([...new TextEncoder().encode("ATOM      1  N   GLU A  57\n"), 0x00, 0xff]);
  const input = await found(`${FILE_FIELD} [data-file-input]`);
  await userEvent.upload(input, new File([data], "c.pdb", { type: "chemical/x-pdb" }));
  await eventually(() => wrote().length).toBe(1);
  const [{ values, files }] = page.writes.filter((each) => each.name === "panes/set");
  expect(values.field).toBe("panes.file");
  expect(files.file.name).toBe("c.pdb");
  expect(new Uint8Array(await files.file.arrayBuffer())).toEqual(data);
});

test("test_ver102_m_a_writes_select_selects_its_item", async () => {
  page.answers["write/panes/set"] = { select: "molecular/charged-tube" };
  await fileTool();
  await pressed(`${FILE_TOOL} [data-action='make']`);
  await eventually(() => page.state().selection).toBe("molecular/charged-tube");
  expect(wrote().map((each) => each.action)).toEqual(["make"]);
  await page.quiet();
});

async function discard(answer: string): Promise<void> {
  await fileTool();
  await pressed(`${FILE_TOOL} [data-action='discard']`);
  await button(answer, "[role='alertdialog']");
  await eventually(() => all("[role='alertdialog']").length).toBe(0);
  await page.quiet();
}

test("test_ver102_n_an_action_that_names_confirm_writes_nothing_where_cancelled", async () => {
  await discard("Cancel");
  expect(wrote()).toEqual([]);
});

test("test_ver102_n_an_action_that_names_confirm_writes_once_confirmed", async () => {
  await discard("Discard");
  expect(wrote().map((each) => each.action)).toEqual(["discard"]);
});

test("test_ver102_o_a_note_a_write_adds_is_said_by_the_panes_status_and_the_first_draw_is_silent", async () => {
  const pane = "[data-region='properties']";
  const said = (): string | null | undefined => all(`${pane} [data-said='notes']`)[0]?.textContent;
  // A count written adds two notes, as the fixture's form does: one that says it, and a quiet one.
  page.answers["write/panes/set"] = ({ value }: Record<string, unknown>) => {
    const form = section(page);
    Object.assign(form.fields[0], { value: Number(value), changed: "value" });
    form.notes = [
      ...form.notes.filter((each) => each.id === "status"),
      note("progress", "Progress", [`Step ${value} of 100.`], { quiet: true }),
      note("counted", "Counted", [`The count is ${value} nm.`, "A second line."]),
    ];
    return null;
  };
  await settled(page);
  await eventually(said).toBe("");
  // Each value is typed once the form read after the one before stands, which redraws the box.
  for (const value of ["7", "8"]) {
    await userEvent.fill(one("panes.count", "input"), value);
    await userEvent.keyboard("{Enter}");
    await eventually(said).toContain(`${value} nm`);
  }
  await eventually(said).toBe("Note: Counted. The count is 8 nm.");
  // The note marked quiet changed with each write too: said, a run's every step is read aloud.
  await eventually(() => all(`${pane} [data-note='progress']`)[0]?.textContent).toContain("Step 8 of 100.");
  expect(all(`${pane} [data-said='notes']`).map((each) => each.getAttribute("role"))).toEqual(["status"]);
  expect(all(`${pane} [aria-live]:not([role='status'])`)).toEqual([]);
});

/** What the pane's status holds, and the fixture's form with its note *Counted* put in, or taken away where null. */
const said = (): string | null | undefined => all("[data-region='properties'] [data-said='notes']")[0]?.textContent;
async function counted(line: string | null): Promise<void> {
  const form = section(page);
  form.notes = form.notes.filter((each) => each.id !== "counted");
  if (line !== null) form.notes.push(note("counted", "Counted", [line]));
  page.changed("panes:form");
  await eventually(() => all(`${SERVED} [data-note='counted']`).length).toBe(line === null ? 0 : 1);
}

test("test_ver102_o_the_status_does_not_keep_the_words_of_a_note_that_has_left_the_form", async () => {
  await counted("The count is 7 nm.");
  await eventually(said).toBe("Note: Counted. The count is 7 nm.");
  await counted(null);
  await eventually(said).toBe("");
});

test("test_ver102_o_a_note_that_comes_back_with_the_same_words_is_said_again", async () => {
  const words = "Note: Counted. The count is 7 nm.";
  // A reader hears a status only where its text changes, so every text it takes is listed.
  const heard: (string | null)[] = [];
  const status = first("[data-region='properties'] [data-said='notes']");
  const watch = new MutationObserver(() => heard.push(status.textContent));
  onTestFinished(() => watch.disconnect());
  watch.observe(status, { childList: true, characterData: true, subtree: true });
  for (const line of ["The count is 7 nm.", null, "The count is 7 nm."]) {
    await counted(line);
    await eventually(said).toBe(line === null ? "" : words);
  }
  expect(heard).toEqual([words, "", words]);
});

test("test_ver102_o_a_note_that_comes_back_after_a_refused_read_of_the_form_is_said_again", async () => {
  const words = "Note: Counted. The count is 7 nm.";
  await counted("The count is 7 nm.");
  await eventually(said).toBe(words);
  const form = page.answers[FORM];
  page.answers[FORM] = () => {
    throw { refusal: "The form cannot be read." };
  };
  page.changed("panes:form");
  await eventually(said).toBe("");
  page.answers[FORM] = form;
  page.changed("panes:form");
  await eventually(said).toBe(words);
});

test("test_ver102_o_the_status_does_not_keep_a_note_of_another_tool_or_item", async () => {
  await counted("The count is 7 nm.");
  await eventually(said).toContain("7 nm");
  await fileTool();
  await eventually(said).toBe("");
  // The same tool of another item keeps the pane's section, whose form then holds no such note.
  await servedForm(page);
  await counted(null);
  await counted("The count is 7 nm.");
  await eventually(said).toContain("7 nm");
  const other = "study/other";
  items(page).study.push({ name: "other", changed: false, refused: false });
  page.answers[FORM.replace(STUDY, other)] = structuredClone(page.answers[FORM]);
  page.changed("frame:project");
  await page.quiet();
  await page.execute("app:show-tool", { item: other, tool: "panes:served" });
  await eventually(() => page.state().selection).toBe(other);
  await eventually(said).toBe("");
});

test("test_ver102_p_a_writes_tool_shows_its_suite_and_selects_its_row", { tags: ["ci"] }, async () => {
  page.answers["write/panes/set"] = { select: "physics/charged-tube", tool: "physics:conditions" };
  await fileTool();
  await pressed(`${FILE_TOOL} [data-action='show']`);
  await eventually(() => page.state().tool).toBe("physics:conditions");
  await eventually(() => [page.state().suite, page.state().selection]).toEqual(["physics", "physics/charged-tube"]);
  const row = "[data-tool-row='physics/charged-tube#physics:conditions']";
  await eventually(() => all(row)[0]?.closest("[role='row']")?.getAttribute("aria-selected")).toBe("true");
  await page.quiet();
});
