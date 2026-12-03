# WP7.07 hand-off

## Step

Implement, second helper (Opus 5.5 at high): item 6 of [the plan](wp7.07-the-librarys-shape.md) is done and
ticked. Item 7's executor is a `general-purpose` agent on Sonnet at high effort, handed back as `WORKER`.
Items 7 to 9 remain.

## Done

- `46e0b2b` refactor: Project's six parts in the package api/project/ (WP7.07 item 6).
- `96aabeb` docs: tick WP7.07 item 6.

## Measured

- Item 6's six test files (`test_project.py`, `test_models.py`, `test_study.py`, `test_store.py`,
  `test_public_api.py`, `test_layering.py`): 65 passed, 73 s on 4 workers; `mypy src/`: 237 files, no issue.
- `api/project/`: 2,496 lines in ten modules, `models.py` the largest at 585, against 1,931 in one module.

## Decided

- `ProjectFolder` (`folder.py`) holds `ProjectError`, the folder's state as public methods (`path`, `names`,
  `store`, `write`, `index`, `bodies`, `put_item`, `write_item`, `resolved`, `free_name`, `input_path`) and the
  shared private helpers (`_body`, `_text`, `_delete`, `_holds`, `_linked`, `_copied`, `_first_error`,
  `_json_object`), which the parts import. `inputs.path_for` calls `folder.input_path`, which import and export
  read too.
- `Problem` is in `problems.py`, `StudyValue` in `studies.py`, `RunState` in `runs.py`, `BUILD_UPTO`,
  `BUILD_LAYER`, `OWN_OUTLINE` and `own_outline` in `models.py`; the package's `__init__` re-exports them.
- `transfer.import_case(folder, inputs, case, …)` and `transfer.export(folder, runs, destination, …)`;
  `problems.changes`, `reset` and `problems` take the folder and `studies`.
- The old calls stay until item 7 as typed one-line methods at the end of `Project`, under the comment
  "the calls that moved to a part"; a `__getattr__` map was tried and refused by `mypy --strict`. Because
  `Project.runs` is now the part, `ProjectRuns.__call__` stands in for the old `project.runs(study)`; item 7
  deletes it with the one-line methods.
- `open_items` is gone in item 6, as nothing read it.
- `test_project.py`'s patch names `nanopnp.api.project.transfer.shutil.copytree` already.

## Open

None.

## Next

Hand item 7 to the worker whose prompt the hand-back carries. When it replies, the next helper reads *Item 7* of
`docs/plans/phase-7/wp7.07-the-librarys-shape.md`, runs `uv run pytest tests/tier1/test_project.py
tests/tier1/test_models.py tests/tier1/test_study.py tests/tier1/test_store.py tests/tier1/test_public_api.py
tests/tier1/test_layering.py tests/tier1/test_gui_screens.py tests/tier1/test_gui_settings.py
tests/tier1/test_meso_charge.py tests/tier1/test_analysis.py tests/tier1/test_physics_model.py -n 4 --dist
loadfile` and `uv run mypy src/`, checks with `grep -n "moved to a part\|__call__" src/nanopnp/api/project/`
that the stand-ins are gone, ticks item 7 in its own commit, then hands item 8 to its worker as `WORKER`.
