// VER-132 (k) and what every figure needs: the state in the address, the label, the numbers as text, and why a state
// has no result.

import { expect, test } from "vitest";
import { button, figure, recorded, text } from "./figure";

const REFUSED = {
  status: "refused",
  current_A: null,
  currents_A: {},
  terms_A: {},
  map: null,
  refusal: {
    gate: "NUM-21",
    quantity: "Na+",
    value: -0.1,
    r_nm: 1,
    z_nm: 0.5,
    text: "Na+ is negative at one place.",
    said: "The concentration of Na\u207a would fall below zero.",
  },
};

test.each(["computed.version", "pins.mesh", "mesh_check", "deviations"])(
  "a figure keeps what it shows without a script where its data lack %s",
  async (path) => {
    const found = await figure({
      alter: (index) => {
        const keys = path.split(".");
        const last = keys.pop() as string;
        delete keys.reduce((held, key) => held[key], index)[last];
      },
    });
    expect(found.querySelector(".np-x")).toBeNull();
    expect(text(found, ".np-x-failed")).toContain(path);
    expect(found.classList.contains("np-x-on")).toBe(false);
    expect(found.querySelector(".np-x-static")).not.toBeNull();
  },
);

test("the label says what the numbers are worth, from the index alone", async () => {
  const found = await figure();
  const index = await recorded();
  const label = text(found, ".np-x-label");
  expect(label).toContain("Illustration, not a prediction.");
  expect(label).toContain(`${index.pins.mesh.elements} triangles`);
  expect(label).toContain(`${index.pins.check.elements} triangles`);
  // The check solves few of a page's states, and says which where it leaves a point out.
  // Its bound is never under what the index holds, 0.4615%.
  expect(label).toContain(`in 4 of the ${index.states.length} states, and differs there by up to 0.47%.`);
  // Without the commit, which says nothing to a reader.
  expect(label).toContain(`nanopnp ${index.computed.version.split("+")[0]}.`);
  expect(label).not.toContain("trial");
  const fewer = await figure({
    alter: (held) => {
      const { states } = held.mesh_check;
      for (const each of held.states) if (each.point !== 0 || each.off.length > 0) delete states[each.id];
    },
  });
  expect(text(fewer, ".np-x-label")).toContain(`in 1 of the ${index.states.length} states, 100 mV, and differs`);
});

test("the address holds the state, and a state it names is shown with its own numbers", async () => {
  const index = await recorded();
  const flow = index.switches.findIndex((each: { key: string }) => each.key === "physics.flow");
  const found = await figure({ query: "other=1&small.off=momentum&small.bias_V=-0.1" });
  const state = index.states[index.combinations[1][1 << flow]];
  const current = `${(state.current_A * 1e12).toFixed(1).replace("-", "\u2212")} pA`;
  expect(text(found, "tbody td")).toBe(current);
  expect(text(found, "[role=status]")).toBe(
    `Without the momentum equation at a voltage of \u2212100 mV: a current of ${(state.current_A * 1e12)
      .toFixed(1)
      .replace(
        "-",
        "minus ",
      )} picoamperes. The momentum equation is switched off, so the water is at rest, and advection has no effect.`,
  );
  expect(button(found, "\u2212100 mV").getAttribute("aria-pressed")).toBe("true");
  button(found, "100 mV").click();
  expect(location.search).toBe("?other=1&small.off=momentum");
  button(found, "Classical").click();
  const classical = index.states[index.combinations[0][index.presets.classical]];
  expect(text(found, "tbody td")).toBe(`${(classical.current_A * 1e12).toFixed(1)} pA`);
  button(found, "Full").click();
  expect(location.search).toBe("?other=1");
});

test("a figure's own first state holds where the address says nothing, and the address says what differs", async () => {
  const found = await figure({ state: "off=advection&bias_V=-0.1" });
  expect(text(found, "[role=status]")).toContain("Without advection at a voltage of \u2212100 mV");
  expect(location.search).toBe("");
  button(found, "Full").click();
  button(found, "100 mV").click();
  expect(location.search).toBe("?small.off=&small.bias_V=0.1");
});

test("a link of the page's prose changes the figure in place", async () => {
  const found = await figure();
  const link = document.createElement("a");
  link.href = "?small.off=viscosity-concentration";
  document.body.append(link);
  link.click();
  // What the study says goes off with it does.
  expect(text(found, "[role=status]")).toContain(
    "Without the salt factor of the permittivity and the salt factor of the viscosity",
  );
  expect(location.search).toBe("?small.off=viscosity-concentration");
  // The next Tab goes on from the figure, and not from the link below it.
  expect(document.activeElement).toBe(found);
});

