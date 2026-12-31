// VER-153 (d): the assistant's text drawn block by block, each number in its place, over the recorded project
// `assistant/assisted`. The blocks of the texts here are written by hand, and the reader is asked for them.

import { beforeAll, beforeEach, expect, test } from "vitest";
import type { Entry, Part } from "../../src/frame/assistant/held";
import { type Block, blocks, type Inline } from "../../src/frame/assistant/markdown";
import { type OpenPage, openPage } from "../page";
import { COLUMN, opened, taking, talked, within } from "./assistant";
import { all, button, eventually, first, found, pressed } from "./frame";

const text = (of: string): Part => ({ kind: "text", text: of, of: null, changed: false });
const marked = (of: string): Part => ({ ...text(of), kind: "marked" });
const RUN = "runs/charged-tube/000000000001";
const linked = (shown: string, more: Partial<Part> = {}): Part => ({
  kind: "linked",
  text: `[[a1/${shown}]]`,
  of: { kind: "run", names: [RUN], path: null },
  changed: false,
  shown,
  stored: `${shown} whole`,
  name: "Current",
  ...more,
});
const NUMBER = linked("1.7 nA");
const read = (...parts: (string | Part)[]): Block[] =>
  blocks(parts.map((each) => (typeof each === "string" ? text(each) : each)));
const line = (...of: Inline[]): Block => ({ kind: "paragraph", of });
const strong = (...of: Inline[]) => ({ mark: "strong" as const, of });
const em = (...of: Inline[]) => ({ mark: "em" as const, of });
const code = (...of: Inline[]) => ({ mark: "code" as const, of });

test("test_ver153_d_each_kind_of_block_is_read_as_it_is_written", () => {
  expect(read("## The *current*\n\nOne line\nand the next.\n\n```py\na | b\n# c\n```\n> said\n> - twice")).toEqual([
    { kind: "heading", of: ["The ", em("current")] },
    line("One line\nand the next."),
    { kind: "code", of: ["a | b\n# c"] },
    {
      kind: "quote",
      of: [line("said"), { kind: "list", items: [{ of: ["twice"], under: null }] }],
    },
  ]);
  expect(read("Runs:\n- a\n  goes on\n  - b\n    - c\n  - d\n\n* e\n\nThen.")).toEqual([
    line("Runs:"),
    {
      kind: "list",
      items: [
        {
          of: ["a\ngoes on"],
          under: [
            { of: ["b"], under: [{ of: ["c"], under: null }] },
            { of: ["d"], under: null },
          ],
        },
        { of: ["e"], under: null },
      ],
    },
    line("Then."),
  ]);
  expect(read("| a | b \\| c | d |\n|:--|--:|:-:|\n| 1 | 2 |\n| 3 | 4 | 5 | 6 |\nafter")).toEqual([
    {
      kind: "table",
      align: ["left", "right", "center", null],
      head: [["a"], ["b | c"], ["d"], []],
      rows: [
        [["1"], ["2"], [], []],
        [["3"], ["4"], ["5"], ["6"]],
      ],
    },
    line("after"),
  ]);
});

test("test_ver153_d_bold_italic_and_code_are_read_within_a_line_and_a_mark_that_never_ends_is_typed", () => {
  expect(read("**a *b* c** and ***d*** and `e_f *g*` and __h__ _i_")).toEqual([
    line(
      strong("a ", em("b"), " c"),
      " and ",
      strong(em("d")),
      " and ",
      code("e_f *g*"),
      " and ",
      strong("h"),
      " ",
      em("i"),
    ),
  ]);
  for (const typed of ["2*3*4 and current_A_max", "5 * 3 * 2", "a **b", "an `open tick", "**", "****"])
    expect(read(typed), typed).toEqual([line(typed)]);
});

test("test_ver153_d_a_number_keeps_its_place_in_a_cell_a_list_in_bold_and_in_code", () => {
  const second = marked("5 nA");
  expect(read("| Study | Current |\n|---|--:|\n| tube | ", NUMBER, " |\n| other | **", second, "** |")).toEqual([
    {
      kind: "table",
      align: [null, "right"],
      head: [["Study"], ["Current"]],
      rows: [
        [["tube"], [NUMBER]],
        [["other"], [strong(second)]],
      ],
    },
  ]);
  expect(read("- *", NUMBER, "* and `", second, "`")).toEqual([
    { kind: "list", items: [{ of: [em(NUMBER), " and ", code(second)], under: null }] },
  ]);
  expect(read(NUMBER, "*x*")).toEqual([line(NUMBER, em("x"))]);
});

test("test_ver153_d_a_private_character_of_the_models_own_stands_for_no_number", () => {
  // The first is the one that would stand for the first number.
  const planted = `a${String.fromCodePoint(0xf0000)}b${String.fromCodePoint(0xe000)}c${String.fromCodePoint(0x10fff0)}`;
  expect(read(planted, NUMBER)).toEqual([line("abc", NUMBER)]);
});

test("test_ver153_d_marks_and_quotes_without_end_are_read_and_the_deepest_shown_as_typed", () => {
  // A small model that repeats itself: a reader that calls itself for each one blanks the page for good.
  const many = 20_000;
  const [codes] = read("`x` ".repeat(many)) as Extract<Block, { kind: "paragraph" | "heading" }>[];
  expect(codes.of.filter((each) => typeof each === "object")).toHaveLength(many);
  let [block] = read(`${">".repeat(many)} deep`);
  let depth = 0;
  for (; block.kind === "quote"; depth += 1) [block] = block.of;
  expect(depth).toBeGreaterThanOrEqual(3);
  expect(block).toEqual(line(`${">".repeat(many - depth)} deep`));
  expect(read(`${"*a _a ".repeat(200)}b${" a_ a*".repeat(200)}`)).toHaveLength(1);
});

