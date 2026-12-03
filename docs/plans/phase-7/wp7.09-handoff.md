# WP7.09 hand-off

## Step

Plan, done: the plan is finished on the author's three answers and committed; its pull request is open. The build
waits for the author's merge of the plan.

## Done

- `b8ccfcd` `docs: WP7.09 plan draft`.
- `1dc989c` `docs: WP7.09 implementation plan`: RUL-7.09-1 to RUL-7.09-3 recorded in
  `specification/history/wp7.09-the-models-open-terms.md` with its `.holds.yaml`; the specification amended (PHY-07's
  NOTE, PHY-22's table, PHY-20's and PHY-23's NOTEs, §4.6 row 2, NUM-04's, NUM-18's and NUM-28's NOTEs, §5.3.1,
  VER-18, VER-22, VER-62, VER-80, VER-82); the Phase 7 plan's entry, open decision 11, supplies, verification row and
  criterion 2, the old text in `phase-7-record.md`; `docs/plans/phase-7/current.md`.
- This note, `docs: WP7.09 hand-off, plan done`.

## Measured

- The plan: 2,958 words of 3,850; 639 in Grounding, 699 of 1,100 in Implementation details, 1,620 of 1,650 outside;
  254 of 275 in the In brief.
- `uv run just docs`: built, exit 0. `decisions.py --check`: passed.

## Decided

- The author took the recommendation on all three questions (RUL-7.09-1 to RUL-7.09-3).
- The self-check found three gaps, fixed in the plan's commit: VER-82 (a) and (d) name the new switch and count
  thirteen display terms; item 5 says that `post/forces.py:_density` finds the pore charge's term in
  `MAXWELL_FORCES`, since `physics/coupled.py:term` looks only in `COUPLED_TERMS`; item 7 updates `CONTRIBUTING.md`'s
  count of the walks. §4.6 row 2 and item 10 say the COMSOL report writes `0.62e1` (`specification/01-introduction.md`;
  `knowledge/09-comsol-reference-settings/04-physics-settings.md`).

## Open

None.

## Next

After the author merges the plan's pull request, `/np-carry wp 7.09` starts the build: `/np-implement wp 7.09` from
`main`, restarting the branch from `origin/main` as `.claude/workflow/core.md`, *The package's PR and branch*, step 1,
says, and reading `docs/plans/phase-7/wp7.09-the-models-open-terms.md` from item 1.
