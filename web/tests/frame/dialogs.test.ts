// VER-102 (h), (p) and (w), on the page's side: the glossary's markers, a question's two answers, the dialog of a new
// study, and the licence under About.

import { beforeAll, beforeEach, expect, test } from "vitest";
import { userEvent } from "vitest/browser";
import { type OpenPage, openPage } from "../page";
import { still } from "../views/helpers";
import { all, button, eventually, first, focused, found, named, pressed, settled } from "./frame";
import { markersNamed, openedByItsMarker } from "./glossary";

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("panes/charged-tube");
});
beforeEach(() => page.fresh());

test("test_ver102_w_about_says_the_licence", async () => {
  await page.execute("app:help");
  await button("About");
  await eventually(
    () => all("p").filter((each) => each.textContent === "Open source under the BSD 3-Clause licence.").length,
  ).toBe(1);
});

test("test_ver102_h_each_glossary_marker_names_a_listed_term_and_opens_its_entry", async () => {
  // The dialog lists the home folder first: the project's stands for it.
  page.answers["frame/folders"] = () => page.answers["frame/folders?path=/project"];
  for (const command of ["app:help", "app:settings", "app:import-case", "app:export", "app:show-problems"]) {
    await userEvent.keyboard("{Escape}");
    await page.execute(command);
    // The help opens at the section it was left at, which another test may have chosen.
    if (command === "app:help") await button("Getting started");
    await settled(page);
    markersNamed(page, command);
  }
  await userEvent.keyboard("{Escape}");
  await settled(page);
  await openedByItsMarker();
});

/** Ask the frame's question and answer it by `answer`; give what the asker hears. */
async function asked(answer: string): Promise<unknown> {
  const said = page.execute("app:ask", { question: "The run is stopped.", label: "Stop run" });
  await button(answer, "[role='alertdialog']");
  await eventually(() => all("[role='alertdialog']").length).toBe(0);
  return said;
}

test("test_ver102_p_ask_resolves_true_once_confirmed", async () => {
  expect(await asked("Stop run")).toBe(true);
});

test("test_ver102_p_ask_resolves_false_where_cancelled", async () => {
  expect(await asked("Cancel")).toBe(false);
});

const DIALOG = "[role='dialog']";
const headed = () => named(`${DIALOG} [slot='title'], ${DIALOG} h2`, "New study");
async function newStudy(): Promise<void> {
  await page.execute("app:new-study");
  await headed();
}

test("test_ver102_p_the_plus_and_the_command_open_new_study", async () => {
  await button("New study", "[data-region='rail']");
  await headed();
  expect(page.state().dialog).toBe("new-study");
});

test("test_ver102_p_the_plus_and_the_command_open_new_study_by_the_command", async () => {
  await newStudy();
  expect(page.state().dialog).toBe("new-study");
});

test("test_ver102_p_new_studys_labels_stand_beside_their_boxes", async () => {
  await newStudy();
  const labels = (): HTMLElement[] => all(`${DIALOG} .np-Pairs .np-Label`);
  await eventually(() => labels().map((each) => each.textContent)).toEqual([
    "Name",
    "Molecular model",
    "Continuum model",
    "Physics model",
  ]);
  // The dialog is laid out again as its fonts and answers come: the labels and boxes are measured at rest.
  const measured = await still(() =>
    labels().map((label) => ({
      name: label.textContent ?? "",
      own: label.getBoundingClientRect(),
      box: (label.nextElementSibling as HTMLElement).getBoundingClientRect(),
    })),
  );
  for (const { name, own, box } of measured) {
    expect(own.right, name).toBeLessThanOrEqual(box.left);
    expect(Math.abs(own.top + own.height / 2 - box.top - box.height / 2), name).toBeLessThanOrEqual(2);
  }
});

test("test_ver102_p_create_study_is_held_until_a_name_is_typed", async () => {
  await newStudy();
  const create = (): Promise<HTMLButtonElement> => named(`${DIALOG} button`, "Create study");
  await eventually(async () => (await create()).disabled).toBe(true);
  await eventually(() => first(`${DIALOG} #np-ask-why`).textContent).toBe("Name the study.");
  const box = (await named(`${DIALOG} .np-Label`, "Name")).nextElementSibling;
  await userEvent.fill(box as HTMLInputElement, "second");
  await eventually(async () => (await create()).disabled).toBe(false);
});

test("test_ver102_z_a_choices_symbol_explains_it_and_leaves_the_choice_as_it_was", async () => {
  // Inside its label, or inside the group's keys, the symbol would link the inputs where the user only asked.
  page.answers["frame/folders"] = () => page.answers["frame/folders?path=/project"];
  await page.execute("app:import-case");
  const radio = (value: string): HTMLInputElement => first(`${DIALOG} input[type='radio'][value='${value}']`);
  await eventually(() => radio("copy").checked).toBe(true);
  await page.quiet();
  const symbol = (): Promise<HTMLElement> => named(`${DIALOG} button`, "About Link them where they lie");
  await pressed(symbol);
  const box = await found(`${DIALOG} .np-InfoBox:popover-open`);
  expect(box.textContent).toBe("A file moved later breaks its link.");
  expect(radio("link").getAttribute("aria-describedby")?.split(" ")).toContain(box.id);
  await focused(symbol);
  // Up from the second choice's symbol is the group's way to that choice.
  await userEvent.keyboard("{ArrowUp}");
  await settled(page);
  expect(document.activeElement).toBe(await symbol());
  expect([radio("copy").checked, radio("link").checked]).toEqual([true, false]);
});
