# Code review wp8.30-2: the GUI tests made fast and steady, the amended plan's review

2026-12-17 · PR #899, head `74a2a7e` · scope: the in-flight amendment of the plan
[`docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md`](../plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md)
that folds the tests' reorganisation into WP8.30 (D9 to D14, items 13 to 23), its ruling record (RUL-8.30-3 to
RUL-8.30-8) and the Phase 8 plan's criterion 21, against the code, CI and records at that head · reviewer: the main
session of `/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh
`np-planner`, Fable 5.2 at high, the author's choice · status: completed. The plan's first review is
[`wp8.30.md`](wp8.30.md).

Checks run by the fixer: each finding read against the tree at `74a2a7e`. A survey of the knowledge base's
`[tested: …]` tags outside its log (584 tags; each path and `::` name resolved against `tests/`, each bare name
against every `def` and `class` under `tests/`); a search of the live records for `<sha>:tests/…` paths (24, all at
`3782c43`); a search of `tests/`, `.claude/scripts/`, `docs/scripts/`, `.github/` and `src/` for a reader of test
files without recursion; `.github/workflows/ci.yml`'s `changes`, `platforms` and `full-matrix` jobs and
`.github/scripts/prose-only.sh`; `np-ship/phase.md`'s step 3. No tests and no gate.

## Findings

All five are the review's, in its order; line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Item 18's script, line 417; D14 | The script maps every moved path in the live records, and six knowledge notes cite a test file as it stood at `3782c43` (`resource: git:3782c43:tests/tier2/…` and `git show 3782c43:…` footnotes). 18 of those 19 paths name files that still stand, so the script would rewrite them to paths that commit never held. Confirmed | Fixed: the script leaves a path that follows `<sha>:` and the `title:` of its source, and items 17 and 18 hold the live records' 24 `<sha>:tests/…` paths equal before and after (item 18's done-criterion). Grounded in D14 |
| 2 | Important | D13's grounding, line 237; item 18 | `tests/tier1/test_number_stability_file.py:_asserted_walks` lists `(TESTS / "tier2").glob("test_*.py")`, without recursion. With Tier 2 in folders it reads no file, and VER-62's `test_ver62_every_golden_walk_is_asserted_by_exactly_one_test` fails. Confirmed; the survey found no other such reader but `test_fixed_waits.py`, which the plan already changes | Fixed: item 18 changes the reader to `rglob` and names the file in its done-criterion; a verification row for VER-62's check; grounded in D13 |
| 3 | Important | Item 18's VER-79 (d), line 419 | (d) as written asked every `[tested: …]` tag for an existing file, and 60 tags name no path (the review counted 71, taking the 12 paths inside backticks with them): 54 bare test names, one bare file name, four of the template's `<test>` and one `the same test`. Confirmed | Fixed, by planning each form, so that the author's guard, "no knowledge tag … names a missing test", stays whole (RUL-8.30-5): a tag naming a path is held to its file and its `::` name, backticks aside; a bare `test_…` name to a `def` under `tests/`; a bare `test_….py` to a file; a tag holding no `test_` name is not read. 53 of the 54 bare names are defined once; the one no file defines, in `knowledge/07-software-stack/the-continuum-suite-in-the-rebuilt-workbench.md`, is put right in item 18's commit. The floor of tags read is 550. Grounded in D14 |
| 4 | Important | The Phase 8 plan's criterion 21, line 408; D1, D10 | "Five consecutive runs of the head that merges" cannot be met: item 23's Outcome is a commit after its runs, `/np-ship`'s fixes follow it, and the rebase merge rewrites each SHA. Confirmed, with one correction: the review took a prose commit to skip its test legs, and `changes` reads a pull request's `code` over its whole diff, so each push to this one runs them | Fixed: criterion 21, D1, D10, item 23 and its verification row say one head, the package's last that changes more than prose (a file `.github/scripts/prose-only.sh` does not pass). Later prose and the rebase merge leave the five standing; a later change beyond prose, a review's fix at `/np-ship` among them, restarts the five at its head. The In brief's cost says so. RUL-8.30-3's "the layout that merges" stands |
| 5 | Important | Item 20, line 423 | A dispatch without `full` has the mode `main`, which RUL-8.30-7's chore narrows to ubuntu, and the branch is rebased onto `main`; were the chore merged first, item 20's run would hold no Windows or macOS leg. Confirmed | Fixed: item 20 reads the run's legs and, where it holds no `tier 1-2` leg on Windows and macOS, dispatches again with `-f full=true` and reads the three `full tier 1-2 (<os>, py3.14)` legs; its done-criterion names both. The plain dispatch stays first, since `full` runs nine legs with the `nightly` walks and the `slow` tests, under a 240 min bound. Grounded in D10 |

The fixes are one commit; this report is part of it. Open: none.

## Checked and found true

- **The rulings.** No fix changes a ruling. RUL-8.30-3's five steady runs still prove the layout that merges;
  RUL-8.30-5's guard covers every knowledge tag that names a test; RUL-8.30-8's retry of macOS stands on either
  dispatch.
- **The chore of RUL-8.30-7.** `np-ship/phase.md`'s step 3 dispatches `ci.yml` with no inputs and reads the
  `platforms` legs, so the chore must leave a dispatch its three platforms for a phase's close to stand (AY4,
  RUL-P7.1-5). The prompt for that chore in the plan's hand-off note says so; the plan's item 20 holds either way.
- **Strings inside the test files.** 14 lines of test files name a test's path: eight a `citation` and two a
  `model_file` written into a test's document, one a sample in `test_ledger.py`, and three comments. They are outside
  D14's live records, nothing reads them as paths, and the plan leaves them to the files' own changes.
- **The caps.** Waived for this plan alone (RUL-8.30-3). After the fixes the plan holds 7,887 words outside its
  Outcomes, 2,616 of them in its Grounding and 2,215 in its Implementation details, against 7,049 before; its In
  brief holds 275.