// -- On the page --------------------------------------------------------------------------------------------------

let page: OpenPage;
beforeAll(async () => {
  page = await openPage("assistant/assisted");
});
beforeEach(async () => {
  await page.fresh();
  ran.length = 0;
});
const ran: [string, unknown][] = [];

/** Show one answer alone in the talk. */
async function answered(...parts: Part[]): Promise<HTMLElement> {
  await opened(page);
  const spoken: Entry = { kind: "spoken", at: "2026-12-31T08:00:00Z", parts };
  talked(page, () => [spoken]);
  await eventually(() => within(".np-SaidText").length).toBe(1);
  await page.quiet();
  return first(`${COLUMN} .np-SaidText`);
}

test("test_ver153_d_html_a_link_and_an_image_are_shown_as_typed_and_draw_no_element", async () => {
  const typed = '<img src="http://example.org/a.png"> [a](http://example.org) ![b](http://example.org/b.png) <b>c</b>';
  const drawn = await answered(text(typed));
  expect(drawn.textContent).toBe(typed);
  expect(all("img, a, b, svg, iframe", drawn)).toEqual([]);
});

test("test_ver153_d_a_linked_number_shows_its_text_and_opens_its_whole_value_and_each_source", {
  tags: ["ci"],
}, async () => {
  const LEADS = ["analysis:show-run", "app:show-field", "app:show-tool", "app:suite-analysis"];
  await taking(LEADS, (id, args) => ran.push([id, args]));
  const other = "runs/tube-iv/000000000003";
  const cases: [Part, string[], [string, unknown][]][] = [
    [NUMBER, ["Run", "charged-tube, 000000000001"], [["Open run", ["analysis:show-run", { run: RUN }]]]],
    [
      linked("2 %", { of: { kind: "run", names: [RUN, other], path: null } }),
      ["Run", "tube-iv, 000000000003"],
      [
        ["Open run of charged-tube", ["analysis:show-run", { run: RUN }]],
        ["Open run of tube-iv", ["analysis:show-run", { run: other }]],
      ],
    ],
    [
      linked("3 %", { of: { kind: "run", names: [RUN, `${RUN}a`], path: null } }),
      ["charged-tube, 000000000001a"],
      [
        ["Open run of charged-tube, 000000000001", ["analysis:show-run", { run: RUN }]],
        ["Open run of charged-tube, 000000000001a", ["analysis:show-run", { run: `${RUN}a` }]],
      ],
    ],
    [
      linked("10 mV", { of: { kind: "item", names: ["study/tube-iv"], path: "b.bias_V" }, changed: true }),
      ["Study", "tube-iv", "The value in the project has changed since."],
      [["Show value", ["app:show-field", { item: "study/tube-iv", path: "b.bias_V" }]]],
    ],
    [
      linked("12", { of: { kind: "sweep", names: ["sweeps/tube-iv"], path: null } }),
      ["Sweep", "tube-iv"],
      [["Open sweep", ["app:show-tool", { item: "study/tube-iv", tool: "study:runs" }]]],
    ],
    [
      linked("3", { of: { kind: "results", names: ["results"], path: "cuts/axis/at_nm" } }),
      ["Results", "cuts/axis/at_nm"],
      [["Open Analysis", ["app:suite-analysis", {}]]],
    ],
  ];
  for (const [part, words, ways] of cases) {
    const drawn = await answered(text("It is "), part, text("."));
    expect(drawn.textContent).toBe(`It is ${part.shown}${part.changed ? " (changed since)" : ""}.`);
    for (const [label, command] of ways) {
      await pressed(`${COLUMN} [data-linked]`);
      const box = await found(".np-LinkedDialog");
      expect(box.textContent).toContain(`Current${part.stored}`);
      for (const each of words) expect(box.textContent).toContain(each);
      await button(label, ".np-LinkedDialog");
      await eventually(() => all(".np-LinkedDialog")).toEqual([]);
      expect(ran.splice(0)).toEqual([command]);
    }
  }
});

test("test_ver153_d_each_marked_number_has_its_words_and_the_line_under_the_answer_counts_them", async () => {
  const drawn = await answered(text("About "), marked("146 mV"), text(" and "), NUMBER, text("."));
  const [each] = all(".np-Marked", drawn);
  expect(each.textContent).toBe("146 mV? (not from a run or a setting)");
  expect(first(".np-SaidCount", drawn).textContent).toBe(
    "1 number was written by the model, not read from a run or a setting. Check it before you use it.",
  );
  const three = await answered(marked("1"), text(" "), marked("2"), text(" "), marked("3"), text(" "), NUMBER);
  expect(first(".np-SaidCount", three).textContent).toMatch(
    /^3 numbers were written by the model, not read from a run or a setting\./,
  );
  // An answer with no number of the project's says so.
  const alone = await answered(marked("1"), text(" "), marked("2"));
  expect(first(".np-SaidCount", alone).textContent).toMatch(
    /^All 2 numbers were written by the model, not read from a run or a setting\./,
  );
  const none = await answered(text("No number, and "), NUMBER);
  expect(all(".np-SaidCount, .np-Marked", none)).toEqual([]);
});
