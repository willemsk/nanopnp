# WP8.29 hand-off, checkpoint of item 4

- **Step:** Implement, part 1 of the stack (items 1 to 9). Items 1 to 4 are done.
- **Done:** `53b40f1` feat: a sweep's axis makes its values by a recipe (item 1); `7843ca1` feat: a seeded random
  sample as an axis of a sweep (item 2); `086c2c8` feat: a sweep's points from a CSV, linked or imported (item 3).
- **Measured:** `tests/tier1/sweep`, `tests/tier1/gui/test_gui_study_side.py`, `test_killed_workers.py`,
  `test_project_sweep_points.py` and the static checks: 239 passed and 2 failed in 80 s on many workers. The 2 were
  VER-88's, over the new refusals, and were fixed by rewording; after that `test_sweep_generate.py`,
  `test_sweep_cli.py` and the static checks gave 87 passed, and `test_gui_study_side.py` 62.
- **Decided:**
  - The recorded `ranges` of a sample are a list of `{path, min, max, scale}` in the file's order, because the
    canonical JSON sorts a mapping's keys (the plan's grounding and §5.3.4 say so).
  - The refusals of `sweep/generate.py` are whole sentences raised as `RuledValueError`, and the axis puts its name
    before them. VER-88 refuses a bare `ValueError`, a message that starts with a lower-case word and the word
    *would*; its test is `tests/tier1/validation/test_error_base.py`, which takes about 80 s alone.
  - The warning of a sampled axis counts every member that climbs the ladder: the product of the lengths of all the
    axes no warm start crosses, and not the sample's own count alone.
  - `SweepDocument.written()` gives a whole sweep file as a mapping, and `Axis.check_read()` is the refusal that
    `build_plan` and `imported` share. Neither is in the plan's *Implementation details*.
  - `nanopnp sweep import --out` in another folder names the base case again from there.
  - `gui/web/runs.py:_write_sweep` still dumps each axis itself. Items 10 and 11 move it to `Axis.written()` and to
    `read_linked=False`. Until then no write of the form meets a new form, since `sweep_rows` returns None for one.
- **Open:** Nothing.
- **Next:** Item 5, the time estimate, in a new `src/nanopnp/sweep/estimate.py`. Start with
  `uv run .claude/scripts/clause.py VER-123` (rows (f) and (g)) and with `StageRecord`, `held_record` and
  `write_record` in `src/nanopnp/io/runs.py`. The commit hook checks the tree before the command runs, so make an
  edit and its commit in two calls.
