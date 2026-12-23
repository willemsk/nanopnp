# WP0.1015 hand-off

- **Step:** Implement. Items 1 to 5 are done; part 1 of the stack is closed and waits for its land and pull request.
- **Done:**
  - `7b56f3a` test: record the workbench's answers for component tests (item 1)
  - `ca6e1ea` test: component tests in Vitest's browser mode, the table's 24 moved (item 2)
  - `8ba2a92` test: the whole page over recorded answers, the served form's 5 tests moved (item 3)
  - `77905fe` ci: the component tests run on each ready pull request and before a push (item 4)
  - This note's commit ticks item 5.
- **Measured** (4-core host, headless Chromium 1243 under Playwright 1.65.2):
  - The component suite: 29 tests in 2 files, 6 to 7 s, in order and shuffled.
  - The table: 24 tests in 3.7 s. The form: 5 tests, 0.4 to 1.5 s each with `fresh()`, which takes 0.1 to 0.6 s.
  - First draws over `gallery/solved`: map 0.3 s, plot 1.3 s, equations 0.1 s, molecule 2.9 s, revolved 0.1 s.
  - `test_gui_answers.py`: 13 tests, 26 s, of which `solved` is most.
  - Recorded answers: 1.72 MB of the 8 MB allowed.
  - Criterion 1's command with `B=5be778d` prints nothing.
- **Decided:**
  - `ver103_aa_a_columns_edge_dragged…` stays in the browser suite, because it claims what a reload gives back.
  - `web/tests/browser.d.ts` does not exist: TypeScript drops it beside `browser.ts`, which types the commands.
  - An index's order is the order its reads are asked in, because the gallery's outline changes its marks.
- **Open:** None.
- **Next:** The main session lands this commit, opens part 1's pull request from `np-pr-title`, `np-pr.md` and
  `np-pr-base`, and branches part 2, `<branch>-part2`, from the landed head. Then, on part 2, the next helper starts at
  *The fan-out* in `.claude/workflow/lanes.md` for items 6 to 8 (lane A) and 9 to 11 (lane B), with part 2's `HEAD` as
  the base, and hands back `LANES`. Each lane's prompt adds: run browser tests with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`, since Playwright's own build is absent here; `just
  web-test` finds that browser itself. Run `uv run just web` once before a browser or a Tier 1 GUI test.
