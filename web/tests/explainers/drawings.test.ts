// VER-132 (k) to (n): the maps of a state are its own, empty where it has no result, their arrows mirrored about the
// axis, and a term that the viewer has never met is drawn; missing maps say so and leave the numbers.

import { expect, test } from "vitest";
import { answered, button, figure, type Json, recorded, text } from "./figure";

const MAPS = "/_generated/explainers/maps/";
const FLOW = "physics.flow";

/** The state of a study with one switch off, at the first point of its axes. */
function without(index: Json, key: string): Json {
  const at = index.switches.findIndex((each: Json) => each.key === key);
  return index.states[index.combinations[0][1 << at]];
}

/** The value that a state's own bytes hold, read here by the scale's definition. */
async function stored(index: Json, state: Json, quantity: string, r: number, z: number): Promise<number> {
  const [number, place] = state.map;
  const file = index.files[number];
  const answer = await fetch(MAPS + file.name);
  const plain = (answer.body as ReadableStream).pipeThrough(new DecompressionStream("gzip"));
  const bytes = new Uint8Array(await new Response(plain).arrayBuffer());
  const [columns, rows] = [index.grid.r_nm[1], index.grid.z_nm[1]];
  const start = (Object.keys(file.scales).indexOf(quantity) * file.states.length + place) * columns * rows;
  const column = Math.round((r - index.grid.r_nm[0]) / index.grid.step_nm);
  const row = Math.round((z - index.grid.z_nm[0]) / index.grid.step_nm);
  const code = bytes[start + row * columns + column];
  const { codes, lo, hi } = file.scales[quantity];
  if (codes === "signed") return Math.sign(code - 128) * ((code - 128) / 127) ** 2 * hi;
  if (codes === "log") return Math.exp(Math.log(lo) + ((code - 1) / 254) * Math.log(hi / lo));
  return lo + ((code - 1) / 254) * (hi - lo);
}

/** Write a place into the probe's boxes. */
function probe(found: Element, r: number, z: number): void {
  const boxes = found.querySelectorAll<HTMLInputElement>(".np-x-probe input");
  [r, z].forEach((value, at) => {
    boxes[at].value = String(value);
    boxes[at].dispatchEvent(new Event("input", { bubbles: true }));
  });
}

/** The numbers that the probe reads, by the title of their map. */
function readings(found: Element): Record<string, number[]> {
  return Object.fromEntries(
    Array.from(found.querySelectorAll(".np-x-map"), (each) => [
      each.getAttribute("aria-label"),
      Array.from(each.querySelectorAll(".np-x-reading strong"), (one) =>
        Number.parseFloat((one.textContent ?? "").replace("\u2212", "-")),
      ),
    ]),
  );
}

/** How many pixels each map has drawn. */
function drawn(found: Element): number[] {
  return Array.from(found.querySelectorAll("canvas"), (each) => {
    const context = each.getContext("2d") as CanvasRenderingContext2D;
    return context.getImageData(0, 0, each.width, each.height).data.filter((value, at) => at % 4 === 3 && value > 0)
      .length;
  });
}

const settled = (found: Element) => expect.poll(() => Math.min(...drawn(found))).toBeGreaterThan(0);

test("the probe reads each map's own state at its place, in the index's units", async () => {
  const index = await recorded();
  const found = await figure();
  await settled(found);
  const full = index.states[index.combinations[0][0]];
  probe(found, 0.5, 1);
  const compare = async (state: Json) => {
    const read = readings(found);
    const at = (quantity: string) => stored(index, state, quantity, 0.5, 1);
    expect(read.Concentrations[0]).toBeCloseTo(await at("c_Na+_mol_m3"), 3);
    expect(read.Concentrations[1]).toBeCloseTo(await at("c_Cl-_mol_m3"), 3);
    expect(read.Potential[0]).toBeCloseTo(await at("phi_V"), 0);
    expect(read.Velocity[0]).toBeCloseTo(Math.hypot(await at("u_r"), await at("u_z")), 1);
  };
  await compare(full);
  const before = readings(found).Potential[0];
  button(found, "\u2212100 mV").click();
  await expect.poll(() => readings(found).Potential[0]).not.toBe(before);
  await compare(index.states[index.combinations[1][0]]);
});

test("a place in the wall holds no water, and the potential goes on through it", async () => {
  const found = await figure();
  await settled(found);
  probe(found, 2.5, 0);
  const said = Array.from(found.querySelectorAll(".np-x-reading"), (each) => each.textContent);
  expect(said[0]).toContain("no water here");
  expect(said[1]).toMatch(/mV$/);
  expect(said[2]).toContain("no water here");
});

