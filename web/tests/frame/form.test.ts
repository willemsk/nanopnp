// VER-102 (j) and (s), on the page's side: a served form's parts, what it writes, and its table's groups, over the
// fixture plugin `panes`'s recorded form.

import { beforeAll, beforeEach, expect, test, vi } from "vitest";
import { userEvent } from "vitest/browser";
import { press } from "../browser";
import { type OpenPage, openPage } from "../page";
import { PATIENCE_MS } from "../patience";

const STUDY = "study/charged-tube";
const SERVED = "[data-tool='panes:served']";
const FORM = `panes/form?item=${STUDY}&tool=panes:served`;

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});
beforeEach(async () => {
  await page.fresh();
  await page.execute("app:show-tool", { item: STUDY, tool: "panes:served" });
  await vi.waitFor(() => one("panes.count"), PATIENCE_MS);
  await page.quiet();
});

function part<T extends HTMLElement = HTMLElement>(selector: string): T {
  const found = document.querySelector<T>(`${SERVED} ${selector}`);
  if (found === null) throw new Error(`the form holds no ${selector}`);
  return found;
}
const one = <T extends HTMLElement = HTMLElement>(path: string, selector = ""): T =>
  part<T>(`[data-field='${path}'] ${selector}`);
const focused = (): string | null =>
  document.activeElement?.closest<HTMLElement>("[data-field]")?.dataset.field ?? null;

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

interface Field {
  id: string;
  value: unknown;
  changed: string | null;
}

test("test_ver102_j_a_served_forms_value_reset_and_action_reach_its_write_naming_the_project", async () => {
  const common = { root: "/project", item: STUDY, tool: "panes:served" };
  const values = (): Record<string, unknown>[] => page.writes.map((each) => each.values);
  // The form as the server answers it with the count set, whose reset the page then offers.
  const count = (value: number | null): void => {
    const form = page.answers[FORM] as { sections: { fields: Field[] }[] };
    const field = form.sections[0].fields.find((each) => each.id === "panes.count");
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
