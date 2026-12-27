// VER-103 (m), (v), (x), (z) and (aa) and VER-125 (i), on the page's side: the shared table over the gallery's recorded scenes.

import { afterEach, beforeEach, expect, onTestFinished, test, vi } from "vitest";
import { commands, userEvent } from "vitest/browser";
import { tabular } from "../../plugins/views/latex";
import type { TableScene } from "../../src/scenes";
import { type Answers, answersOf } from "../answers";
import { aim, clipboard, drag, press } from "../browser";
import { type Mounted, mountView } from "../mount";
import {
  all,
  copied,
  csvRows,
  eventually,
  latex,
  leadsOn,
  NEXT,
  one,
  pointerAway,
  probeOf as probe,
  walkExports,
} from "./helpers";

const MARKS = "gallery:marks";
const MEANING = 1;
const ORDER = 3;
const STEP_PX = 16;
const LONG_ROWS = 1000;
const PACE_MS = 500;
const SCROLLED_PX = 40;

let answers: Answers;
beforeEach(async () => {
  await pointerAway();
  answers = await answersOf("gallery/solved");
});
afterEach(() => {
  vi.useRealTimers();
});

const sceneOf = (read: string): TableScene => answers[`gallery/${read}`] as TableScene;
const table = (read: string): Promise<Mounted> => mountView("views:table", { source: `gallery/${read}` }, answers);

const row = (view: Mounted, key: string): HTMLElement => one(view, `tbody tr[data-key='${key}']`);
const body = (view: Mounted): HTMLElement => one(view, ".np-views-table-body");
const head = (view: Mounted, column: number): Promise<void> =>
  press(() => one(view, `thead th[data-column='${column}'] button`));
const group = (view: Mounted, name: string): Promise<void> =>
  press(() => one(view, `tr[data-header='${name}'] button`));
const filter = (view: Mounted, words: string): Promise<void> => userEvent.fill(one(view, "[data-filter]"), words);
const focused = (): string | null => (document.activeElement as HTMLElement | null)?.dataset.key ?? null;

/** The keys of the rows shown, in the page's order. */
const keys = (view: Mounted): (string | undefined)[] =>
  all(view, "tbody tr[data-key]")
    .filter((each) => each.offsetParent !== null)
    .map((each) => each.dataset.key);

/** Change what the server answers, name the topic, and wait for the draw that follows. */
async function reread(view: Mounted, change: () => void = () => undefined): Promise<void> {
  const before = view.drawn();
  change();
  view.changed(MARKS);
  await eventually(() => view.drawn()).toBeGreaterThan(before);
}

const near = (found: number[], expected: number[]): void => {
  expect(found).toHaveLength(expected.length);
  for (const [at, value] of expected.entries()) expect(Math.abs(found[at] - value)).toBeLessThanOrEqual(1);
};

// -- (m) ----------------------------------------------------------------------------------------------------------

const picked = { name: "gallery/pick-row", values: { source: "gallery", key: "s1" }, files: {} };

test("test_ver103_m_a_tables_row_clicked_is_written_with_its_key_and_drawn_picked", async () => {
  const view = await table("table");
  await press(() => one(view, "tbody tr[data-key='s1'] td"));
  expect(view.writes).toEqual([picked]);
  await reread(view, () => {
    sceneOf("table").picked = ["s1"];
  });
  expect(all(view, "tbody tr[data-picked]").map((each) => each.dataset.key)).toEqual(["s1"]);
});

test("test_ver103_m_a_tables_row_reached_by_the_arrows_and_entered_is_written", async () => {
  const view = await table("table");
  body(view).focus();
  await userEvent.keyboard("{ArrowDown}{ArrowDown}{Enter}");
  expect(view.writes).toEqual([picked]);
  await reread(view, () => {
    sceneOf("table").picked = ["s1"];
  });
  expect(row(view, "s1").dataset.picked).toBeDefined();
});

test("test_ver103_m_a_number_typed_and_entered_is_written_picking_nothing_and_escape_writes_none", async () => {
  // A box whose Enter picks its row, or whose Escape still writes the text, sends what the user took back.
  const view = await table("table");
  const box = (): HTMLInputElement => one(view, "tbody tr[data-key='s1'] input[data-field='order']");
  await userEvent.fill(box(), "12.5");
  await userEvent.keyboard("{Enter}");
  const written = [
    { name: "gallery/edit-cell", values: { source: "gallery", key: "s1", field: "order", value: "12.5" }, files: {} },
  ];
  expect(view.writes).toEqual(written);
  await reread(view, () => {
    sceneOf("table").rows[1][ORDER] = "12.5";
  });
  expect(box().dataset.read).toBe("12.5");
  await userEvent.fill(box(), "99");
  await userEvent.keyboard("{Escape}");
  expect(box().value).toBe("12.5");
  body(view).focus();
  expect(view.writes).toEqual(written);
});