test("water at rest is said to be, and has no arrows", async () => {
  const found = await figure();
  await settled(found);
  expect(found.querySelectorAll(".np-x-arrow").length).toBeGreaterThan(0);
  button(found, "Momentum").click();
  await expect.poll(() => text(found, ".np-x-map:last-child .np-x-reading")).toBe("The water is at rest.");
  expect(found.querySelectorAll(".np-x-arrow").length).toBe(0);
});

test("an arrow's radial part changes sign on the mirrored half, and its axial part does not", async () => {
  await figure();
  const { arrows } = (await import(/* @vite-ignore */ `${location.origin}/javascripts/explainers/maps.mjs`)) as Json;
  const scale = { codes: "signed", lo: -4, hi: 4 };
  // Outwards at half of the range's root and upwards at all of it, everywhere.
  const held = new Map([
    ["u_r", { codes: new Uint8Array(100).fill(128 + 64), scale }],
    ["u_z", { codes: new Uint8Array(100).fill(255), scale }],
  ]);
  const quantity = (name: string) => ({ name, field: "velocity", unit: "mm/s", limits: [-4, 4] });
  const panel = { title: "Velocity", kind: "vector", halves: [quantity("u_r"), quantity("u_z")] };
  const index = { grid: { step_nm: 0.9, r_nm: [0, 10], z_nm: [0, 10] } };
  const found = arrows(panel, held, { index }) as { from: [number, number]; by: [number, number] }[];
  expect(found.length).toBe(200);
  for (const { from, by } of found) {
    expect(Math.sign(by[0])).toBe(from[0] < 0 || Object.is(from[0], -0) ? -1 : 1);
    // The page's own height runs downwards.
    expect(by[1]).toBeLessThan(0);
  }
});

test.each(["solved", "refused"])(
  "after a %s state, one without a result has empty maps and no number",
  async (first) => {
    const index = await recorded();
    const refused = {
      status: "refused",
      current_A: null,
      currents_A: {},
      terms_A: {},
      map: null,
      refusal: { gate: "g", quantity: "q", value: 1, r_nm: 1, z_nm: 0.5, text: "Too close." },
    };
    const found = await figure({
      query: first === "refused" ? "small.off=momentum" : "",
      alter: (held) => {
        for (const key of [FLOW, "Advection"]) {
          const { id } = without(index, key);
          Object.assign(
            held.states.find((each: Json) => each.id === id),
            refused,
          );
        }
      },
    });
    if (first === "solved") await settled(found);
    else await expect.poll(() => text(found, ".np-x-status")).toContain("no maps");
    if (first === "refused") button(found, "Momentum").click();
    button(found, "Advection").click();
    await expect.poll(() => text(found, ".np-x-status")).toContain("no maps");
    expect(drawn(found)).toEqual([0, 0, 0]);
    expect(found.querySelectorAll(".np-x-arrow, .np-x-level").length).toBe(0);
    expect(readings(found)).toEqual({ Concentrations: [], Potential: [], Velocity: [] });
    expect(text(found, ".np-x-total")).toBe("No result");
    expect(found.querySelectorAll(".np-x-shares .np-x-value")[0].textContent).toBe("\u2013");
    // The place where the check failed, on both halves of each map.
    expect(found.querySelectorAll(".np-x-place").length).toBe(6);
    button(found, "Advection").click();
    await settled(found);
    expect(found.querySelectorAll(".np-x-place").length).toBe(0);
  },
);

test("of two states asked for in turn, the last is drawn, whichever comes first", async () => {
  const index = await recorded();
  const late = index.states[index.combinations[1][0]];
  const slow = index.files[late.map[0]].name;
  const { fetch: real } = window;
  let release = (): void => {};
  const held = new Promise<void>((done) => {
    release = done;
  });
  answered(`${MAPS}late-`, async (path) => {
    if (path.endsWith(slow)) await held;
    return real(path.replace("late-", ""));
  });
  const found = await figure({
    alter: (each) => {
      // Files that no other test has read, so that each is asked for.
      for (const file of each.files) file.name = `late-${file.name}`;
    },
  });
  await settled(found);
  const before = readings(found);
  button(found, "\u2212100 mV").click();
  await expect.poll(() => text(found, ".np-x-status")).toBe("The maps are loading.");
  expect(drawn(found)).toEqual([0, 0, 0]);
  button(found, "100 mV").click();
  await settled(found);
  release();
  // The viewer's own module reads each file once, so this ends when the figure too has the late maps.
  const { fields } = (await import(/* @vite-ignore */ `${location.origin}/javascripts/explainers/fields.mjs`)) as Json;
  for (const file of index.files) file.name = `late-${file.name}`;
  expect((await fields({ index }, late)).size).toBeGreaterThan(0);
  expect(readings(found)).toEqual(before);
});

