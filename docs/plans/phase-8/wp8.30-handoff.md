# WP8.30 hand-off, plan draft

- **Step:** Plan, at `np-plan/wp.md`'s *Putting the decisions to the author*: the draft holds `### Decisions` (D1 to
  D8) and `### Grounding`; two decisions are the author's (D4's Q1, D6's Q2).
- **Done:** `23a9a1d docs: WP8.30 plan draft`.
- **Measured:** `states.boot` after imports on the 4-core host: `solved` 12.2 s, `charged-tube` 0.5 to 0.8 s,
  `uncharged` 0.3 s; `pore.py:build` 15.8 s; copying a 13 MB or 36 MB project about 0.01 s. CI's `tests (tier1)`
  pytest step 846 to 1,037 s and its Playwright step 23 to 30 s over five pull-request runs of 16 and 17 December.
  Words at the draft: 1,751 in all, 937 in `### Grounding`, 678 in `### Decisions`.
- **Decided:** Planned on Opus 5.5 at `xhigh`, the author's choice. Lanes: the author chose "Lanes where they pay";
  D8 finds serial. The draft's outline of items, for the completion helper: 1, CI's durations and the summary
  line, alone on the first head (D1, D6); 2, the before measure (main, `WAIT`); 3, `tests/tier1/conftest.py`'s
  `browser` and `servers`, `gui_server.until`, the reset and the shared fixture projects, every `gui_*.py` helper
  converted (D2 to D4); 4, `test_gui_frame.py` split into four over `gui_frame.py` and converted; 5, the suites'
  files; 6, the views' files; 7, the server and process files and `process_alive` (D7); 8, TID251, the guard test,
  `tests.md`, worksteal and the cache (D5, D6); 9, the dispatched platforms' run; 10, records (changelog
  fragment, the two `knowledge/07-software-stack/` notes this touches); 11, the five steady runs and the after
  measure. Lanes' estimates in D8 assume this outline.
- **Open:** The questions handed back:
  - "Some workbench tests check that an action sends nothing, for example that Cancel saves nothing. Today they wait
    half a second and then look; the new rule forbids fixed waits, so each test must know when the page has
    finished sending. Should the page's test hook, which the tests and the measuring scripts already read, say how
    many requests are still in flight?"
  - "You ruled that CI caches the browser download. Playwright's own guide advises against it: restoring the cache
    takes about as long as downloading, and the system packages install on every run anyway. The whole step takes
    23 to 30 s of a 15 to 17 minute job today. What should WP8.30 do?"
- **Next:** Read the plan draft, then `.claude/skills/np-plan/rulings.md` and `write.md`. Record both answers as
  RUL-8.30-1 and RUL-8.30-2 in a new `specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md` with its
  `.holds.yaml` (`uv run .claude/scripts/decisions.py --check`). For Q1 "Add the count": D4 names
  `web/src/main.tsx`'s `nanopnp.state()` gaining `pending` (requests in flight through
  `platform/server.ts:server`, plus one while `save`'s timer is armed) and the Execution brief's scope adds those
  two files. For Q2 "Try it": the cache keys `~/.cache/ms-playwright` on Playwright's locked version
  (`actions/cache@v6`), runs `playwright install-deps chromium` on a hit, and stays only if the step's median is at
  least 5 s below the before median. Otherwise: "Tests alone" makes D4's check wait for the action's end and one
  read the page sends and awaits; "Cache it as ruled" keeps the cache unmeasured; "Drop it" removes it from D6 and
  amends the Phase 8 plan's WP8.30 entry, its old text quoted in `phase-8-record.md` (`rulings.md`). Then write the status line, In brief, the rest of the Execution brief,
  Implementation details, Work items, Verification, Out of scope and Open questions, trimming `### Decisions`
  (D2 above all) so the words outside Grounding and Implementation details stay within 1,650. Update
  `docs/plans/phase-8/current.md`, run `self-check.md`, and commit `docs: WP8.30 implementation plan`.
