// VER-132 (j), (m): every name of the equations is reached and switched from the keyboard, a part that is off stays and
// is struck through, a switch that takes another with it turns both off with the reason, and a fixed part is no button.

import { expect, onTestFinished, test } from "vitest";
import { page, userEvent } from "vitest/browser";
import { button, figure, type Json, recorded, text } from "./figure";

/** The names' buttons, in the order of the page. */
const names = (found: Element) =>
  Array.from(found.querySelectorAll<HTMLButtonElement>(".np-x-equations button"), (each) => each);
const pressed = (found: Element, name: string) => button(found, name).getAttribute("aria-pressed");
const strikes = (found: Element) => found.querySelectorAll(".np-x-strikes line").length;
/** What the reader sees of the typeset parts of one mark. */
const parts = (found: Element, id: string) =>
  Array.from(found.querySelectorAll<HTMLElement>(`.katex-html [data-part="${id}"]`));

test("the keyboard reaches every name in reading order, and Space switches each off and on", async () => {
  const found = await figure();
  const every = names(found);
  expect(every.map((each) => each.getAttribute("aria-label"))).toEqual([
    "Permittivity (salt)",
    "Migration",
    "Advection",
    "Momentum",
    "Viscosity (salt)",
    "Velocity continuity",
  ]);
  const reached: Element[] = [];
  for (let press = 0; press < 40 && reached.length < every.length; press += 1) {
    await userEvent.keyboard("{Tab}");
    const { activeElement } = document;
    if (activeElement && every.includes(activeElement as HTMLButtonElement)) reached.push(activeElement);
  }
  expect(reached).toEqual(every);
  for (const each of every) {
    each.focus();
    await userEvent.keyboard(" ");
    expect(each.getAttribute("aria-pressed"), each.textContent ?? "").toBe("false");
    expect(document.activeElement).toBe(each);
    await userEvent.keyboard(" ");
    expect(each.getAttribute("aria-pressed"), each.textContent ?? "").toBe("true");
    expect(location.search).toBe("");
  }
});

test("a part that is off stays in the equation, struck through, and a press on the expression brings it back", async () => {
  const found = await figure();
  const [migration] = parts(found, "migration");
  const before = migration.textContent;
  expect(strikes(found)).toBe(0);
  (migration.querySelector(".mord") as HTMLElement).click();
  expect(pressed(found, "Migration")).toBe("false");
  expect(parts(found, "migration")[0].textContent).toBe(before);
  expect(migration.checkVisibility()).toBe(true);
  expect(strikes(found)).toBe(1);
  const line = (found.querySelector(".np-x-strikes line") as SVGElement).getBoundingClientRect();
  const box = migration.getBoundingClientRect();
  expect(line.left).toBeLessThanOrEqual(box.left + 1);
  expect(line.right).toBeGreaterThanOrEqual(box.right - 1);
  (migration.querySelector(".mord") as HTMLElement).click();
  expect(pressed(found, "Migration")).toBe("true");
  expect(strikes(found)).toBe(0);
});

test("a factor inside a part is pressed by itself, and both names of the flow move together", async () => {
  const found = await figure();
  (parts(found, "viscosity-concentration")[0].querySelector(".mord") as HTMLElement).click();
  expect(pressed(found, "Viscosity (salt)")).toBe("false");
  expect(pressed(found, "Momentum")).toBe("true");
  button(found, "Velocity continuity").click();
  expect(pressed(found, "Momentum")).toBe("false");
});

test("a switch that takes another with it turns both off and says why, and the other turns both on", async () => {
  const found = await figure();
  const notes = found.querySelector(".np-x-notes") as HTMLElement;
  expect(notes.hidden).toBe(true);
  button(found, "Viscosity (salt)").click();
  expect([pressed(found, "Viscosity (salt)"), pressed(found, "Permittivity (salt)")]).toEqual(["false", "false"]);
  expect(notes.hidden).toBe(false);
  expect(notes.textContent).toBe("Viscosity (salt) takes Permittivity (salt) off with it. For the test.");
  button(found, "Permittivity (salt)").click();
  expect([pressed(found, "Viscosity (salt)"), pressed(found, "Permittivity (salt)")]).toEqual(["true", "true"]);
  expect(notes.hidden).toBe(true);
  // The one that is taken goes off alone too, with no reason to give.
  button(found, "Permittivity (salt)").click();
  expect([pressed(found, "Viscosity (salt)"), pressed(found, "Permittivity (salt)")]).toEqual(["true", "false"]);
  expect(notes.hidden).toBe(true);
});

test("two presses on a switch that takes another lead back, but not over what the reader had switched off", async () => {
  const found = await figure();
  button(found, "Viscosity (salt)").click();
  button(found, "Viscosity (salt)").click();
  expect([pressed(found, "Viscosity (salt)"), pressed(found, "Permittivity (salt)")]).toEqual(["true", "true"]);
  expect(location.search).toBe("");
  button(found, "Permittivity (salt)").click();
  button(found, "Viscosity (salt)").click();
  button(found, "Viscosity (salt)").click();
  expect([pressed(found, "Viscosity (salt)"), pressed(found, "Permittivity (salt)")]).toEqual(["true", "false"]);
});

