# WP8.30 hand-off, plan draft of the reorganisation

- **Step:** Plan, an in-flight amendment after item 12 (items 13 to 17 unticked). The draft is written: D9 to D14
  and their grounding in the plan, and corrections to `docs/plans/sessions/test-reorganisation.md`. The ruling
  round is open: three questions handed back.
- **Done:** `6740ffc docs: WP8.30 plan draft, the tests reorganised`.
- **Measured:** PR run 50124241966 on `9f827df`: `tests (tier1)` 1,359 s on 2 workers (item 2's median 931 s, also
  2 workers), `tests (tier2)` 341 s. 282 browser tests in 17 files; 109
  live records; 524 knowledge `[tested: …]` references in 67 notes, all resolving.
- **Decided:**
  - Settled by the author's choice of 17 December, to be recorded as rulings (RUL-8.30-3 onward, "Ruled 17 December
    2026 (the discussion recorded in `docs/plans/sessions/test-reorganisation.md`); recorded at WP8.30's build"): the
    browser suite outside the tiers in CI legs of its own, the push gate running none (D11); subsystem folders for
    Tiers 1 and 2 (D13); pytest-playwright under the server pool (D12).
  - Decided by the draft, not to be asked: D10's order (item 14 before the move, the five steady runs after it,
    on the final head); two browser legs; packages over `importlib` mode; no `.git-blame-ignore-revs`; the guard
    over knowledge tags and specification paths alone (five live records cite missing files on purpose).
  - Item 14 does not depend on the answers: the main session may run its three whole reruns of run 50124241966
    now, starting after the land's own PR run ends and landing nothing until they end (`ci.yml:concurrency`
    cancels a rerun on a push).
  - The platforms question, if not "keep", is a chore (`/np-chore`), not WP8.30.
- **Open:**
  1. "You asked for the tests' reorganisation to go inside the package that makes the workbench's tests fast and
     steady (WP8.30). … How should the reorganisation go in?" (One package, over its limit; two packages.)
  2. "Separately from this package, you asked whether Windows and macOS testing should pause until the version-1
     package devoted to compatibility. … What should happen to Windows and macOS testing? The change would be a
     separate small chore, not part of this package." (Nightly only, close kept; pause both until version 1; keep
     today's setup.)
  3. "This package fixes how the workbench tells a finished process from a running one on macOS, … What should this
     package do?" (Move on, retry at the end; drop the macOS check; wait for macOS.)
- **Next:** The completion helper, on the answers, first adds RUL-8.30-3 onward to
  `specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md` and its `.holds.yaml` (`rulings.md`), with
  RUL-7.08-4's wording for a waiver if answer 1 keeps one package. On one package: write items in this order,
  keeping 13 and 14's numbers: 13 as answer 3 says, 14 as planned, 15 D12, 16 checkpoint, 17 D11 with the packages
  of D13, 18 D13's folders and D14, 19 checkpoint, 20 a dispatched run of the moved tree, 21 the records (old 15),
  22 checkpoint, 23 the steady runs (old 17), each test leg's median and the slowest against 931 s. Then the
  Implementation details, Verification, Out of scope (a split of a browser leg, `-n logical`) and the In brief;
  the Phase 8 plan's status, WP8.30 entry, criterion 21 and its verification row, with the old text quoted in
  `docs/plans/phase-8/phase-8-record.md`; `docs/plans/phase-8/current.md`; the self-check; then hand back `DONE`
  for the plan's review (RUL-p855-1). Lanes (the author's answer: where they pay) are judged on the new items. On two
  packages: follow `np-plan/amend.md` to add WP8.31 after WP8.30, and D9 to D14 move to its plan. For answer 2,
  hand the main session a chore's prompt in the `DONE` body.
