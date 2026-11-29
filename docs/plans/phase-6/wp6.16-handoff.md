# WP6.16 hand-off, ship after the green report

## Step

Ship, after the green report. PR #640 is green and mergeable at d905c58. The author has not merged and
said: "Resolve the open items with me here in this PR." This round puts REV-304, REV-305 and REV-306
to the author (ASK).

## Done

Nothing new this step beyond this note. Last head: d905c58 (docs: fix the REV-305 and REV-306 anchors
for the strict build).

## Measured

None this step.

## Decided

Nothing yet. The three REV sections in `docs/project/review-items.md` carry the reviewer's
recommendations: REV-304 bound the GMRES count in the Tier 2 tests (60 with flow, 40 without);
REV-305 make `measures` a required keyword of `reaction_flux_currents` (eleven test call sites pass
`AXISYMMETRIC`); REV-306 refuse any non-axisymmetric measure in `forces._integrands`.

## Open

Three questions, one per row, each: pull into this PR now, or leave open as a row. See the ASK body.

## Next

Read the author's answers. For each row pulled in: hand back `WORKER`, `agent: np-builder`, with the
row's section as the task and its recommendation as the fix, then `REVIEW` of its diff alone,
`np-reviewer` at `effort: medium`, then set the row `fixed` in `docs/project/review-findings.md` in the
fixing commit (§8.4.6), land, and `WAIT` on CI (np-ship/wp.md §5). For a row left open, change nothing.
Then report once (§6) with the tag commands.
