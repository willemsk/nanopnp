# WP7.03 hand-off

**Step.** Implement: items 1 and 2 done and ticked; item 3, the workbench's readers, handed to a `general-purpose`
worker on Sonnet at high effort, as the plan's Executor says.

**Done.**

- `b4e2ae8` `feat: the typed run record, its one reader and writer (WP7.03 item 1)`.
- `c68f132` `feat: the library reads the run record through its one reader (WP7.03 item 2)`.
- `docs: WP7.03 hand-off, item 3 to a worker`: this note.
- `fix: inspect reads a run directory again (WP7.03 item 2)`: item 2's switch to `run.json` had taken the
  `for` loop's `else` in `cli/running.py:_inspect`, so every run directory was refused; the push gate's ten
  errors in `tests/tier2/test_examples_01_quickstart.py`.

**Measured.**

- The commit hook's Tier 1 on item 2's tree: 1,742 passed, 142 skipped (no browser), 161 s.

**Decided.**

- `StageRecord` is built with its aliases, `StageRecord(stage=..., schema=...)`: mypy reads the Pydantic aliases
  as the constructor's names, and the project runs no Pydantic plugin. Its schema is read as `.schema_`.
- `RunRecord.quantities` and `.field_norms` are `dict[str, JsonValue]`, so a tuple a stage wrote reads back as the
  list the file holds and a record read back equals the one written.
- `validation/runs.py:_upstream` takes the record's `artefacts` mapping, not the record, so its test builds
  `ArtefactRef`s.
- `Project.run_state` lets the reader's `RunRecordError` pass; `_comparison_problems` keeps its sentence for a
  missing file and gives the reader's for a refused one.
- `inspect` of a run directory whose record this version refuses switches its target to `run.json` and lists it
  key by key; `is_run` asks `held_record(target.parent) is not None`.
- The FR-32 test's entry only the old record names is the quickstart's `case` artefact, put in the project's store
  by a `Session(store, write=False)` walk to `case`.

**Open.** None.

**Next.** When the worker's commit for item 3 is landed: read its diff (`git show <sha>`), run
`uv run pytest tests/tier1/test_gui_render.py tests/tier1/test_gui_screens.py tests/tier1/test_study_runs.py
tests/tier1/test_analysis.py tests/tier1/test_meso_charge.py`, tick item 3 in
[`wp7.03-the-run-record-and-the-quantity-catalogue.md`](wp7.03-the-run-record-and-the-quantity-catalogue.md),
then start item 4, `validation/modularity.py:record_uses` and VER-89 (c) in `tests/tier1/test_run_record.py`.