test("a fixed or held part is no button and gives its reason", async () => {
  const found = await figure();
  const all = names(found).map((each) => each.getAttribute("aria-label"));
  for (const name of ["Diffusion", "Steric flux", "Inertia", "Poisson"]) expect(all).not.toContain(name);
  expect(text(found, ".np-x-reasoned")).toBe(
    "Diffusion It is the main part of its equation, which cannot be solved without it.".replace(" It", "It"),
  );
  expect(text(found, "section[aria-label=Momentum]")).toContain("Inertia and Viscosity (wall): always on here.");
  const before = location.search;
  (parts(found, "diffusion")[0].querySelector(".mord") as HTMLElement).click();
  expect(location.search).toBe(before);
});

test("a part whose need is off names the need", async () => {
  const found = await figure();
  button(found, "Momentum").click();
  const advection = button(found, "Advection");
  const described = document.getElementById(advection.getAttribute("aria-describedby") ?? "");
  expect(described?.textContent).toBe("Advection: no effect while Momentum is off.");
  // It is not off itself, so it is not struck.
  expect(advection.getAttribute("aria-pressed")).toBe("true");
  expect(strikes(found)).toBe(0);
  button(found, "Momentum").click();
  expect(advection.hasAttribute("aria-describedby")).toBe(false);
});

test("an equation that needs one which is off says so in place of what it does", async () => {
  const found = await figure();
  const force = found.querySelector("section[aria-label='Body force']") as HTMLElement;
  const shown = () => Array.from(force.querySelectorAll("p"), (each) => (each.hidden ? "" : each.textContent)).join("");
  expect(shown()).toContain("always on here");
  button(found, "Momentum").click();
  expect(shown()).toContain("No effect while Momentum is off.");
  expect(shown()).not.toContain("always on here");
  const momentum = found.querySelector("section[aria-label=Momentum]") as HTMLElement;
  for (const each of momentum.querySelectorAll("p"))
    if (each.textContent?.includes("applies this force")) expect(each.hidden).toBe(true);
  button(found, "Momentum").click();
  expect(shown()).toContain("always on here");
});

test("the equations with a switch stand before the maps, and the others after them", async () => {
  const found = await figure();
  const maps = found.querySelector(".np-x-maps") as HTMLElement;
  for (const each of found.querySelectorAll(".np-x-equation")) {
    const before = (each.compareDocumentPosition(maps) & Node.DOCUMENT_POSITION_FOLLOWING) !== 0;
    expect(before, each.getAttribute("aria-label") ?? "").toBe(each.querySelector("button") !== null);
  }
  expect(text(found, ".np-x-hint")).toContain("salt: how the concentration of the ions changes a property");
});

test("on a phone every part of the flux is in sight, and a wide page writes them on fewer lines", async () => {
  await page.viewport(390, 844);
  onTestFinished(() => page.viewport(1440, 900));
  const found = await figure();
  const line = found.querySelector("section[aria-label='Nernst\u2013Planck'] .np-x-math") as HTMLElement;
  const seen = () =>
    ["Migration", "Steric flux", "Advection"].map((name) => {
      const at = Array.from(line.querySelectorAll(".np-x-name")).find((each) => each.textContent === name);
      return at?.getBoundingClientRect() as DOMRect;
    });
  const box = line.getBoundingClientRect();
  for (const each of seen()) {
    expect(each.left).toBeGreaterThanOrEqual(box.left);
    expect(each.right).toBeLessThanOrEqual(box.right);
  }
  expect(new Set(seen().map((each) => Math.round(each.top))).size).toBe(3);
  await page.viewport(1440, 900);
  await expect.poll(() => new Set(seen().map((each) => Math.round(each.top / 30))).size).toBeLessThan(3);
});

test("an equation holds its clause's link, as the page's own text gives it", async () => {
  const found = await figure();
  const links = Array.from(found.querySelectorAll<HTMLAnchorElement>(".np-x-title a"), (each) => [
    each.textContent,
    each.href,
  ]);
  expect(links).toEqual([["PHY-04", "https://example.org/#phy-04"]]);
});

test("a term that the viewer has never met has its part, its name and its switch", async () => {
  const index = await recorded();
  const found = await figure({
    alter: (held: Json) => {
      for (const line of held.equations[0]) {
        if (line.title !== "Nernst\u2013Planck") continue;
        const extra = "\\overbrace{\\htmlData{part=magic}{m_i}}^{\\htmlData{name=magic}{\\;\\text{Magic drift}\\;}}";
        line.equation = line.equation.replace("\\bigr]", `+ ${extra}\\bigr]`);
        const [mark] = line.marks.filter((each: Json) => each.id === "advection");
        line.marks.push({ ...mark, id: "magic", name: "Magic drift", label: "Magic drift", needs: [] });
        held.switches.at(-1).marks = ["magic"];
      }
    },
  });
  expect(index.switches.at(-1).key).toBe("Advection");
  const magic = button(found, "Magic drift");
  magic.click();
  expect(magic.getAttribute("aria-pressed")).toBe("false");
  expect(location.search).toBe("?small.off=magic");
  expect(strikes(found)).toBe(1);
  // What nothing switches any more is a name alone.
  expect(names(found).map((each) => each.textContent)).not.toContain("Advection");
});
