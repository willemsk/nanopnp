# Code review wp8.11-2: the pulled-in fixes of REV-8.11-1 to REV-8.11-3

2026-12-13 · PR #850, head `fcc6a05f` on base `7425258c` · scope: the fixes of [the first report](wp8.11.md)'s three
findings left to the author and pulled in (§8.2.56 BF5, BF8), `git diff 7425258c..fcc6a05f` (commits `28943cb8`,
`387a6717`, `6e89e3ce` and the hand-off `fcc6a05f`; the landed head `fa9ac68a` adds only `chore: log the measures`),
against the plan [`docs/plans/phase-8/wp8.11-the-results-file.md`](../plans/phase-8/wp8.11-the-results-file.md)'s D6,
§5.3.5, VER-109 (a), §8.2.58 BH1 and REV-8.11-1 to REV-8.11-3 · reviewer: `np-reviewer`, Opus 5.5 at low effort,
with no `/code-review` hunt as input · status: completed.

Checks run: `uv run pytest tests/tier1/test_project_results.py` (8 passed, with `OMP_NUM_THREADS=1`). No benchmark,
sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `changelog.d/wp8.11.md:6` | Axis 1 (`.claude/rules/user-docs.md`, *Verify against live code*). The fragment still said a run entry follows "its study's newest", which REV-8.11-1 narrows to the newest that reached its quantities, and did not say that `problems` now names a run entry whose study the project does not hold (REV-8.11-2). Confirmed | Fixed in this report's commit: the fragment says both, its paragraph rewrapped |

The fix commit is this report's. Open: none.

## Checked and found true

- **REV-8.11-1.** `_runs_of` returns the first of `ProjectRuns.newest_first(study)` for which `_quantified` holds,
  that is, whose held record lists the `qoi` stage, and `()` where none does. This is the filter of
  `StudyModel.runs` (`"qoi" in reached(d)`, `reached` reading the same `held_record(...).stages`). A pinned entry is
  unchanged. §5.3.5's `data` sentence, the VER-109 (a) row ("still to it after a later walk of its study stopped
  before its solve"), the `runs_of` docstring and the guide's bullet agree. The new test asserts its precondition
  (the stopped walk is `newest_first`'s first) before asserting the solved run, so it cannot pass for the wrong
  reason; before the fix it would return the stopped walk. A walk stopped after the solve but before `qoi` is passed
  over too, which "reached their quantities" states; the spec's "a walk stopped before its solve" is its example.
- **REV-8.11-2.** `problems` reads `names("study")` once and gives one problem, naming the study, for any `RunNode`
  whose study is not indexed, following or pinned, and `continue`s, so a pinned entry gets no second problem for its
  run. A study indexed and not run gives `newest_first == ()`, so no run and no problem. §5.3.5's amended sentence,
  the VER-109 (a) row, the docstring and the guide agree. The two tests check one problem at the lost entry naming
  the study, with a valid entry beside it, and none for a study imported and not run, whose `runs_of` is empty. A
  pinned entry naming no study is covered by the code's `isinstance` branch, not by a test; the clause's wording
  covers it and the branch is the same line.
- **REV-8.11-3.** The paragraph under *Work items* in `.claude/skills/np-plan/write.md` is complete British
  sentences with a bold label, as its neighbours, no telegraphic ellipsis or colon chain, and keeps its identifier
  (`.claude/rules/internal-docs.md`). It states the practice the recommendation asks for and leaves records items
  their changelog, guide and hand-off.
- **Each spec amendment rides with its behaviour.** `28943cb8` and `387a6717` each carry the code, §5.3.5, the
  VER-109 row, the guide, the test and the REV file; the practice REV-8.11-3 writes is kept by its own fixes.
- **Status.** Each REV file's `status: fixed` is accurate: the code, clause, row and tests of 1 and 2, and the
  skill's paragraph of 3, are at the head. The first report's dispositions and `docs/plans/phase-8/current.md` say
  so.
- **Not a finding.** The plan's D6 still reads "follows its study's newest"; the plan is done and not normative, and
  §5.3.5, which governs, is amended.
