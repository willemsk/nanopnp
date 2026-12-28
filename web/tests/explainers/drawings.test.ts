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

/** The first number of a reading as it is written, with the digits that it shows after its point. */
function written(found: Element, map: string, at = 0): { value: number; least: number; unit: number } {
  const said = found.querySelectorAll(`.np-x-map[aria-label="${map}"] .np-x-reading strong`)[at]?.textContent ?? "";
  const [number] = said.replace("\u2212", "-").split(" ");
  const point = number.split(".")[1]?.length ?? 0;
  if (point > 0) return { value: Number(number), least: 10 ** -point, unit: 10 ** -point };
  // A whole number that ends in zeros may be rounded there or not, so its last digit has two readings.
  const zeros = /[1-9](0+)$/.exec(number)?.[1].length ?? 0;
  return { value: Number(number), least: 1, unit: 10 ** zeros };
}

/** How many pixels each map has drawn. */
function drawn(found: Element): number[] {
  return Array.from(found.querySelectorAll("canvas"), (each) => {
    const context = each.getContext("2d") as CanvasRenderingContext2D;
    return context.getImageData(0, 0, each.width, each.height).data.filter((value, at) => at % 4 === 3 && value > 0)
      .length;
  });
}

/** The middle of an element, in the window's pixels. */
function centre(of: Element): { x: number; y: number } {
  const { left, right, top, bottom } = of.getBoundingClientRect();
  return { x: (left + right) / 2, y: (top + bottom) / 2 };
}

/** Press on whatever lies on top at a mark of the curve, or `along` pixels to its right. */
function press(mark: Element, along = 0): void {
  mark.scrollIntoView({ block: "center" });
  const { x, y } = centre(mark);
  const at = { clientX: x + along, clientY: y, bubbles: true };
  document.elementFromPoint(at.clientX, y)?.dispatchEvent(new MouseEvent("click", at));
}

const settled = (found: Element) => expect.poll(() => Math.min(...drawn(found))).toBeGreaterThan(0);

test("the probe reads each map's own state at its place, in the index's units", async () => {
  const index = await recorded();
  const found = await figure();
  await settled(found);
  const full = index.states[index.combinations[0][0]];
  probe(found, 0.5, 1);
  const compare = async (state: Json) => {
    const { scales } = index.files[state.map[0]];
    const at = (quantity: string) => stored(index, state, quantity, 0.5, 1);
    /** The byte's own value, to the digits that it holds: half a step to the next byte is one of the last digit at most. */
    const agrees = (map: string, place: number, value: number, half: number) => {
      const read = written(found, map, place);
      expect(Math.abs(read.value - value), map).toBeLessThanOrEqual(read.unit * 0.501);
      expect(read.unit, map).toBeGreaterThanOrEqual(half * 0.999);
      expect(read.least, `${map} says less than its bytes`).toBeLessThan(half * 10.01);
    };
    for (const [place, name] of ["c_Na+_mol_m3", "c_Cl-_mol_m3"].entries()) {
      const value = await at(name);
      agrees("Concentrations", place, value, value * ((scales[name].hi / scales[name].lo) ** (0.5 / 254) - 1));
    }
    agrees("Potential", 0, await at("phi_V"), (scales.phi_V.hi - scales.phi_V.lo) / 508);
    const parts = [await at("u_r"), await at("u_z")];
    const halves = parts.map((each, part) => {
      const { hi } = scales[["u_r", "u_z"][part]];
      return ((Math.sqrt(Math.abs(each) / hi) + 0.5 / 127) ** 2 - Math.abs(each) / hi) * hi;
    });
    agrees("Velocity", 0, Math.hypot(...parts), Math.hypot(...halves));
  };
  await compare(full);
  const before = readings(found).Potential[0];
  button(found, "\u2212100 mV").click();
  await expect.poll(() => readings(found).Potential[0]).not.toBe(before);
  await compare(index.states[index.combinations[1][0]]);
});

