# WP8.11 hand-off

**Step.** Plan, done: the plan is finished on the author's answer and self-checked; its pull request waits for
the author's merge. Fable 5.2 at high wrote the draft and, resumed, the finish. Lanes where they pay, by the
author: serial (D8).

**Done.**

- `70ed554d` docs: WP8.11 plan draft.
- `154511b5` docs: WP8.11 hand-off, plan draft.
- `94685a1e` docs: WP8.11 implementation plan ([the plan](wp8.11-the-results-file.md)).

**Measured.** In the plan's *Grounding*. The plan's words: 3,277 in all, 1,647 outside *Grounding* and
*Implementation details*, 904 in *Implementation details*, 254 in the In brief. `uv run just docs` took 12 s
and passed; the `records` tests passed, 3 of 3.

**Decided.** What no record holds beyond the plan and RUL-8.11-1:

- The author took the recommendation on D3: "When results first open (Recommended)".
- A comparison file its reader refuses stays an item of the project, listed by `Project.problems()` as today;
  `Project.results.problems()` does not repeat it.
- The file writes a definition with both `value` and `expression`, one of them null, as a plain dump gives it.
- `ProjectRuns.newest_first` keeps folder-name order between two records of one time; `StudyModel.records`
  reversed it. No test holds two records of one time.

**Open.** Nothing.

**Next.** After the author merges the plan's pull request, the build's first helper:

1. Read `docs/plans/phase-8/wp8.11-the-results-file.md`, then `.claude/rules/python.md` and
   `.claude/rules/tests.md`.
2. Start at item 1: `src/nanopnp/io/results.py`, with `tests/tier1/test_project_results.py`, parts (a) and (d)'s
   read.

```bash
uv run pytest tests/tier1/test_project_results.py tests/tier1/test_layering.py
```
