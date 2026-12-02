# WP7.03 hand-off

**Step.** Implement: items 1 to 5 done and ticked; item 5, the compaction checkpoint, hands back `DONE`. Item 6,
`core/quantities.py`, is next.

**Done.**

- `77f61f6` `feat: the workbench reads the run record through its one reader (WP7.03 item 3)`, the worker's; its
  diff read, its five test files passed here (23 passed, 142 skipped).
- `117bd1c` `docs: tick WP7.03 item 3`.
- `704e8a6` `test: the run record's file name is opened by its one reader alone (WP7.03 item 4)`:
  `validation/modularity.py:record_uses`, `RecordUses`, `RECORD_USE_EXEMPT`, and VER-89 (c)'s two tests in
  `tests/tier1/test_run_record.py`.
- `e3723c0` `docs: tick WP7.03 item 4`, with its Outcome.
- `9a76c2f` `docs: tick WP7.03 item 5, the compaction checkpoint`.
- `docs: WP7.03 hand-off, checkpoint`: this note.

**Measured.**

- `tests/tier1/test_run_record.py`: 7 passed.
- `record_uses()` on `src/nanopnp`: no use, no stale row.

**Decided.**

- `record_uses` returns `RecordUses(uses, stale)`, the form of VER-88's `raise_findings`; `listed=` replaces the
  table in the synthetic test.
- A use inside an f-string passes where it is the `FormattedValue` itself or the right operand of `/` directly
  under one; a tuple counts as file names where each member is a string, a name or an attribute.
- `validation/modularity.py` imports nothing of the package: `test_layering.py::test_ver61_the_measurement_adds_no_edge_of_its_own`
  refuses an edge of the measurement's own, so the guard writes `"run.json"` and lists its own `<module>`.

**Open.** None.

**Next.** Start item 6: read the plan's *Implementation details* for item 6 and `uv run .claude/scripts/clause.py
VER-90`, write `src/nanopnp/core/quantities.py` and `tests/tier1/test_quantities.py`, and run
`uv run pytest tests/tier1/test_quantities.py`. The checkpoint's prompt, for the main session:

```text
/compact WP7.03, the run record and the quantity catalogue: items 1 to 5 are done and ticked. Next is item 6,
src/nanopnp/core/quantities.py (VER-90), then item 7 to a general-purpose worker on Sonnet at high effort, then
item 8. Opus 5.5 at high effort builds. Resume with /np-implement wp 7.03.
```
