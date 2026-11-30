# WP6.18 hand-off

## Step

Plan, first of its two helpers (§8.2.56 BF2): the draft is committed with its *Decisions* and *Grounding*, and
one decision, D7, is with the author. The author chose the planning model: Fable 5.2 at high effort (BF9).

## Done

- `8e55d04` `docs: WP6.18 plan draft`: [the draft](wp6.18-the-flow-in-3d.md), on the code at `c744efc`.

## Measured

The draft's *Grounding* holds every number. Not in it:

- Counted as `len(text.split())`, without the draft's last section: 3,619 words in all, 1,639 outside *Grounding*
  and *Implementation details*, 543 in *Implementation details*; the In brief 268 without its draft line.
- The 3D pore at `maxh` 1.25 and wall 0.4: 157,805 unknowns, +0.25 % and −0.45 % from the twin.
- Planning's two scripts are uncommitted and may be gone; the draft's *Grounding* D2 and D4 give their calls.

## Decided

- Seven decisions are the plan's, one more than the guideline: the tube and the twin each need a mesh, a solve
  and an oracle.
- The tube needs no ruling: both regimes hold VER-14's 10⁻³, at 24 and 5.8 times its headroom, so the phase
  plan's row "A ruling, if WP6.18's tube misses" is spent.
- D5 adds each ion's current to RUL-P6.19-3's current and flow rate. It is the plan's: an oracle looser than
  its decision is a defect, and the total current is blind to the flow. The report names it as a close call.
- D3 holds the transverse velocity to 10⁻³, not VER-14's 10⁻⁴; a new test's bound, argued in *Grounding* D3.
  The pressure's bound has 2.4 times its headroom, under three: a close call for the report.
- The draft writes D7's recommendation into *Implementation details*, *Work items*, *Verification* and the
  draft clauses, so that a ruling for it changes only D7's row.

## Open

One question handed back, as the hand-back's JSON holds it:

1. "How fine should the 3D mesh be for the charged pore's flow check that runs on every push?" Options: "Coarse
   every push, fine nightly (Recommended)"; "Fine on every push"; "Coarse alone".

## Next

Read [the draft](wp6.18-the-flow-in-3d.md), then `.claude/skills/np-plan/wp.md` from *What to write*,
`.claude/skills/np-plan/rulings.md` and `.claude/workflow/finish.md`. With the author's answer:

1. Record the ruling as RUL-6.18-1 in `specification/history/wp6.18-the-flow-in-3d.md`, with
   `wp6.18-the-flow-in-3d.holds.yaml` beside it (`open: WP6.18`), as `wp6.17-the-installed-packages.md` is laid
   out. Set open decision 27 in `phase-6-library-foundations.md`.
2. Rewrite D7 as ruled. "Fine on every push": one mesh, wall 0.25, no marker, 0.5 % and 1 %; item 3 needs no
   `RUN`; the In brief's cost is 3.2 minutes a push. "Coarse alone": drop the `fine` parameter, the `RUN` and D6's
   second sentence. Bring *Implementation details*, *Work items*, *Verification* and both draft clauses to it.
3. Move the draft clauses into `specification/07-verification/03-tier-2.md`: VER-86's and VER-87's rows after
   VER-85's row, their NOTEs after VER-85's NOTE. Edit CON-01's NOTE in `specification/03-requirements.md` and
   Appendix A's CON-01 row in `specification/a-traceability-matrix.md` as the section's last paragraph says.
   Delete the section from the plan.
4. Set the status line to **planned, not started**, drop the three *Draft* lines, rewrite the In brief on the
   ruling within 275 words, and set *Open questions* to None.
5. Replace the In brief and the Position of `docs/plans/phase-6/current.md`.
6. Run *The self-check* of `.claude/skills/np-plan/review.md`. Commit `docs: WP6.18 implementation plan`, with
   VER-86, VER-87, CON-01 and RUL-6.18-1 in the body. Open the PR `docs: plan WP6.18: the flow in 3D` if
   `origin/<head>` exists, and hand back `DONE` with the manager's summary.

Commands: `uv run .claude/scripts/clause.py VER-14 VER-84 CON-01 --no-history`;
`uv run .claude/scripts/decisions.py --check`; `uv run just docs`.