test("test_ver103_m_the_filter_leaves_the_rows_that_hold_each_typed_word", async () => {
  const view = await table("table");
  const scene = sceneOf("table");
  const word = scene.rows[0][MEANING].split(/\s+/)[0];
  await filter(view, word);
  const expected = (scene.keys ?? []).filter((_key, at) =>
    scene.rows[at].join(" ").toLowerCase().includes(word.toLowerCase()),
  );
  const kept = all(view, "tbody tr:not(.np-views-group)")
    .filter((each) => !each.hidden)
    .map((each) => each.dataset.key);
  expect(kept).toEqual(expected);
  expect(kept.length).toBeGreaterThan(0);
  expect(one(view, "[data-count]").textContent).toBe(`${kept.length} of ${scene.rows.length} rows`);
});

// -- (v) ----------------------------------------------------------------------------------------------------------

/** Each body of the table: its group's header, and its rows' keys, all of them and those shown. */
const bodies = (view: Mounted) =>
  all(view, "tbody").map((each) => {
    const header = each.querySelector<HTMLElement>("tr.np-views-group");
    const rows = [...each.querySelectorAll<HTMLElement>("tr:not(.np-views-group)")];
    return {
      group: header?.dataset.header ?? null,
      headerShown: header ? !header.hidden && header.offsetParent !== null : null,
      expanded: header?.querySelector("button")?.getAttribute("aria-expanded") ?? null,
      keys: rows.map((found) => found.dataset.key),
      shown: rows.filter((found) => found.offsetParent !== null).map((found) => found.dataset.key),
    };
  });

/** The scene's keys, a list for each run of one group, each ordered by `sign` times its order's value. */
function byGroup(scene: TableScene, sign = 0): string[][] {
  const runs: { group: string | null | undefined; at: number[] }[] = [];
  for (const at of scene.rows.keys()) {
    const name = scene.groups?.[at];
    if (runs.at(-1)?.group !== name || runs.length === 0) runs.push({ group: name, at: [] });
    runs.at(-1)?.at.push(at);
  }
  const value = (at: number): number => Number(scene.values?.[at]?.[ORDER]);
  return runs.map((run) => run.at.sort((a, b) => sign * (value(a) - value(b))).map((at) => scene.keys?.[at] ?? ""));
}

test("test_ver103_v_a_column_head_sorts_each_group_by_the_scenes_values_then_as_read", async () => {
  const view = await table("table");
  const scene = sceneOf("table");
  const orders = [];
  for (let press = 0; press < 3; press += 1) {
    await head(view, ORDER);
    orders.push(bodies(view).map((each) => each.keys));
  }
  expect(orders[0]).toEqual(byGroup(scene, 1));
  expect(orders[1]).toEqual(byGroup(scene, -1));
  expect(orders[2]).toEqual(byGroup(scene));
  expect(one(view, `thead th[data-column='${ORDER}']`).getAttribute("aria-sort")).toBeNull();
});

test("test_ver103_v_a_groups_header_folds_its_rows_and_shows_them_again", async () => {
  const view = await table("table");
  await group(view, "First");
  const folded = bodies(view);
  await group(view, "First");
  const shown = bodies(view);
  expect(folded[0]).toMatchObject({ shown: [], expanded: "false", headerShown: true });
  expect(folded[1].shown).toEqual(folded[1].keys);
  expect(shown[0].shown).toEqual(shown[0].keys);
  expect(shown[0].expanded).toBe("true");
});

test("test_ver103_v_the_sort_a_fold_and_the_scroll_stand_through_a_read", async () => {
  const view = await table("table");
  await head(view, ORDER);
  await group(view, "Second");
  body(view).style.cssText = "flex: none; height: 120px;";
  body(view).scrollTop = SCROLLED_PX;
  (document.activeElement as HTMLElement | null)?.blur();
  const before = bodies(view);
  await reread(view);
  expect(bodies(view)).toEqual(before);
  expect(before[1].shown).toEqual([]);
  expect(body(view).scrollTop).toBe(SCROLLED_PX);
});

test("test_ver103_v_a_filter_neither_unfolds_a_folded_group_nor_hides_its_header_while_a_row_holds_it", async () => {
  const view = await table("table");
  const scene = sceneOf("table");
  await group(view, "First");
  await filter(view, scene.rows[scene.groups?.indexOf("First") ?? 0][MEANING].split(/\s+/)[0]);
  expect(bodies(view)[0]).toMatchObject({ shown: [], expanded: "false", headerShown: true });
});

