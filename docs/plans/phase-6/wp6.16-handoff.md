# WP6.16 hand-off, ship after the green report

## Step

Ship, after the green report. PR #640 was green and mergeable at d905c58. The author answered the ASK: all
three rows (REV-304, REV-305, REV-306) are pulled into this PR. This step hands back one `WORKER`
(np-builder) for the three fixes.

## Done

Nothing new beyond this note. Last head: b93fd3f (docs: WP6.16 hand-off, ship ask on REV-304 to REV-306).

## Measured

None.

## Decided

The author's answers: REV-306 "Fix now (Recommended)", REV-305 "Fix now (Recommended)", REV-304 "Fix now".
Fixes follow each section's recommendation in `docs/project/review-items.md`: REV-304 bound the GMRES
count (about 60 with flow, 40 without) in the Tier 2 iterative-solver tests; REV-305 make `measures` a
required keyword of `reaction_flux_currents`; REV-306 refuse any non-axisymmetric measure in
`forces._integrands`. Each of the three rows is set `fixed` in `docs/project/review-findings.md` in the
fixing commit (§8.4.6).

## Open

None.

## Next

The builder's reply comes back. Then hand back `REVIEW` of its diff alone (`np-reviewer`, `effort:
medium`), set any row not yet `fixed` in `docs/project/review-findings.md`, commit, `land: yes`, then
`WAIT` on CI of PR #640 (np-ship/wp.md §5). Then report once (§6) with the tag commands.
