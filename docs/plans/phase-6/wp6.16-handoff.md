# WP6.16 hand-off, ship after the builder's fixes

## Step

Ship, after the green report. PR #640. The author pulled REV-304, REV-305 and REV-306 into this PR; np-builder fixed
all three. This step hands back one `REVIEW` of the three commits' diff alone.

## Done

- `2c769ff` fix: the forces refuse any measure but the axisymmetric one (REV-306)
- `4fcca9a` fix: reaction_flux_currents takes its measure as a required keyword (REV-305)
- `af07ce0` test: bound the split GMRES iterations of each Newton step (REV-304)

All three rows are already `fixed` in `docs/project/review-findings.md`. Landed: head af07ce0.

## Measured

GMRES iterations per Newton step: VER-17 access solve (`pnp`) 28 to 33; charged pore (`pnp`) 23 to 25; charged pore
(`pnp-ns`) 41 to 44. Limits 40 without flow, 60 with flow. A flipped Schur sign fails both five-field tests.

## Decided

Nothing new. The builder left `reaction_force` in `post/forces.py` without a measure parameter (it multiplies by 2π and
is reached inside the package only through `extract`, after the check): a possible follow-up, not yet a row.

## Open

None.

## Next

Start `np-reviewer` (`effort: medium`) on the diff `b93fd3f..af07ce0` alone (source and tests, not the records). Fix
what it confirms; a small finding it leaves goes back as `WORKER`. Decide whether the `reaction_force` gap is a small fix
or a `REV` row. Commit, `land: yes`, then `WAIT` on CI of PR #640 (np-ship/wp.md §5), then report once (§6) with the
tag commands.
