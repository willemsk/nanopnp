// VER-158: the validation page's figure shows each compared number at its own value, under its own verdict, and leaves
// none out without saying so: a number beyond the scale stands at the edge, and one with no difference in the table.

import { expect, test } from "vitest";
import { button, figure, type Json, text } from "./figure";

const COLUMNS =
  "quantity model salt_M bias_mV ours reference error_percent share_of_limit verdict limit_is_an_amount".split(" ");

// 50 passes of 1%, an accepted miss of −4%, a miss of 500%, and one number that has no limit.
const ROWS = [
  ...Array.from({ length: 50 }, (_, at) => [0, 0, 0.01, at, 101, 100, 1, 0.5, 0, 0]),
  [0, 0, 0.1, -150, 96, 100, -4, 2, 1, 0],
  [1, 0, 1, 50, 0.6, 0.1, 500, 1.25, 2, 1],
  [2, 1, 1, 0, 1.9, 2, -5, null, 3, 0],
];

const DATA = {
  schema: "nanopnp/comparison-page/v0.11",
  commit: "abc",
  groups: [
    { key: "paper", title: "Against the paper" },
    { key: "measured", title: "Against the measurements" },
  ],
  quantities: [
    { name: "Current", unit: "pA", group: "paper" },
    { name: "Charge", unit: "e", group: "paper" },
    { name: "Ratio", unit: "", group: "measured" },
  ],
  models: ["Full", "Classical"],
  verdicts: [
    { key: "pass", name: "Within its limit" },
    { key: "accepted", name: "Accepted miss" },
    { key: "miss", name: "Miss" },
    { key: "shown", name: "Not judged" },
  ],
  columns: COLUMNS,
  rows: ROWS,
};

async function drawn(data: Json = DATA): Promise<HTMLElement> {
  const found = await figure({
    alter: (index) => {
      for (const key of Object.keys(index)) delete index[key];
      Object.assign(index, data);
    },
  });
  await expect.poll(() => found.querySelector(".np-c-plot svg, .np-x-failed")).not.toBeNull();
  return found;
}

/** The marks of a plot with a class. */
const marks = (found: Element, plot: number, kind: string) =>
  found.querySelectorAll(".np-c-plot")[plot].querySelectorAll(kind);

/** Where a mark stands across its plot. */
const across = (mark: Element) => Number(/translate\(([-\d.]+)/.exec(mark.getAttribute("transform") ?? "")?.[1]);

test("every number has one mark, and one beyond the scale stands at the edge", async () => {
  const found = await drawn();
  expect(marks(found, 0, ".np-c-pass")).toHaveLength(50);
  expect(marks(found, 0, ".np-c-shown")).toHaveLength(1);
  const [low] = marks(found, 0, ".np-c-accepted");
  const [passed] = marks(found, 0, ".np-c-pass");
  const [far] = marks(found, 0, ".np-c-miss");
  // The places are in proportion to the errors, about the line of no error.
  const zero = Number(/^M([\d.]+)/.exec(marks(found, 0, ".np-c-rule")[0].getAttribute("d") ?? "")?.[1]);
  expect((across(low) - zero) / (across(passed) - zero)).toBeCloseTo(-4, 1);
  expect(far.classList.contains("np-c-off")).toBe(true);
  expect(across(far)).toBeGreaterThan(across(passed));
  const cells = Array.from(found.querySelectorAll("tbody tr:first-child td"), (each) => each.textContent);
  expect(cells).toEqual(["Charge", "Full", "Miss", "1", "50", "0.6\u00a0e", "0.1\u00a0e", "500", "1.25*"]);
});

test("a verdict, a comparison and the limit choose what is shown", async () => {
  const found = await drawn();
  button(found, "Accepted miss").click();
  expect(found.querySelectorAll("tbody tr")).toHaveLength(1);
  expect(text(found, "tbody tr")).toContain("\u22124");
  expect(marks(found, 0, ".np-c-pass")).toHaveLength(0);

  button(found, "All results").click();
  const [group, measure] = found.querySelectorAll("select");
  group.value = "measured";
  group.dispatchEvent(new Event("change"));
  expect(text(found, "tbody")).toContain("Not judged");
  expect(found.querySelectorAll("tbody tr")).toHaveLength(1);
  // It has no limit, so a plot of shares of the limit has nothing to draw, and the table still holds it.
  measure.value = "1";
  measure.dispatchEvent(new Event("change"));
  expect(text(found, ".np-c-plot")).toBe("No comparison matches this choice.");
  expect(found.querySelectorAll("tbody tr")).toHaveLength(1);
});

test("the table ends with the numbers that have no share of a limit", async () => {
  const found = await drawn();
  const measure = found.querySelectorAll("select")[1];
  measure.value = "1";
  measure.dispatchEvent(new Event("change"));
  for (const more of found.querySelectorAll("button")) if (more.textContent?.startsWith("Show ")) more.click();
  const shares = Array.from(found.querySelectorAll("tbody tr"), (row) => row.lastElementChild?.textContent);
  expect(shares).toEqual(["2", "1.25*", ...Array.from({ length: 50 }, () => "0.5"), ""]);
});

test("the quantities offered are those of the chosen comparison", async () => {
  const found = await drawn();
  const [group, , quantity] = found.querySelectorAll("select");
  expect(Array.from(quantity.options, (each) => each.text)).toEqual(["Current", "Charge", "Ratio"]);
  group.value = "measured";
  group.dispatchEvent(new Event("change"));
  expect(Array.from(quantity.options, (each) => each.text)).toEqual(["Ratio"]);
  // The plot against the salt draws the one number of that quantity.
  expect(marks(found, 1, ".np-c-shown")).toHaveLength(1);
});

test("data of another version are not drawn", async () => {
  const found = await drawn({ ...DATA, columns: COLUMNS.toReversed() });
  expect(text(found, ".np-x-failed")).toContain("a different version");
});