// -- (x) ----------------------------------------------------------------------------------------------------------

const plain = (cells: string[]): string[] => cells.map((cell) => cell.replaceAll("$", ""));

test("test_ver103_x_a_tables_copy_csv_holds_its_columns_and_quotes_a_field_as_rfc_4180_says", async () => {
  const view = await table("table");
  const scene = sceneOf("table");
  const text = await copied(view, "copy-csv");
  expect(csvRows(text)).toEqual([scene.columns, ...scene.rows.map(plain)]);
  expect(text).toContain('"a, ""b"" _^~\\{}"');
  expect(text.endsWith("\r\n")).toBe(true);
});

test("test_ver103_x_a_tables_copy_csv_writes_a_number_as_a_spreadsheet_reads_it", async () => {
  // A U+2212 or a raised power of ten is read as text, so a column of a sweep's bias would not add up.
  const found = structuredClone(sceneOf("table"));
  const said = ["\u22120.1", "10\u207b\u2078", "\u22122.5\u2009\u00d7\u200910\u207b\u00b9\u2070", "\u22122.5\u202fpm"];
  for (const [at, text] of said.entries()) found.rows[at][MEANING] = text;
  answers["gallery/table"] = found;
  const view = await table("table");
  const rows = csvRows(await copied(view, "copy-csv")).slice(1);
  expect(rows.slice(0, 4).map((row) => row[MEANING])).toEqual(["-0.1", "1e-8", "-2.5e-10", said[3]]);
});

test("test_ver103_x_a_tables_copy_latex_escapes_latexs_special_characters_outside_dollars", async () => {
  const view = await table("table");
  const scene = sceneOf("table");
  const lines = (await copied(view, "copy-latex")).trim().split("\n");
  const special = scene.rows.find((cells) => cells[MEANING] === 'a, "b" _^~\\{}') ?? [];
  expect(lines[1]).toBe(`${scene.columns.join(" & ")} \\\\`);
  expect(lines).toContain(
    `$q$ & a, "b" \\_\\textasciicircum{}\\textasciitilde{}\\textbackslash{}\\{\\} & ${special[2]} & ${special[3]} \\\\`,
  );
  expect(lines.slice(3, -1)).toEqual(scene.rows.map((cells) => `${cells.map(latex).join(" & ")} \\\\`));
});

test("test_ver103_x_a_tables_copy_latex_writes_an_ions_raised_charge_as_mathematics", async () => {
  // pdfLaTeX stops at U+207A and U+207B, which its text fonts do not hold.
  const found = structuredClone(sceneOf("table"));
  const said = ["currents (Na\u207a)", "SO4\u00b2\u207b", "10\u207b\u00b9\u2076"];
  for (const [at, text] of said.entries()) found.rows[at][MEANING] = text;
  answers["gallery/table"] = found;
  const lines = (await copied(await table("table"), "copy-latex")).split("\n").slice(3, 6);
  const cells = lines.map((line) => line.split(" & ")[MEANING]);
  expect(cells).toEqual(["currents (Na$^{+}$)", "SO4$^{2-}$", "10$^{-16}$"]);
});

// Each text a cell, a head or a unit may hold, under *Natural* and *SI*, and what LaTeX's text of it is, by hand.
const WRITTEN_AS: [said: string, latex: string][] = [
  ["\u22122.5\u2009×\u200910⁻¹\u202fnm", "$-$2.5\\,$\\times$\\,10$^{-1}$\\,nm"],
  ["150\u202fmol\u202fm⁻³", "150\\,mol\\,m$^{-3}$"],
  ["\u22121.92\u202faC", "$-$1.92\\,aC"],
  ["1.6\u202fµm, 2\u202fμN, 3\u202fÅ", "1.6\\,$\\mu$m, 2\\,$\\mu$N, 3\\,\\AA{}"],
  ["C·m⁻²", "C$\\cdot$m$^{-2}$"],
  ["12° 5′ 3″", "12$^{\\circ }$ 5$^{\\prime }$ 3$^{\\prime\\prime }$"],
  ["εᵣ, D₀, ρ₊, Cₙ", "$\\varepsilon_{r}$, D$_{0}$, $\\rho_{+}$, C$_{n}$"],
  ["potential φ, λ, π, ΔG, Χ", "potential $\\varphi$, $\\lambda$, $\\pi$, $\\Delta$G, $\\mathrm{X}$"],
  ["⟨c⟩ ±5", "$\\langle$c$\\rangle$ $\\pm$5"],
  ["0 < r ≤ R, |z| ≥ 1, x ∈ A", "0 $<$ r $\\le$ R, $|$z$|$ $\\ge$ 1, x $\\in$ A"],
  ["✓ built, ✕ blocked, ○ → ●", "$\\surd$ built, $\\times$ blocked, $\\circ$ $\\rightarrow$ $\\bullet$"],
  ["Mesh › Wall – a “b”… — §4", "Mesh $>$ Wall -- a ``b''\\ldots{} --- \\S{}4"],
  // Two exponents on one sign stop LaTeX.
  ["SO₄²⁻, 3²°", "SO$_{4}{}^{2-}$, 3$^{2\\circ }$"],
  ["Gouy–Chapman, Müller", "Gouy--Chapman, Müller"],
  ["$c_i$ at −1, 5 $", "$c_i$ at $-$1, 5 \\$"],
];

