# WP7.08 hand-off

## Step

Implement, at the compaction checkpoint, item 8: items 5 to 7 are committed and ticked, and item 8 ticks itself in
this note's commit. No pull request is open for the package yet.

## Done

- `2f33bbe` feat: a charge form written in the case (WP7.08 item 5)
- `89f557d` docs: tick WP7.08 item 5
- `3b5995e` feat: a stage an installed package adds (WP7.08 item 6)
- `90cdaec` docs: tick WP7.08 item 6
- `8a92fc4` feat: a reproduction checks the extensions a run used (WP7.08 item 7)
- `6f594d6` docs: tick WP7.08 item 7

## Measured

- Items 5 to 7's named test files, run in the foreground: 224 passed (item 5's set with its neighbours, 39 s with
  `-n auto`), 89 passed (item 6's, 40 s), 34 passed (`test_extensions.py` with `test_reproduce_diagnostics.py`, 2 s).

## Decided

- `io/case.py` gains `FiniteNumber`; `PoreNumber` is that alias. `SuppliedCharge` is the type of `Inputs.charge`
  and of `ResolvedCase.charge`; `pipeline/case.py:_rebased` is generic over `SuppliedArtefact` so it keeps it.
- `io/variables.py:_kind` returns None for a tuple, so `origin_nm`, `spacing_nm` and `shape` are no numeric leaf.
- `CaseArtefact` deletes `inputs.charge.form` where None. `tests/tier1/test_charge_forms.py` holds the three
  example case hashes, recorded on the code before item 5 and unchanged after it.
- `tests/tier1/test_case_leaves.py`'s stage-leaf test moves the stage-7 key at each of the form's eight leaves.
- `tests/tier1/test_field_frame.py` builds a charge as a `SuppliedCharge`.
- `Session.register_stage`'s `_STAGE_NAME` and its four checks moved to `pipeline/extension.py:function_stage`.
  `pipeline/run.py` imports `walked` as `with_installed`, because `selected_stages` has a local `walked`;
  `sweep/forecast.py` calls `extension.walked`.
- An installed stage's number is one past the pipeline's highest plus the installed ones before it; a session's
  own come after both. `Session.stages` lists the installed ones between the two.
- `check_extensions` is in `api/reproduce.py`'s `__all__`; its differences join `check_environment`'s, so
  `Reproduction.environment` holds both.

## Open

None.

## Next

Start item 9, VER-94: read `tests/conftest.py` (`write_extension_distribution`, `FIXTURE_EXTENSION_SOURCE`) and
`tests/tier2/test_installed_package.py` (`_cli`, the VER-85 tests), then follow the plan's *Item 9, the fixture* and
rows 1 to 5 of *Verification* in `docs/plans/phase-7/wp7.08-the-entry-points.md`. Time one cone's run first
(`uv run pytest tests/tier2/test_installed_package.py -k <the outline cone's test>`); if the file takes over
4 minutes, commit and hand back `RUN` for it.
