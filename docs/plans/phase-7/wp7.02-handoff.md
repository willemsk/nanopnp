# WP7.02 hand-off

**Step.** Implement, item 6 (the parents dropped): main's part and groups 1 (`io`), 2 (`pipeline`, `api`) and 3
(`structure` to `plot`) committed; the fourth of eight catch-reading `WORKER`s (group `mesh` to `solve`) is handed
back.

**Done.**

- `082655a` feat: the refused-model tuples and Meso's charge walk catch the base (WP7.02 item 6).
- `44a3366` refactor: the io group's catches name the own classes (WP7.02 item 6). 4 catches changed, 37 left;
  step 6 found no miss in io.
- `d078d5b` refactor: the pipeline and api group's catches name the own classes (WP7.02 item 6). 9 catches
  changed (its body's table). Its step 6, rerun after a restart lost the worker: no miss.
- `b769d8a` refactor: the structure, density, symmetry, geometry and plot group's catches name the own classes
  (WP7.02 item 6). 2 catches changed, 15 left; step 6 found no miss in the group.

**Measured.**

- Catches of a built-in class in `src/`: about 220 (gui 96, io 32, api 13, the rest under 10 each); `pytest.raises`
  of one in `tests/`: 127 in 47 files.
- After the drop, failures for the groups that own them:
  - `charge/protonation.py:836` `_table_radius` catches `KeyError` round `radius_A`, which raises
    `UnknownNameError` (group 5); it fails 8 tests of `test_project.py`, `test_case_fields.py`,
    `test_study_runs.py` and `test_artefact_hashing.py`, and errors 1.
  - `cli/building.py:78` `_mesh` catches `(OSError, ValueError, KeyError)` round `read_idealised_region` (group 7;
    `test_cli.py::test_ver32_a_geometry_file_plots_and_a_structures_region_is_not_meshed`).
  - Group 8: `test_variables.py:149` `pytest.raises(KeyError)` round `field_unit`; `test_switches.py:117`
    `pytest.raises(ValueError)` round `CoupledModel(...)` (`InvalidValueError`); `test_run.py:358` and `:486`
    `pytest.raises(KeyError)` (`UnknownStageError`, `UnknownNameError`); `test_stages.py:182`
    `issubclass(Cancelled, RuntimeError)` and `:228` `pytest.raises(ValueError)` round `register_stage`
    (`InvalidValueError`); the `pytest.raises(ValueError)` of `test_structure_axis.py`'s zero-axis test and
    `test_region.py::test_ver52_the_record_round_trips_and_rebuilds` (`InvalidValueError`).
  - `_table_radius` (group 5) also fails 6 tests of `test_density.py` and `test_protonation.py`.

**Decided.**

- The order is turned round: the workers narrow the catches **first**, on the tree with the parents, so each of
  their commits passes the commit hook's Tier 1; the drop comes last. A narrowed catch holds before and after the
  drop. The final step's Outcome records this.
- The drop is kept, untracked, in `.git/wp7.02/`: `drop-parents.patch` (`core/errors.py`'s four general classes,
  two docstrings that named the parent, in `io/case_paths.py` and `post/outputs.py`, and `test_error_base.py`, whose
  two class tests merge into `test_ver88_every_class_of_the_package_is_on_the_base_alone_with_an_exit_code`, xfail
  and filter gone) and `drop_parents.py` (the 67 other class statements, read off `class_findings()`). Apply the
  patch first, then run the script. If they are gone: the patch's content is this bullet; the script drops `,
  <Builtin>` from each `class X(NanopnpError, <Builtin>):` line `class_findings()` names.
- `cli/__init__.py` `main` reads `classify` alone and needs no change.
- The worker prompt is `.git/wp7.02/worker-item6.md`, with `{GROUP}` and `{GROUP_SHORT}` filled; it now says to run
  pytest from the repository root and never the whole of `tests/tier1` (it outlasts a shell call). Each worker
  verifies its group with the drop applied on a clean tree, then restores it.
- A worker lost mid-step-6 leaves the drop in the tree: compare `git diff` with a fresh drop's, restore, rerun.

**Open.** None.

**Next.** Groups in order, each its own `WORKER` hand-back (`agent: general-purpose`, `model: sonnet`), the prompt
the template filled: (1) `io` — done; (2) `pipeline` and `api` — done; (3) `structure`, `density`, `symmetry`,
`geometry`, `plot` and `src/nanopnp/__init__.py` — done; (4) `mesh`, `numerics`, `physics`, `solve` — handed back now;
(5) `charge`, `materials`, `post`; (6) `validation`, `sweep`, `core`; (7) `gui` and `cli`; (8) `tests/`. A fresh
helper given a worker's reply: check its commit exists (`git log --oneline -3`), run `git status --short` (empty),
read the reply's failures outside the group, rewrite this note's Step, Done and Next for the next group, commit it
as `docs: WP7.02 hand-off, item 6 group <k>`, and hand back the next group's `WORKER` with `land: yes`. After group
8: apply the drop (patch, then script), run `uv run python -c "from nanopnp.validation.errors import
class_findings; print(list(class_findings()))"` (expect `[]`), fix what fails, commit as `refactor: the built-in
parents dropped (WP7.02 item 6)` under the hook (Tier 1), add item 6's Outcome (the order turned round) and tick it
in its own commit, then go to item 7.
