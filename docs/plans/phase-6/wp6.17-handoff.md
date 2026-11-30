# WP6.17 hand-off

## Step

Implement, at the compaction checkpoint: items 1 to 4 of [the plan](wp6.17-the-installed-packages.md) are done and
ticked. The branch was restarted from `origin/main`; this hand-back lands with `--lease 213a462`. No build PR is
open yet: the finishing step opens `feat: WP6.17 — …` after item 7.

## Done

- `4b75b0f` feat: the extensions' group read once and the registrar's doors (WP6.17 item 1)
- `72c286f` feat: a term added as a variant of a coupled model, and each term's case (WP6.17 item 2)
- `421f12f` feat: a run names its extensions and each term's case (WP6.17 item 3)
- The ticks of items 1 to 4, and this note.

## Measured

- `tests/tier1/test_extensions.py`: 15 tests, 0.2 s with a warm store (the quick-start walk to `case` included).

## Decided

- `ExtensionLoadError` is a `RuntimeError`, so a load inside a pydantic validator is not wrapped into a
  `ValidationError`; `EXIT_CODES` maps it to 3. Its message is `extension <package> <version> (<name> = <value>)
  was refused: <ExceptionType>: <cause>`.
- `io/case.py:_check_installed` refused any correction model that names no file: it now admits one an extension
  registered (`_extension_correction`, which loads the group only when the name is not a file). The
  `correction_model` door refuses a name the materials registry or a file already holds. The plan's grounding
  carries this as an Outcome.
- `numerics/linear.py:check_solver` loads the group too, beyond the sixteen reads.
- `Registrar.model` and `Registrar.variant` share `_register_model`; a variant's digest covers the builder and
  every listed term's code, the library's own included. `pipeline/registrar.py:handed_digest` is the digest.
- `registry._COUPLED_ARGUMENTS` holds each coupled model's `flow`/`classical`; a variant's name is added, so a
  variant of a variant works.
- `pnp`'s terms have no `Dielectric decrement` (the flow governs it), so `pnp` has no blank term.
- The Solver group's `terms` is on every manifest (`not_run` only where no model is given); `_manifest` builds the
  case's model with `case_model`. `extensions` in `provenance` is not in `SOLVE_IRRELEVANT_PROVENANCE`, so an
  output extension's digest keys the solve as well: conservative, and it moves no key without an extension.
- `nanopnp env --json` gives `extensions: [{package, version, registrations: [{kind, name, entry_point, digest,
  unverified?}]}]`, `unverified` on a model's registration alone; the text adds one line a registration, then
  the kept failure is raised (exit 3) after the environment is printed. `_gui` loads the group before the extra
  check.
- Tests swap `nanopnp.core.extensions._STATE` for an `ExtensionState(list)` and copy `registry._REGISTRY` and
  `_COUPLED_ARGUMENTS` with `monkeypatch`; item 5's fixture factory goes in `tests/conftest.py` as the plan says.

## Open

None handed back.

## Next

Item 5, VER-85: write the fixture's factory in `tests/conftest.py` from the plan's *Implementation details*
(item 5) and `tests/tier2/test_installed_package.py` (a) to (d). Mesh with `mesh_cylinder_pore(CylinderPore(2.0,
13.0, 50.0), maxh_nm=50/12, wall_h_nm=0.5)` written by `write_msh41(from_ngsolve(...))`. First command:
`uv run .claude/scripts/clause.py VER-85 VER-17`, then read `tests/tier2/test_access_conductance.py`. Its done
check: `uv run pytest tests/tier2/test_installed_package.py`.