test("a reading stands over the full model's, and a difference that the bytes do not hold is not given", async () => {
  const index = await recorded();
  const found = await figure({
    alter: (held) => {
      // Advection off reads the maps of 100 mV the other way round, and the viscosity's its own full model's.
      const away = held.states[held.combinations[1][0]].map;
      const same = held.states[held.combinations[0][0]].map;
      for (const [key, map] of [
        ["Advection", away],
        [FLOW, same],
      ])
        Object.assign(
          held.states.find((each: Json) => each.id === without(index, key as string).id),
          { map, rest: false },
        );
    },
  });
  await settled(found);
  expect(found.querySelectorAll(".np-x-then").length).toBe(0);
  const potential = () => text(found, '.np-x-map[aria-label="Potential"] .np-x-then');
  const full = text(found, '.np-x-map[aria-label="Potential"] strong');
  button(found, "Momentum").click();
  await expect.poll(potential).toBe("as in the full model");
  button(found, "Momentum").click();
  button(found, "Advection").click();
  await expect.poll(potential).toBe(`full model ${full}`);
  expect(text(found, '.np-x-map[aria-label="Potential"] strong')).not.toBe(full);
});

test("the probe goes to the place that it reads, and its boxes say so once left", async () => {
  const index = await recorded();
  const found = await figure();
  await settled(found);
  const [r, z] = found.querySelectorAll<HTMLInputElement>(".np-x-probe input");
  const { step_nm: grid, r_nm: along, z_nm: up } = index.grid;
  probe(found, 99, 0.49 * grid);
  z.dispatchEvent(new Event("change"));
  expect(r.valueAsNumber).toBeCloseTo(along[0] + grid * (along[1] - 1), 2);
  const rows = (z.valueAsNumber - up[0]) / grid;
  expect(rows).toBeCloseTo(Math.round(rows), 1);
  // On the left half the cross stays there while a height is typed.
  const picture = found.querySelector(".np-x-picture") as HTMLElement;
  const box = picture.getBoundingClientRect();
  const at = { clientX: box.left + box.width / 4, clientY: box.top + box.height / 2, bubbles: true };
  picture.dispatchEvent(new PointerEvent("pointerdown", at));
  const cross = () => Number(/h18M([\d.]+)/.exec(found.querySelector(".np-x-cross")?.getAttribute("d") ?? "")?.[1]);
  const [left, before] = [cross(), z.value];
  expect(left).toBeLessThan((picture.querySelector("svg") as SVGSVGElement).viewBox.baseVal.width / 2);
  z.value = String(Number(before) + grid);
  z.dispatchEvent(new Event("input", { bubbles: true }));
  expect(cross()).toBe(left);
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

test("a place in the water where one ion has no value is no part of the wall", async () => {
  const index = await recorded();
  const file = index.files[index.states[index.combinations[0][0]].map[0]];
  const [columns, rows] = [index.grid.r_nm[1], index.grid.z_nm[1]];
  const plain = ((await fetch(MAPS + file.name)).body as ReadableStream).pipeThrough(new DecompressionStream("gzip"));
  const bytes = new Uint8Array(await new Response(plain).arrayBuffer());
  const start = Object.keys(file.scales).indexOf("c_Na+_mol_m3") * file.states.length * columns * rows;
  // Between its nodes a cell's quadratic can dip, and the exporter then gives the points there no value.
  const dipped = bytes.slice();
  const row = Math.round((1 - index.grid.z_nm[0]) / index.grid.step_nm);
  for (let place = 0; place < file.states.length; place += 1)
    for (const up of [-1, 0, 1])
      dipped.fill(0, start + (place * rows + row + up) * columns, start + (place * rows + row + up) * columns + 2);
  const outline = (found: Element) => found.querySelector(".np-x-outline")?.getAttribute("d");
  const drawnFrom = async (name: string, held: Uint8Array) => {
    answered(MAPS + name, () => new Response(held.slice()));
    const found = await figure({
      alter: (each) => {
        each.files[index.files.indexOf(file)].name = name;
      },
    });
    await settled(found);
    return found;
  };
  const whole = outline(await drawnFrom("whole.maps", bytes));
  const found = await drawnFrom("dipped.maps", dipped);
  expect(outline(found)).toBe(whole);
  probe(found, 0, 1);
  const [ions] = Array.from(found.querySelectorAll(".np-x-reading"), (each) => each.textContent);
  expect(ions).toContain("no value here");
  expect(ions).not.toContain("no water here");
});

test("a colour bar ends in a point where the map goes past it, and only there", async () => {
  const past = async (limits?: [number, number]) => {
    const found = await figure({
      alter: (held) => {
        if (limits) held.quantities.find((each: Json) => each.name === "phi_V").limits = limits;
      },
    });
    await settled(found);
    const bar = found.querySelector('.np-x-map[aria-label="Potential"] .np-x-key i') as HTMLElement;
    return ["np-x-below", "np-x-beyond"].map((each) => bar.classList.contains(each));
  };
  expect(await past()).toEqual([false, false]);
  // The potential of 100 mV reaches 97 mV, and is above zero everywhere.
  expect(await past([-50, 50])).toEqual([false, true]);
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
    expect((found.querySelector(".np-x-shares") as HTMLElement).hidden).toBe(true);
    expect(text(found, ".np-x-shares .np-x-value")).toBe("");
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
  expect(text(found, ".np-x-total")).toMatch(/pA towards cis$/);
});

test("each term's current stands by its name, and a term switched off reads so", async () => {
  const index = await recorded();
  const found = await figure();
  const value = (ion: string, term: string) => {
    const group = found.querySelector(`[aria-label="${ion} current"]`) as HTMLElement;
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

test("where nothing drives an ion its net current is none, and its terms, which cancel, keep their own", async () => {
  const found = await figure({
    alter: (held) => {
      // As at 0 mV in a charged pore: the net currents are the solver's round-off, and more than a tenth of a pA.
      Object.assign(held.states[held.combinations[0][0]], {
        driven: false,
        current_A: 1.3e-13,
        currents_A: { "Na+": 1.2e-13, "Cl-": 1e-14 },
      });
      Object.assign(held.states[held.combinations[0][0]].terms_A["Na+"], { Diffusion: 9.8e-11, Migration: -1.76e-10 });
    },
  });
  expect(text(found, ".np-x-total")).toBe("0.0 pA");
  const rows = Array.from(found.querySelectorAll('[aria-label="Na\u207a current"] .np-x-row'), (each) => [
    text(each, ".np-x-term-name"),
    text(each, ".np-x-value"),
  ]);
  expect(rows).toContainEqual(["Diffusion", "98.0 pA"]);
  expect(rows).toContainEqual(["Migration", "\u2212176.0 pA"]);
  const said = Array.from(found.querySelectorAll("tbody tr"), (each) => [text(each, "th"), text(each, "td")]);
  expect(said.slice(0, 2)).toEqual([
    ["Current", "0.0 pA"],
    ["Na\u207a", "0.0 pA"],
  ]);
  expect(said).toContainEqual(["Migration", "\u2212176.0 pA"]);
});

test("a current that is round-off is gone and not reversed, whichever its sign", async () => {
  const index = await recorded();
  const { currents_A: left } = without(index, "physics.migration");
  const { currents_A: full } = index.states[index.combinations[0][0]];
  // The case that this is about: the round-off of one ion's points the other way.
  expect(Math.sign(left["Na+"])).not.toBe(Math.sign(full["Na+"]));
  const found = await figure({ query: "small.off=migration" });
  const rows = Array.from(found.querySelectorAll("tbody tr:not(.np-x-term)"), (each) => text(each, "td:last-child"));
  expect(rows).toEqual(["\u2212100.0%", "\u2212100.0%", "\u2212100.0%"]);
});

test("the bars keep one scale whatever is off, and one that goes past it ends in a point", async () => {
  const index = await recorded();
  const found = await figure({
    alter: (held) => {
      // Two parts off, which no single press from the full model gives.
      const flow = held.switches.findIndex((each: Json) => each.key === FLOW);
      const salt = held.switches.findIndex((each: Json) => each.key.endsWith("permittivity.concentration"));
      const state = held.states[held.combinations[0][(1 << flow) | (1 << salt)]];
      state.terms_A["Cl-"].Diffusion = -1e-6;
    },
  });
  const zero = () => (found.querySelector(".np-x-none-line") as HTMLElement).style.left;
  const bar = (ion: string, at: number) =>
    found.querySelectorAll<HTMLElement>(`[aria-label="${ion} current"] .np-x-bar`)[at];
  const before = zero();
  expect(index.states[index.combinations[0][0]].terms_A["Cl-"].Diffusion).toBeGreaterThan(0);
  expect(bar("Cl\u207b", 0).classList.contains("np-x-past")).toBe(false);
  button(found, "Permittivity (salt)").click();
  button(found, "Momentum").click();
  expect(zero()).toBe(before);
  const past = bar("Cl\u207b", 0);
  expect(past.classList.contains("np-x-past")).toBe(true);
  expect(past.classList.contains("np-x-down")).toBe(true);
  expect(past.style.left).toBe("0%");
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
  press(rings[1]);
  const state = index.states[index.combinations[1][0]];
  const amount = (state.current_A * 1e12).toFixed(1).replace("-", "\u2212");
  // A positive current flows from trans to cis (NUM-24).
  expect(text(found, ".np-x-total")).toBe(`${amount} pA towards ${state.current_A > 0 ? "cis" : "trans"}`);
  expect(found.querySelectorAll(".np-x-present").length).toBe(1);
});

test("a press on the curve goes to the nearest point, and to the present line's where two lines meet", async () => {
  const salts = [0.05, 0.15, 0.5];
  const found = await figure({
    state: "concentration_M=0.15&bias_V=-0.1",
    alter: (held) => {
      // Three salts over eleven voltages: no current at 0 mV, and rings that overlap.
      const volts = Array.from({ length: 11 }, (_, at) => (at - 5) / 50);
      const [point] = held.points;
      const [base] = held.states;
      held.page = ["curve", "currents"];
      held.axes = [
        salts.map((each) => ({ "electrolyte.concentration_M": each })),
        volts.map((each) => ({ "boundary_conditions.bias_V": each })),
      ];
      const places = salts.flatMap((salt) => volts.map((volt) => ({ salt, volt })));
      held.points = places.map(({ volt }) => ({ ...point, at: { "boundary_conditions.bias_V": volt } }));
      held.states = places.map(({ salt, volt }, at) => ({
        ...base,
        id: `s${at}`,
        point: at,
        current_A: salt * volt * 1e-8,
      }));
      held.combinations = places.map((_, at) => Array(2 ** held.switches.length).fill(at));
    },
  });
  const said = () => text(found, "[role=status]");
  const rings = () => Array.from(found.querySelectorAll(".np-x-ring"));
  const ringAt = (salt: string, volt: string) =>
    rings().find((each) => each.textContent?.startsWith(`${volt} mV, ${salt} M`)) as Element;
  press(ringAt("0.15", "0"));
  expect(said()).toContain("0.15 M and a voltage of 0 mV");
  press(ringAt("0.5", "100"));
  expect(said()).toContain("0.5 M and a voltage of 100 mV");
  // Nearer to one voltage than to the next, though the next one's ring lies there too.
  const step = Math.abs(centre(ringAt("0.5", "20")).x - centre(ringAt("0.5", "0")).x);
  expect(step).toBeLessThan(120);
  press(ringAt("0.5", "0"), Math.min(step * 0.4, 11));
  expect(said()).toContain("0.5 M and a voltage of 0 mV");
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