test("test_ver103_x_copy_latex_writes_every_sign_beyond_ascii_as_a_command_pdflatex_has", async () => {
  // pdfLaTeX stops at a sign its fonts do not hold, as U+2212 and U+202F, which each number may have.
  const found = structuredClone(sceneOf("table"));
  const many = Array.from({ length: Math.ceil(WRITTEN_AS.length / found.rows.length) }, () => found.rows).flat();
  found.rows = WRITTEN_AS.map(([said], at) => many[at].map((cell, column) => (column === MEANING ? said : cell)));
  if (found.keys) found.keys = WRITTEN_AS.map((_, at) => `w${at}`);
  answers["gallery/table"] = { ...found, parents: undefined, opened: undefined } as TableScene;
  const lines = (await copied(await table("table"), "copy-latex")).split("\n").slice(3, 3 + WRITTEN_AS.length);
  expect(lines.map((line) => line.split(" & ")[MEANING])).toEqual(WRITTEN_AS.map(([, latex]) => latex));
});

test("test_ver103_x_copy_latex_leaves_no_sign_of_any_recorded_table_that_pdflatex_refuses", async () => {
  // A sign that a table gains later, with no command in the list, stops here and not in a user's paper.
  const folders = Object.keys(import.meta.glob("../answers/*/*/index.json")).map((path) => path.split("/").slice(2, 4));
  const held: [columns: string[], rows: string[][]][] = [];
  const walk = (each: unknown): void => {
    if (typeof each !== "object" || each === null || ArrayBuffer.isView(each)) return;
    const { columns, rows } = each as { columns?: unknown; rows?: unknown };
    if (Array.isArray(columns) && Array.isArray(rows)) {
      const text = (cell: unknown): string =>
        typeof cell === "string" ? cell : ((cell as { text?: string })?.text ?? "");
      held.push([columns.map(text), rows.map((cells) => (Array.isArray(cells) ? cells.map(text) : []))]);
    }
    for (const part of Object.values(each)) walk(part);
  };
  for (const folder of folders) walk(await answersOf(folder.join("/")));
  expect(folders.length).toBeGreaterThan(10);
  expect(held.length).toBeGreaterThan(50);
  const refused = new Set<string>();
  for (const [columns, rows] of held) {
    const text = tabular(columns, rows);
    // Latin letters with an accent are the one thing beyond ASCII that pdfLaTeX reads without a package.
    for (const sign of text.match(/[^\n -~\u00c0-\u017f]/gu) ?? []) refused.add(sign);
    expect(text).not.toMatch(/\$\$|\\\\\n\s*[[*]/);
    expect((text.match(/(?<!\\)\$/g) ?? []).length % 2).toBe(0);
  }
  expect([...refused]).toEqual([]);
});

test("test_ver103_x_copy_latex_keeps_a_row_that_opens_with_a_bracket_out_of_the_row_before", () => {
  // `\\\\` takes a bracket after it as the space to leave, and a star as its own form.
  const lines = tabular(["a"], [["[0, 1]"], ["*"], ["b [1]"]]).split("\n");
  expect(lines.slice(3, 6)).toEqual(["{}[0, 1] \\\\", "{}* \\\\", "b [1] \\\\"]);
});

test("test_ver125_i_a_tables_copies_open_from_export_by_the_keys_and_by_enter_copy", async () => {
  const view = await table("table");
  await walkExports(view, ["Copy CSV", "Copy LaTeX"]);
  const held = clipboard();
  await userEvent.keyboard("{Enter}{Enter}");
  await eventually(() => csvRows(held.text)).toEqual([sceneOf("table").columns, ...sceneOf("table").rows.map(plain)]);
  // Closed by the copy, it says *Copied* at its button, which holds the focus.
  expect(document.activeElement).toBe(one(view, "button[data-tool='export']"));
  await eventually(() => document.querySelector(".np-views-tooltip:not([hidden])")?.textContent).toBe("Copied");
});

// -- (z), rows under rows, a long table's window, and a view's pace -------------------------------------------------

/** The answer with the sweep `a` open, its three points under it, as the server answers its button's write. */
function open(scene: TableScene): TableScene {
  const at = scene.keys?.indexOf("a") ?? -1;
  const from = scene.keys?.indexOf("b:0") ?? -1;
  const found = structuredClone(scene);
  const under = <T>(list: T[], make: (own: number) => T): void => void list.splice(at + 1, 0, ...[0, 1, 2].map(make));
  under(found.keys ?? [], (own) => `a:${own}`);
  under(found.rows, (own) => [`Point ${own} in water`, scene.rows[from + own][1]]);
  under(found.values ?? [], (own) => scene.values?.[from + own] ?? []);
  under(found.levels ?? [], () => 1);
  under(found.opens ?? [], () => null);
  if (found.opens) found.opens[at] = true;
  return found;
}

test("test_ver103_z_a_rows_button_and_the_right_arrow_show_the_rows_under_it", async () => {
  // A button that picks its row in place of opening it, or a key the row passes over, leaves a sweep's points out of
  // a keyboard's reach.
  const shut = structuredClone(sceneOf("opening"));
  const view = await table("opening");
  const button = (): HTMLElement => one(view, "tbody tr[data-key='a'] button");
  const fold = (shown: boolean) => ({
    name: "gallery/open-row",
    values: { source: "gallery", key: "a", open: shown },
    files: {},
  });
  const answer = (scene: TableScene) => (): void => {
    answers["gallery/opening"] = scene;
  };
  expect(await commands.named("button", "Sweep A")).toBe(1);
  expect(button().getAttribute("aria-expanded")).toBe("false");
  await press(button);
  // The one write folds: none picks the row.
  expect(view.writes).toEqual([fold(true)]);
  await reread(view, answer(open(shut)));
  expect(button().getAttribute("aria-expanded")).toBe("true");
  expect(document.activeElement).toBe(button());
  const opened = keys(view);
  expect(opened).toEqual(["r1", "r2", "a", "a:0", "a:1", "a:2", "b", "b:0", "b:1", "b:2", "c"]);
  await press(button);
  expect(view.writes.at(-1)).toEqual(fold(false));
  await reread(view, answer(shut));
  expect(keys(view)).not.toContain("a:0");
  row(view, "a").focus();
  await userEvent.keyboard("{ArrowRight}");
  expect(view.writes.at(-1)).toEqual(fold(true));
  await reread(view, answer(open(shut)));
  expect(keys(view)).toEqual(opened);
  expect(document.activeElement).toBe(row(view, "a"));
  expect(view.writes).toHaveLength(3);
  // A chord is the browser's or the system's, as Command and Left, and folds nothing.
  await userEvent.keyboard("{Control>}{ArrowLeft}{/Control}");
  expect(view.writes).toHaveLength(3);
  expect(keys(view)).toEqual(opened);
  await userEvent.keyboard("{ArrowLeft}");
  expect(view.writes.slice(3)).toEqual([fold(false)]);
  await reread(view, answer(shut));
  expect(keys(view)).not.toContain("a:0");
});

test("test_ver103_z_a_rows_chevron_turns_with_no_transition_under_reduced_motion", async () => {
  // A time written in the view's own style follows neither the system nor the setting (WB-23).
  const view = await table("opening");
  const time = () => getComputedStyle(one(view, ".np-views-opens"), "::before").transitionDuration;
  const root = document.documentElement;
  onTestFinished(() => void delete root.dataset.motion);
  root.dataset.motion = "full";
  expect(time()).toBe("0.12s");
  root.dataset.motion = "reduce";
  expect(time()).toBe("0s");
});

test("test_ver103_z_the_sort_keeps_each_row_under_its_parent", async () => {
  // Sorted alone, a point of 8 nA stands under a run and reads as the run's.
  const view = await table("opening");
  const orders = [];
  for (let press = 0; press < 3; press += 1) {
    await head(view, 1);
    orders.push(keys(view));
  }
  expect(orders).toEqual([
    ["a", "r1", "c", "b", "b:1", "b:2", "b:0", "r2"],
    ["r2", "b", "b:0", "b:2", "b:1", "c", "r1", "a"],
    ["r1", "r2", "a", "b", "b:0", "b:1", "b:2", "c"],
  ]);
});

test("test_ver103_z_the_filter_keeps_a_parent_whose_row_holds_the_words", async () => {
  // Only the points hold the word: without their sweep's row, nothing says whose they are.
  const view = await table("opening");
  await filter(view, "brine");
  expect(one(view, "[data-count]").textContent).toBe("4 of 8 rows");
  expect(keys(view)).toEqual(["b", "b:0", "b:1", "b:2"]);
});

/** How many rows the page holds, which the view's probe counts too. */
function rowsDrawn(view: Mounted): number {
  const drawn = all(view, "tbody tr[data-key]").length;
  expect(probe(view).drawn).toBe(drawn);
  return drawn;
}

test("test_ver103_z_a_long_table_draws_the_rows_near_the_visible_ones_and_reaches_its_last", async () => {
  // A window that stops short, or a key that ends at its edge, hides the oldest runs unsaid.
  const view = await table("long");
  const last = `n${LONG_ROWS - 1}`;
  expect(one(view, "table").getAttribute("aria-rowcount")).toBe(String(LONG_ROWS + 1));
  const first = rowsDrawn(view);
  body(view).focus();
  await userEvent.keyboard("{End}");
  await eventually(focused).toBe(last);
  await expect.element(row(view, last)).toBeInViewport({ ratio: 1 });
  await expect.poll(() => rowsDrawn(view)).toBeGreaterThan(0);
  expect(row(view, last).getAttribute("aria-rowindex")).toBe(String(LONG_ROWS + 1));
  const atLast = rowsDrawn(view);
  await userEvent.keyboard("{ArrowUp}");
  await expect.poll(focused).toBe(`n${LONG_ROWS - 2}`);
  await userEvent.keyboard("{ArrowDown}{Enter}");
  expect(view.writes).toEqual([{ name: "gallery/pick-row", values: { source: "gallery", key: last }, files: {} }]);
  await reread(view, () => {
    sceneOf("long").picked = [last];
  });
  expect(all(view, "tbody tr[data-picked]").map((each) => each.dataset.key)).toEqual([last]);
  expect(new Set(all(view, "tbody tr[data-key]").map((each) => each.offsetHeight)).size).toBe(1);
  for (const drawn of [first, atLast]) {
    expect(drawn).toBeGreaterThan(0);
    expect(drawn).toBeLessThan(300);
  }
  expect(focused()).toBe(last);
});

const halfway = (view: Mounted): void => {
  body(view).scrollTop = body(view).scrollHeight / 2;
};

test("test_ver103_z_a_row_scrolled_out_of_a_long_table_keeps_the_arrows_place", async () => {
  // The focus dropped to the page's body with its row, a keyboard starts again from the top.
  const view = await table("long");
  body(view).focus();
  await userEvent.keyboard("{Home}{ArrowDown}{ArrowDown}");
  expect(focused()).toBe("n2");
  halfway(view);
  await eventually(() => all(view, "tbody tr[data-key='n2']").length).toBe(0);
  expect(document.activeElement).toBe(body(view));
  await expect
    .poll(() => {
      const box = body(view).getBoundingClientRect();
      const centre = box.top + box.height / 2;
      return all(view, "tbody tr[data-key]").some((each) => {
        const at = each.getBoundingClientRect();
        return at.top <= centre && at.bottom >= centre;
      });
    })
    .toBe(true);
  await userEvent.keyboard("{ArrowDown}");
  await expect.poll(focused).toBe("n3");
  await expect.element(row(view, "n3")).toBeInViewport({ ratio: 1 });
});

test("test_ver103_z_a_groups_header_scrolled_out_of_a_long_table_leaves_the_table_the_focus", async () => {
  // The focus dropped to the page's body with the header, no key scrolls the table any more.
  sceneOf("long").groups = sceneOf("long").rows.map((_row, at) => (at < LONG_ROWS / 2 ? "first" : "second"));
  const view = await table("long");
  one(view, "tr[data-header='first'] button").focus();
  halfway(view);
  await eventually(() => all(view, "tr[data-header='first']").length).toBe(0);
  expect(document.activeElement).toBe(body(view));
});

test("test_ver103_z_a_long_tables_filter_sort_and_copy_reach_the_rows_not_drawn", async () => {
  // Taken from the page's rows, each would answer for the few drawn and say nothing of the rest.
  const view = await table("long");
  const scene = sceneOf("long");
  const value = (at: number): number => Number(scene.values?.[at]?.[1]);
  const byOrder = [...scene.rows.keys()].sort((a, b) => value(a) - value(b));
  await head(view, 1);
  expect(keys(view)[0]).toBe(`n${byOrder[0]}`);
  expect(csvRows(await copied(view, "copy-csv")).slice(1)).toEqual(byOrder.map((at) => scene.rows[at]));
  await filter(view, "row 77");
  const kept = byOrder.filter((at) => `${scene.rows[at][0]} ${scene.rows[at][1]}`.includes("77"));
  expect(one(view, "[data-count]").textContent).toBe(`${kept.length} of ${LONG_ROWS} rows`);
  expect(keys(view)).toEqual(kept.map((at) => `n${at}`));
});

test("test_ver103_z_a_paced_view_reads_once_for_many_topics_and_never_drops_the_last", async () => {
  // Read at each topic, a running sweep's list is never still; the last topic dropped, it shows a run as running for
  // ever.
  vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout", "performance"] });
  let beats = 0;
  const scene = sceneOf("paced");
  answers["gallery/paced"] = () => ({ ...scene, rows: [[String(beats)]] });
  const view = await table("paced");
  const shown = (): string | null => one(view, "tbody th").textContent;
  const beat = (times: number): void => {
    for (let each = 0; each < times; each += 1) {
      beats += 1;
      view.changed("gallery:beat");
    }
  };
  expect(view.asked).toHaveLength(1);
  // The pace since the view's first read is over, so this topic reads at once.
  await vi.advanceTimersByTimeAsync(PACE_MS);
  beat(1);
  await vi.advanceTimersByTimeAsync(0);
  expect(shown()).toBe("1");
  expect(view.asked).toHaveLength(2);
  beat(10);
  await vi.advanceTimersByTimeAsync(PACE_MS - 1);
  expect(shown()).toBe("1");
  expect(view.asked).toHaveLength(2);
  await vi.advanceTimersByTimeAsync(1);
  expect(shown()).toBe("11");
  expect(view.asked).toHaveLength(3);
  await vi.advanceTimersByTimeAsync(PACE_MS);
  expect(view.asked).toHaveLength(3);
});

// -- (aa), a column's width set by its edge -------------------------------------------------------------------------

const grip = (view: Mounted, column: number): HTMLElement =>
  one(view, `thead th[data-column='${column}'] [role='separator']`);
/** Wait until the columns are as wide as `expected`, within a pixel: a width is set as the table is laid out. */
const wide = (view: Mounted, expected: number[], columns = [...expected.keys()]): Promise<void> =>
  expect
    .poll(() => {
      const found = widths(view);
      near(
        columns.map((column) => found[column]),
        columns.map((column) => expected[column]),
      );
      return found.length;
    })
    .toBe(expected.length) as unknown as Promise<void>;
const widths = (view: Mounted): number[] => all(view, "thead th").map((each) => each.getBoundingClientRect().width);
const dragEdge = async (view: Mounted, column: number, by: number): Promise<void> =>
  drag(await aim(() => grip(view, column)), { x: by, y: 0 });

/** How many of a column's cells an ellipsis cuts. */
const cut = (view: Mounted, column: number): number =>
  all(view, "tbody tr[data-key]")
    .map((each) => (each as HTMLTableRowElement).cells[column])
    .filter((cell) => cell.scrollWidth > cell.clientWidth).length;

/** The heads, and the names of rows with rows of their own, whose words an ellipsis cuts. */
const cutNames = (view: Mounted): (string | null)[] =>
  all(view, ":is(thead th > button > span, .np-views-opens-name)")
    .filter((name) => name.scrollWidth > name.clientWidth || name.scrollHeight > name.clientHeight + 1)
    .map((name) => name.textContent);

test("test_ver103_aa_the_arrows_and_enter_on_a_columns_edge_set_its_width", async () => {
  // Set by a drag alone, a width is out of a keyboard's reach (WCAG 2.2 2.1.1, 2.5.7).
  const view = await table("table");
  const before = widths(view);
  one(view, `thead th[data-column='${MEANING}'] button`).focus();
  await userEvent.keyboard("{Tab}");
  expect(document.activeElement).toBe(grip(view, MEANING));
  await expect.element(grip(view, MEANING)).toHaveAccessibleName("Width of Meaning");
  await userEvent.keyboard("{ArrowLeft}{ArrowLeft}{ArrowRight}");
  const stepped = widths(view);
  // A chord is the browser's or the workbench's, as Command and Left, and sets no width.
  await userEvent.keyboard("{Control>}{ArrowLeft}{/Control}");
  expect(widths(view)).toEqual(stepped);
  expect(grip(view, MEANING).getAttribute("aria-valuenow")).toBe(String(Math.round(stepped[MEANING])));
  near([stepped[MEANING]], [before[MEANING] - STEP_PX]);
  await userEvent.keyboard("{Enter}");
  near(widths(view), before);
  await userEvent.keyboard("{Enter}");
  expect(cut(view, MEANING)).toBe(0);
  await userEvent.keyboard("{Enter}");
  near(widths(view), before);
  // The column keeps its own name, without its edge's.
  expect(await commands.named("columnheader", "Meaning")).toBe(1);
});

test("test_ver103_aa_a_double_click_shows_a_columns_longest_text_and_a_box_is_never_cut", async () => {
  const view = await table("table");
  const before = widths(view);
  await dragEdge(view, ORDER, -before[ORDER]);
  await wide(view, before, [ORDER]);
  await dragEdge(view, MEANING, 60 - before[MEANING]);
  await expect.poll(() => cut(view, MEANING)).toBeGreaterThan(0);
  await press(() => grip(view, MEANING), "double");
  await wide(view, before, [MEANING]);
  await press(() => grip(view, MEANING), "double");
  await expect.poll(() => cut(view, MEANING)).toBe(0);
});

test("test_ver103_aa_a_tab_through_the_heads_leaves_the_table_and_meets_none_twice", async () => {
  const view = await table("table");
  const more = one<HTMLButtonElement>(view, ".np-views-table-more");
  view.element.style.width = "200px";
  await eventually(() => more.hidden).toBe(false);
  // The last column's edge, focused, scrolls the table to its end: the button is gone at once, before a next Tab.
  const grips = all(view, "thead .np-views-grip");
  grips[grips.length - 1].focus();
  expect(more.hidden).toBe(true);
  expect(document.activeElement).toBe(grips[grips.length - 1]);
});

test("test_ver103_aa_a_command_shows_every_columns_text_whole_and_gives_the_widths_back", async () => {
  // An edge is under 24 px wide: this press does its work for a pointer that cannot hit it.
  const view = await table("table");
  const before = widths(view);
  const command = view.commands.get("views:whole-columns");
  expect(command?.menu).toBe("view");
  expect(command?.label).toContain("Show the table's texts whole");
  view.execute("views:whole-columns");
  await eventually(() => widths(view)).not.toEqual(before);
  await expect.poll(() => [0, 1, 2].map((column) => cut(view, column))).toEqual([0, 0, 0]);
  await expect.poll(() => cutNames(view)).toEqual([]);
  view.execute("views:whole-columns");
  await wide(view, before);
});

test("test_ver103_aa_a_name_beside_its_chevron_and_a_head_longer_than_its_cells_stand_whole", async () => {
  // Measured by its words alone, a name loses the room of its chevron, and a head its arrow's.
  const view = await table("opening");
  const before = widths(view);
  view.execute("views:whole-columns");
  await eventually(() => all(view, "table[data-sized]").length).toBe(1);
  await expect.poll(() => cutNames(view)).toEqual([]);
  view.execute("views:whole-columns");
  await wide(view, before);
});

test("test_ver103_aa_a_long_tables_column_is_as_wide_as_the_longest_text_out_of_the_page", async () => {
  // Measured on the rows drawn, the column cuts the longest once it is scrolled to.
  const longest = 900;
  sceneOf("long").rows[longest][0] = `Row ${longest}, whose name is the longest of all`;
  const view = await table("long");
  await press(() => grip(view, 0), "double");
  body(view).scrollTop = (body(view).scrollHeight * longest) / LONG_ROWS;
  const name = `tbody tr[data-key='n${longest}'] th`;
  await expect.poll(() => one(view, name).scrollWidth - one(view, name).clientWidth).toBeLessThanOrEqual(0);
});

test("test_ver103_aa_a_long_table_keeps_a_width_set_as_it_scrolls", async () => {
  // Measured again at each scroll, a column would follow the rows the window happens to hold.
  const view = await table("long");
  const before = widths(view);
  await dragEdge(view, 0, 80);
  await wide(view, [before[0] + 80, ...before.slice(1)]);
  const dragged = widths(view);
  body(view).focus();
  await userEvent.keyboard("{End}");
  await eventually(focused).toBe(`n${LONG_ROWS - 1}`);
  await wide(view, dragged);
});

test("test_ver126_m_a_table_with_no_row_leaves_its_reader_no_button_to_what_is_missing", async () => {
  const { title, columns, topics } = sceneOf("table");
  answers["gallery/table"] = { title, columns, topics, rows: [], notes: ["No run yet."], next: NEXT };
  await leadsOn(await table("table"), "No run yet.");
});