test("missing maps say so, and the numbers stand", async () => {
  answered(MAPS, () => new Response("", { status: 404 }));
  const found = await figure({
    alter: (held) => {
      // Files that no other test has read, so that each is asked for.
      for (const file of held.files) file.name = `gone-${file.name}`;
    },
  });
  await expect.poll(() => text(found, ".np-x-status")).toContain("The maps are not here");
  expect(drawn(found)).toEqual([0, 0, 0]);
  expect(text(found, ".np-x-total")).toMatch(/pA$/);
});

test("each term's current stands by its name, and a term switched off reads so", async () => {
  const index = await recorded();
  const found = await figure();
  const value = (ion: string, term: string) => {
    const group = found.querySelector(`[aria-label="What carries ${ion}"]`) as HTMLElement;
    const row = Array.from(group.querySelectorAll(".np-x-row")).find((each) => text(each, ".np-x-term-name") === term);
    return row ? text(row, ".np-x-value") : "";
  };
  const pA = (current: number) =>
    `${(current * 1e12).toFixed(1).replace("-", "\u2212")} pA`.replace("\u22120.0", "0.0");
  const full = index.states[index.combinations[0][0]];
  expect(value("Na\u207a", "Migration")).toBe(pA(full.terms_A["Na+"].Migration));
  expect(value("Cl\u207b", "Diffusion")).toBe(pA(full.terms_A["Cl-"].Diffusion));
  button(found, "Advection").click();
  expect(value("Na\u207a", "Advection")).toBe("off");
  const { "Na+": sodium } = without(index, "Advection").terms_A;
  expect(value("Na\u207a", "Migration")).toBe(pA(sodium.Migration));
  button(found, "Full").click();
  button(found, "Migration").click();
  expect(text(found, ".np-x-total")).toBe("0.0 pA");
  expect(text(found, ".np-x-notes")).toBe("Nothing pulls an ion.");
});

test("a term that the viewer has never met has a bar, and one past the palette a pattern", async () => {
  const found = await figure({
    alter: (held) => {
      for (const state of held.states) {
        if (!state.terms_A["Na+"]) continue;
        ["Fifth", "Sixth", "Seventh"].forEach((name, at) => {
          state.terms_A["Na+"][name] = (at + 1) * 1e-11;
        });
      }
    },
  });
  const rows = Array.from(found.querySelectorAll(".np-x-share:first-child .np-x-row"));
  expect(rows.map((each) => text(each, ".np-x-term-name")).slice(-3)).toEqual(["Fifth", "Sixth", "Seventh"]);
  expect(rows.map((each) => text(each, ".np-x-value")).slice(-3)).toEqual(["10.0 pA", "20.0 pA", "30.0 pA"]);
  expect(rows.map((each) => each.querySelector(".np-x-pattern") !== null)).toEqual([
    ...Array(rows.length - 1).fill(false),
    true,
  ]);
});

test("a curve marks the present state and goes to the one pressed", async () => {
  const index = await recorded();
  const found = await figure({
    alter: (held) => {
      held.page = ["curve", "currents"];
    },
  });
  const rings = Array.from(found.querySelectorAll(".np-x-ring"));
  expect(rings.length).toBe(index.points.length);
  rings[1].dispatchEvent(new MouseEvent("click", { bubbles: true }));
  const state = index.states[index.combinations[1][0]];
  expect(text(found, ".np-x-total")).toBe(`${(state.current_A * 1e12).toFixed(1).replace("-", "\u2212")} pA`);
  expect(found.querySelectorAll(".np-x-present").length).toBe(1);
});

test("a profile is drawn for the states whose profile the index holds, and no other's stands in for the rest", async () => {
  const found = await figure({
    alter: (held) => {
      held.page = ["profile"];
    },
  });
  expect(found.querySelectorAll(".np-x-profile svg").length).toBe(2);
  expect(text(found, ".np-x-profile")).toContain("Advection");
  history.pushState(null, "", "?small.off=advection");
  window.dispatchEvent(new PopStateEvent("popstate"));
  expect(found.querySelectorAll(".np-x-profile svg").length).toBe(0);
  expect(text(found, ".np-x-profile")).toContain("alone");
});
