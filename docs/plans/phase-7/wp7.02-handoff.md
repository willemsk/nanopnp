# WP7.02 hand-off

**Step.** Implement: items 2 to 5 done; the compaction checkpoint is handed back. Item 6, the parents dropped, is next.

**Done.**

- `b87231b` feat: the gui and cli groups' refusals classified (WP7.02 item 2).
- `bc41a83` feat: a missing Matplotlib refused as a missing extra (WP7.02 item 2).
- `4357c66` test: the error base's guard on the package and on a synthetic one (WP7.02 item 3).
- `bea39bb` feat: the refusal readers read the error's fields (WP7.02 item 4).
- `3c2ca98`, `5e2f362`, `b0f8bc6`, `4916c45` docs: tick WP7.02 items 2, 3, 4 and 5.

**Measured.**

- `raise_findings()`: 0 violations and 0 stale rows (121 before `b87231b`). `BUILTIN_RAISES`: 42 rows.
- `case_path_findings([f.path for f in case_fields()])`: none. `class_findings()`: only "descends from the built-in
  X" findings, 71, which item 6 removes.
- `tests/tier1/test_error_base.py`: 6 passed, 1 xfailed. `test_gui_screens.py`: 149 passed (43 + 106) with the
  browser. This environment lacked `chromium_headless_shell-1255` (142 screen tests skipped), so this step installed it
  with `uv run playwright install chromium-headless-shell`.

**Decided.**

- Item 2's points: `_matplotlib_maps` raises `MissingExtraError(name=...)`, not `InvalidValueError`. The four
  `ComputedValueError` readings (`gui/charge.py` build, `gui/web/plane.py` `_picture` and `read`, `states.py` boot's
  fixture, the 13 self-test raises) stand, and so do its `file` and `case_paths` choices. `b87231b`'s loose opening
  sentence stays.
- Item 3: `test_ver88_no_class_of_the_package_descends_from_a_built_in_class` is `xfail(strict=True)`. Item 6
  removes the marker, and `test_ver88_every_class_of_the_package_resolves_its_exit_code` drops its `"built-in"
  not in f.what` filter. `raise_findings` and `case_path_findings` now return their findings in source order.
- Item 4: `Failed(refusal: Refusal)` keeps the properties `exit_code`, `error` and `message` (`str(refusal)`).
  `gui/solver.py` `failed(kind, message, exit_code)` builds the events that no exception carries.
  `BuiltModel.owns(path)` is `owner_of(path) == kind`, and a study and Meso own every path.
  `PhysicsModel.refused_path` takes its own paths first and `physics.model` last, then any other path. The physics
  case's refusal has file `In study S` (a real file is kept after it; a `<label>` is dropped).
  `gui/web/builds.py` `relative()` strips the project root. The solid refusals in `mesh/ingest.py` and
  `pipeline/checks.py` now pass `physics.solid_permittivities.<solid>` (helper `permittivity_paths`). The card
  takes `str | Refusal` and strips a leading `<case path>: ` it carries. The pane signature serialises a `Refusal`
  with `json.dumps(..., default=repr)`.
- `/np-gui render` did not run for item 4; the screen tests drove every refused state. The review reads it.
- REV-242 keeps `status: accepted` (its other points are Phase 8's). The ship's record pass notes the fourth point
  as delivered.

**Open.** None.

**Next.** Item 6 (main, then `general-purpose` on Sonnet at high effort, one group each). In `src/nanopnp/core/errors.py`
and every class statement that `class_findings()` lists, drop the built-in parent in one edit. Then hand back
`WORKER`s for item 2's seven groups, each reading its `except`, `isinstance` and `contextlib.suppress` of a built-in
class by D2's rule, and one for the `pytest.raises` in `tests/`. Main changes `REFUSED` in `gui/web/builds.py`,
`_REFUSED` in `api/project.py`, `_charge_map` in `gui/web/states.py` and `main` in `cli/__init__.py`, narrows the
four widened tests (Decided in `f14ff51`'s note: `test_extensions.py`, `test_stages.py`, `test_case.py`,
`test_forces.py`) and `test_gui_charge.py`'s `(IndexError, InvalidValueError)`, and removes item 3's xfail and filter
in `tests/tier1/test_error_base.py`.
