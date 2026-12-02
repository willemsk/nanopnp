# WP7.02 hand-off

**Step.** Implement, item 6 (the parents dropped): main's part and groups 1 to 6 committed; the seventh of eight
catch-reading `WORKER`s (group `gui`, `cli`) is handed back.

**Done.**

- `082655a` feat: the refused-model tuples and Meso's charge walk catch the base (WP7.02 item 6).
- `44a3366`, `d078d5b`, `b769d8a`, `d603b54`, `8a72f95`, `f215eb4` refactor: groups 1 to 6's catches name the own
  classes (WP7.02 item 6). Each body holds its table; step 6 found no miss in any group.

**Measured.**

- Catches of a built-in class in `src/`: about 220 (gui 96, io 32, api 13, the rest under 10 each); `pytest.raises`
  of one in `tests/`: 127 in 47 files.
- After the drop, failures for the groups that own them:
  - Group 7: `cli/building.py:78` `_mesh` catches `(OSError, ValueError, KeyError)` round
    `read_idealised_region` (`test_cli.py::test_ver32_a_geometry_file_plots_and_a_structures_region_is_not_meshed`).
  - Group 8, a test naming the built-in where an own class is raised: `test_variables.py:149` (`KeyError`,
    `field_unit`); `test_switches.py:117` (`ValueError`, `CoupledModel`); `test_run.py:358`, `:486` (`KeyError`);
    `test_stages.py:182` `issubclass(Cancelled, RuntimeError)`, `:228` (`register_stage`) and
    `test_fr27_a_function_stage_is_keyed_by_its_code_and_its_inputs` (`api/session.py:273`); `test_structure_axis.py`
    zero-axis; `test_region.py::test_ver52_the_record_round_trips_and_rebuilds`; `test_continuation.py` 5
    (`test_num18_*` 3, `test_qr12_a_fixed_charge_domain_*`, `test_an_empty_ladder_is_refused`);
    `test_linear_solver.py` 7 (`test_num21_*`); `test_newton.py` 6 (`test_num16_incoherent_settings_are_rejected`
    5 params, `test_num17_increment_gates_without_an_increment_are_refused`); `test_mesh_adapter.py::
    test_if06_material_and_edge_selection_by_name` (`UnknownNameError`); `test_mesh_ingest.py::
    test_a_mesh_named_by_store_key_is_the_stored_artefact` (`MissingFileError`); from group 5's run, 26:
    `test_charge_stage.py` 1, `test_corrections.py` 2, `test_electrolyte.py` 5, `test_forces.py` 3,
    `test_model_interface.py` 4, `test_qoi.py` 9, `test_qoi_stage.py` 1, `test_validation_charge.py` 1 (it expects
    `ValueError` where `validation/charge.py:156` `compare_areal` raises `InvalidValueError`); from group 6's run:
    `test_apbs_maps.py` 2 (`test_val06_fit_grid_*`, `InvalidValueError` from `CubicGrid.nlev`; `test_val06_norms_*`,
    `ComputedValueError` from `norms`), `test_validation_identity.py::test_val03_run_identity_*`
    (`StructureInputError`), and Tier 2 `tests/tier2/test_mms.py::test_ver18_manufactured_coefficients_*`
    (`InvalidValueError` from `constant_coefficients`).

**Decided.**

- The order is turned round: the workers narrow the catches **first**, on the tree with the parents, so each of
  their commits passes the commit hook's Tier 1; the drop comes last. A narrowed catch holds before and after the
  drop. The final step's Outcome records this.
- Group 4 named `InvalidValueError, ComputedValueError` in `SolveStage._warm`, not `NanopnpError`, so the clause
  does not start catching the `RuntimeError`-derived classes it let through.
- Group 5 left `charge/protonation.py` `_protonate`'s `except (RuntimeError, ValueError)` round PDB2PQR: after the
  drop a `StoreError` from `store.put` is no longer mislabelled "PDB2PQR gave up".
- The drop is kept, untracked, in `.git/wp7.02/`: `drop-parents.patch` (`core/errors.py`'s four general classes,
  two docstrings that named the parent, in `io/case_paths.py` and `post/outputs.py`, and `test_error_base.py`, whose
  two class tests merge into `test_ver88_every_class_of_the_package_is_on_the_base_alone_with_an_exit_code`, xfail
  and filter gone) and `drop_parents.py` (drops `, <Builtin>` from each `class X(NanopnpError, <Builtin>):` line
  `class_findings()` names). Apply the patch first, then run the script.
- The worker prompt is `.git/wp7.02/worker-item6.md`, with `{GROUP}` and `{GROUP_SHORT}` filled. Each worker
  verifies its group with the drop applied on a clean tree, then restores it. A worker lost mid-step-6 leaves the
  drop in the tree: compare `git diff` with a fresh drop's, restore, rerun.

**Open.** None.

**Next.** Groups in order, each its own `WORKER` hand-back (`agent: general-purpose`, `model: sonnet`), the prompt
the template filled: (1) to (6) done; (7) `gui` and `cli` — handed back now; (8) `tests/`, its prompt given the
group 8 list above, Tier 2 `test_mms.py` among its step 6 files. A fresh helper given a worker's reply: check its commit
exists (`git log --oneline -3`), run `git status --short` (empty), fold the reply's failures outside the group into
Measured, rewrite Step, Done and Next, commit as `docs: WP7.02 hand-off, item 6 group <k>`, and hand back the next
group's `WORKER` with `land: yes`. After group 8: apply the drop (patch, then script), run
`uv run python -c "from nanopnp.validation.errors import class_findings; print(list(class_findings()))"` (expect
`[]`), fix what fails, commit as `refactor: the built-in parents dropped (WP7.02 item 6)` under the hook (Tier 1),
add item 6's Outcome (the order turned round) and tick it in its own commit, then go to item 7.
