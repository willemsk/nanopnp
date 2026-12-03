# WP7.09 hand-off

## Step

Implement, in item 7: items 1 to 6 are done and ticked; item 7's walks are a `RUN` hand-back.

## Done

- `7ef5c92` `feat: the pore charge's force in the force split (WP7.09 item 5)`; `ede98f1` its tick.
- `3b0d883` `feat: the blend's solid permittivity continuous outside the solids (WP7.09 item 6)`; `a0517c2` its tick.
- `28945e9` `test: log REV-257's force on 2wcd-shell's walk (WP7.09 item 7)`, with the plan's correction of the
  REV-257 measurement (the walk solves `pnp`, which refuses the dielectric switch).
- `c20cbf9`: this note.
- The land's fix: `test: VER-59's stage-ten key at algorithm revision 2 (WP7.09 item 6)`, re-recording
  `KEYS_V05["solve"]` in `tests/tier2/test_exclusion_keys.py`, its revision-1 digest the old one (asserted).

## Measured

- VER-22's fluid-charge case: work of the charge +1.57 pN; routes 0.024 pN apart; reaction route 1.3 × 10⁻⁴ pN.
  Omitted or flipped: about 1.6 pN apart, refused. `tests/tier2/test_force_routes.py`: 5 passed in 18 s.
- Revision 2: the five stage-ten keys moved; at revision 1 each equals its old digest (checked).

## Decided

- `terms.PORE_CHARGE_FORCE` is the display record, outside `EPNP_NS_TERMS` (`test_switches.py` pins that list
  to the switches' table). `coupled.PORE_CHARGE_FORCE` is the term's name.
- Item 6 also writes `+ χ ∇ε_p` into the Equations tool's `∇ε_r` (`physics/terms.py`), and VER-88 required
  `ComputedValueError` for the H1 space's dof check in `materials/fields.py`.
- The guard walk's test is not committed: `test_number_stability_file.py` refuses a walk with no pin, so it is
  `.git/wp7.09-guard.patch`, committed with its pin after the run. The run uses two worktrees under `.git`,
  each importing its own `src` through `PYTHONPATH` with the checkout's `.venv`; dry-run checked.

## Open

None.

## Next

1. Read the `RUN`'s logs: `.git/wp7.09-run.log` (its last line `exit 0`), `.git/wp7.09-undone.log` (2wcd-shell
   on `ede98f19`, the tree without item 6: it must pass, so its old pin holds to 10⁻⁸ with D5 undone; a failure
   stops for the author under RUL-7.09-3) and `.git/wp7.09-new.log` (the `REV-257 2WCD` line in pN, the walks
   recorded into `.git/wp7.09-walks/`).
2. Compare `.git/wp7.09-walks/2wcd-shell.json` with the golden's `2wcd-shell` entry,
   `tests/tier2/data/number_stability.json`: each quantity within 10⁻³ (D3), else stop for the author.
3. `git apply .git/wp7.09-guard.patch`, then fold: read `uv run python tests/tier2/data/merge_number_stability.py
   --help` and fold both records (`--replace` for 2wcd-shell's known mesh, per the plan's item 7). Check
   whether the golden holds other environments' entries for `2wcd-shell` and follow `CONTRIBUTING.md`,
   *Updating a dependency*, for them. `CONTRIBUTING.md`: "thirteen walks" becomes fourteen.
4. Run `tests/tier1/test_stability_golden.py tests/tier1/test_number_stability_file.py`, commit
   `test: VER-62's walks re-recorded for the blend and the density continuity (WP7.09 item 7)` with each old and
   new value in the body, and add item 7's Outcome (old and new values, largest drift, REV-257's force).
5. Hand back `RUN` for the done-criterion, with the same environment as `.git/wp7.09-run.sh`:
   `uv run pytest --nightly tests/tier2/test_guard_numbers.py tests/tier2/test_exclusion_2wcd_walk.py`
   to a log under `.git`; then tick item 7.
