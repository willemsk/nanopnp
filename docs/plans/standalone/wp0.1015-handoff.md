# WP0.1015 hand-off

- **Step:** Implement. Items 1 to 13 are done; part 2 of the stack is closed and waits for its land and pull request.
- **Done:**
  - `bebd9d8` test: the 700 px frame's width is read once its views have laid out again (item 13)
  - `49eb377` ci: only the component tests of at most 3 s run before a push (item 13)
  - This note's commit ticks item 13.
- **Measured**, on the 4-core session host with nothing else running:
  - The component suite with `--tags-filter='!ci'`: 146 passed, 34 left out, 41 s, `just`'s own start in it.
  - All 180, twice before the tags: the tests' own times sum to 364 s and 373 s. The first run had one failure,
    `ver102_q_at_700…`, fixed by `bebd9d8`; the second had none.
  - Recorded answers, laid out by D11: 3.57 MB by `du -sb`, of 8 MB allowed; their JSON is 50,891 lines.
  - Criterion 1's command with `B=5be778d` prints nothing. `tests/gui/` holds 193 test functions, 331 at part 1's head.
- **Decided:**
  - The author's answer is `RUL-0.1015-4`. A test is tagged where it took over 3 s in either of the two runs.
  - The stage's 120 s is a line the gate prints, never a failure.
  - The gate has no self-tests in the tree, so none was changed.
- **Open:** None.
- **Next:** The main session lands this commit, opens part 2's pull request from `np-pr-title`, `np-pr.md` and
  `np-pr-base`, links it to 1027, and branches part 3, `claude/awesome-galileo-kxtn5l-part3`, from the landed head. The
  next helper, on part 3:
  1. Updates the chain in both descriptions: part 2's number in 1027's, and in part 2's own first line (`stack.md`,
     *The description*). It ticks the gate's line in part 2's **Verification** from the land's log, and adds the
     component stage's time there to its **Measured**.
  2. Starts at *The fan-out* in `.claude/workflow/lanes.md` for items 14 to 16 (lane A) and 17 to 20 (lane B), with
     part 3's `HEAD` as the base, and hands back `LANES`. Each lane's prompt adds:
     - Run browser tests with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`, since Playwright's own build
       is absent here; `just web-test` finds that browser itself. Run `uv run just web` once before a browser or a
       Tier 1 GUI test.
     - Tag each of its component tests that takes over 3 s `ci` (step 6 of *Each moved test*; `.claude/rules/tests.md`,
       *Tag a slow component test*). The join checks the tags by a run of them all.
     - `web/tests/frame/frame.ts` and `web/tests/views/helpers.ts` hold shared helpers, which a lane only reads. A write
       whose answer names its topics returns a `Blob` of the whole JSON body, as `frame/robust.test.ts` does.
     - Record only its own folders with `just web-answers <suite>/<state>`, never `all`.
     - Read a layout's measure with `eventually`, not once: the views' dock keeps its old size until its
       `ResizeObserver` has fired.
