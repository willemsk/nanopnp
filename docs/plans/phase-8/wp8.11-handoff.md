# WP8.11 hand-off, ship (REV items reviewed)

**Step:** Ship, after the review; REV-8.11-1 to REV-8.11-3 are pulled in (BF5, BF8) and fixed by `np-builder`. The diff of the three fix commits awaits `np-reviewer` at medium effort. PR #850, not merged.

**Done:**

- `28943cb8` fix: follow a study's newest run that reached its quantities (REV-8.11-1)
- `387a6717` fix: name a results entry whose study the project does not hold (REV-8.11-2)
- `6e89e3ce` docs: plans amend a clause in the item that builds its behaviour (REV-8.11-3)
- The review's dispositions for findings 4, 6 and 14 and the position page `docs/plans/phase-8/current.md` now say the items are fixed.

**Measured:** `tests/tier1/test_project_results.py` 8 passed; `-m records` 3 passed; `just docs` exit 0. `tests/tier1/test_project.py::test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record` is flaky at 7425258c too (relative drift 1.46e-5 without `OMP_NUM_THREADS=1`; passes with it, which the gate and CI set).

**Decided:** The flaky test is not caused by this diff and is left alone.

**Open:** None.

**Next:** Hand back `REVIEW` was served; on the reviewer's reply, land (`land: yes`), then record the review pass under the PR's **Verification** (reviewed base 7425258c, head the reviewer's), delete this note, and hand back `WAIT` on PR #850's checks (§5).