test("a refused state gives its reason and the solved states one press away, and no number", async () => {
  const index = await recorded();
  const flow = index.switches.findIndex((each: { key: string }) => each.key === "physics.flow");
  const number = index.combinations[0][1 << flow];
  const { id } = index.states[number];
  const found = await figure({
    query: "small.off=momentum",
    alter: (held) => {
      Object.assign(held.states[number], REFUSED);
      held.mesh_check.states[id] = { ...held.states[0] };
    },
  });
  const box = found.querySelector(".np-x-refusal") as HTMLElement;
  expect(box.hidden).toBe(false);
  expect(text(box, "h4")).toBe("This result was rejected");
  expect(box.textContent).toContain(REFUSED.refusal.said);
  expect(text(box, "details")).toContain(REFUSED.refusal.text);
  expect(text(found, ".np-x-refusal")).toContain("The rings on the maps mark the position, r = 1.0 nm, z = 0.5 nm.");
  // The mesh check solved it, and says with what current.
  expect(text(found, ".np-x-refusal")).toContain(
    `On a mesh of ${index.pins.check.elements} triangles the same state passes every check, with a current of ${(index.states[0].current_A * 1e12).toFixed(1)} pA.`,
  );
  expect(text(found, "tbody td")).toBe("no result");
  expect(text(found, "[role=status]")).toContain("no result");
  const near = Array.from(box.querySelectorAll("button"), (each) => each.textContent);
  // Nothing moves without migration, so that is no way on.
  expect(near.some((each) => each?.includes("Migration"))).toBe(false);
  expect(near.some((each) => each?.startsWith("Switch on the momentum equation"))).toBe(true);
  for (const each of near) expect(each).toMatch(/pA$/);
  (Array.from(box.querySelectorAll("button")).at(-2) as HTMLButtonElement).click();
  expect(box.hidden).toBe(true);
  expect(text(found, "tbody td")).toMatch(/pA$/);
});

test("a solve that did not converge is told apart from a refusal, and gives the solver's words and no number", async () => {
  const index = await recorded();
  const classical = index.combinations[0][index.presets.classical];
  const why = "Newton stopped after 100 iterations.";
  const found = await figure({
    alter: (held) => {
      const state = held.states[classical];
      Object.assign(state, REFUSED, { status: "not converged", refusal: null, why });
      delete held.mesh_check.states[state.id];
    },
  });
  button(found, "Classical").click();
  const box = found.querySelector(".np-x-refusal") as HTMLElement;
  expect(box.hidden).toBe(false);
  expect(text(box, "h4")).toBe("The solver did not converge");
  expect(text(box, "details")).toContain(why);
  // No check failed, so neither the page's words on one nor a place may stand here.
  expect(box.textContent).not.toContain("discards any");
  expect(found.querySelectorAll(".np-x-place").length).toBe(0);
  expect(text(found, ".np-x-total")).toBe("No result");
  expect(text(found, "tbody td")).toBe("no result");
  await expect.poll(() => text(found, ".np-x-status")).toContain("no maps");
  expect(box.querySelectorAll(".np-x-near button").length).toBeGreaterThan(0);
});

test("a state that was not computed says so, in place of a refusal", async () => {
  const index = await recorded();
  const found = await figure({
    alter: (held) => {
      const state = held.states[index.combinations[0][index.presets.classical]];
      Object.assign(state, { status: "not computed", current_A: null, map: null, why: "The trial left it out." });
    },
  });
  button(found, "Classical").click();
  expect(text(found, ".np-x-refusal")).toContain("This state was not computed");
  expect(text(found, ".np-x-refusal")).toContain("The trial left it out.");
});

test("what a reader copies is the lines of the case file that differ from the base case", async () => {
  let found = await figure();
  const lines = () => (found.querySelector("pre code") as HTMLElement).textContent;
  expect(lines()).toBe("# This state is the base case itself.");
  // A base may be written on fewer lines, as a person would.
  const short = await figure({
    alter: (held) => {
      held.base = held.base.replace("boundary_conditions:\n  bias_V: 0.1\n", "boundary_conditions: {bias_V: 0.10}\n");
    },
  });
  expect((short.querySelector("pre code") as HTMLElement).textContent).toContain("base case itself");
  found = await figure();
  button(found, "\u2212100 mV").click();
  button(found, "Classical").click();
  expect(lines()).toBe(`boundary_conditions:
  bias_V: -0.1
electrolyte:
  corrections:
    permittivity:
      concentration: false
    viscosity:
      concentration: false`);
  const index = await recorded();
  const terms = index.switches.at(-1).without["physics.terms"];
  expect(terms).not.toContain("Advection");
  const other = await figure({ query: "small.off=advection,momentum" });
  expect((other.querySelector("pre code") as HTMLElement).textContent).toBe(
    `physics:\n  flow: false\n  terms:  # without Advection\n${terms.map((each: string) => `    - ${each}`).join("\n")}`,
  );
});
