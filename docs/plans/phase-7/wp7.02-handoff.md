# WP7.02 hand-off

**Step.** Implement, item 6 (the parents dropped): main's part and groups 1 to 7 committed; the last of eight
catch-reading `WORKER`s (group `tests/`) is handed back.

**Done.**

- `082655a` feat: the refused-model tuples and Meso's charge walk catch the base (WP7.02 item 6).
- `44a3366`, `d078d5b`, `b769d8a`, `d603b54`, `8a72f95`, `f215eb4`, `4216652` refactor: groups 1 to 7's catches name
  the own classes (WP7.02 item 6). Each body holds its table; step 6 found no miss in any group.

**Measured.**

- Catches of a built-in class in `src/`: about 220 (gui 96, io 32, api 13, the rest under 10 each); `pytest.raises`
  of one in `tests/`: 127 in 47 files. Group 7: 67 `except` and 1 `isinstance` changed, 31 left.
- After the drop, failures left for group 8, a test naming the built-in where an own class is raised:
  `test_variables.py:149` (`KeyError`, `field_unit`); `test_switches.py:117` (`ValueError`, `CoupledModel`);
  `test_run.py:358`, `:486` (`KeyError`); `test_stages.py:182` `issubclass(Cancelled, RuntimeError)`, `:228`
  (`register_stage`) and `test_fr27_a_function_stage_is_keyed_by_its_code_and_its_inputs` (`api/session.py:273`);
  `test_structure_axis.py` zero-axis; `test_region.py::test_ver52_the_record_round_trips_and_rebuilds`;
  `test_continuation.py` 5 (`test_num18_*` 3, `test_qr12_a_fixed_charge_domain_*`, `test_an_empty_ladder_is_refused`);
  `test_linear_solver.py` 7 (`test_num21_*`); `test_newton.py` 6 (`test_num16_incoherent_settings_are_rejected` 5
  params, `test_num17_increment_gates_without_an_increment_are_refused`); `test_mesh_adapter.py::
  test_if06_material_and_edge_selection_by_name` (`UnknownNameError`); `test_mesh_ingest.py::
  test_a_mesh_named_by_store_key_is_the_stored_artefact` (`MissingFileError`); `test_charge_stage.py` 1,
  `test_corrections.py` 2, `test_electrolyte.py` 5, `test_forces.py` 3, `test_qoi.py` 9, `test_qoi_stage.py` 1;
  `test_model_interface.py` 4 (`test_ver56_a_model_whose_list_is_not_its_declaration_is_refused`,
  `test_ver56_a_term_left_out_of_the_list_is_not_assembled_whatever_its_switch`,
  `test_fr19_poisson_boltzmann_refuses_a_salt_that_is_not_symmetric_monovalent`,
  `test_fr19_the_ladder_initialisers_state_their_own_debye_length_for_any_salt`, an `InvalidValueError` escaping
  `pytest.raises(ValueError)`); `test_validation_charge.py` 1 (`compare_areal` raises `InvalidValueError`);
  `test_apbs_maps.py` 2 (`test_val06_fit_grid_*`, `InvalidValueError` from `CubicGrid.nlev`; `test_val06_norms_*`,
  `ComputedValueError` from `norms`); `test_validation_identity.py::test_val03_run_identity_*`
  (`StructureInputError`); Tier 2 `tests/tier2/test_mms.py::test_ver18_manufactured_coefficients_*`
  (`InvalidValueError` from `constant_coefficients`).

**Decided.**

- The order is turned round: the workers narrow the catches **first**, on the tree with the parents, so each of
  their commits passes the commit hook's Tier 1; the drop comes last. A narrowed catch holds before and after the
  drop. The final step's Outcome records this.
- Group 4 named `InvalidValueError, ComputedValueError` in `SolveStage._warm`, not `NanopnpError`.
- Group 5 left `charge/protonation.py` `_protonate`'s `except (RuntimeError, ValueError)` round PDB2PQR.
- Group 7 widened `gui/web/tools.py` and `frame.py`'s `(NanopnpError, ValueError, …)` clauses' reach (a
  `MissingExtraError` now shows as a notice); `gui/web/analysis.py` now catches `SweepCollectionError` round
  `read_members`, a latent miss fixed.
- The drop is kept, untracked, in `.git/wp7.02/`: `drop-parents.patch` (`core/errors.py`'s four general classes,
  docstrings in `io/case_paths.py` and `post/outputs.py`, and `tests/tier1/test_error_base.py`) and
  `drop_parents.py`. Apply the patch first, then run the script. Group 8 leaves `test_error_base.py` alone.
- The worker prompt is `.git/wp7.02/worker-item6.md`, with `{GROUP}` and `{GROUP_SHORT}` filled.

**Open.** None.

**Next.** Group 8's `WORKER` (`tests/`) is handed back now. A fresh helper given its reply: check its commit exists
(`git log --oneline -3`) and `git status --short` is empty. Then apply the drop
(`git apply .git/wp7.02/drop-parents.patch && uv run python .git/wp7.02/drop_parents.py`), run
`uv run python -c "from nanopnp.validation.errors import class_findings; print(list(class_findings()))"` (expect
`[]`), run the reply's failing files and `tests/tier1/test_error_base.py`, fix what fails, commit as
`refactor: the built-in parents dropped (WP7.02 item 6)` under the hook (Tier 1), add item 6's Outcome (the order
turned round) and tick it in its own commit, then go to item 7.
