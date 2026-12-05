# WP8.01 hand-off

## Step

Plan, done: the plan is committed and its pull request opened; it waits for the author's merge. The build is
next.

## Done

- `c4230ef docs: WP8.01 plan draft`
- `85e85ee docs: WP8.01 hand-off, plan draft`
- `f544342 docs: WP8.01 implementation plan`: the rulings RUL-8.01-1 and RUL-8.01-2, D8 and D9, the survey
  deleted and its links moved, the stream's page.
- `docs: WP8.01 hand-off, plan`: this note.

## Measured

- 17 min: rungs 1 to 10 of 19 of `trial`'s solve, before the session's machine restarted; the whole solve is
  not measured.
- 3,538 words in the plan; 1,646 outside Grounding and Implementation details, of 1,650; 1,036 in
  Implementation details, of 1,100; 258 in its In brief, of 275.
- 417 words in `current.md`, of 500; 185 in its In brief, of 250.

## Decided

- The draft's solve died with the machine. `<git common dir>/wp8.01/fixture/` keeps `trial.case.yaml`,
  `2wcd-prepared.pdb`, a `solve.log` with no `exit` line and a `store/` holding stages 1 to 9; `fixture.sh` may
  reuse that store, and the walk reads those stages from it.
- The secret `NANOPNP_COLAB_ADC` was not checked in this session: the author stores it after the merge, before
  item 9.
- The phase-8 record's quoted entry links the plan in place of the deleted survey, so that the link check passes.
- The Phase 8 plan's open decision 4 is settled by this plan, and its *What the author supplies* rows name the
  secret and the page.

## Open

None.

## Next

After the author merges the plan's pull request, `/np-carry wp 8.01` starts the build from `main`: read
`docs/plans/phase-8/wp8.01-the-kits-trial.md` and `.claude/skills/np-implement/SKILL.md`, then item 1, writing
`spikes/wp8.01/fixture/trial.case.yaml` and `fixture.sh`, and hand back `RUN` of
`bash spikes/wp8.01/fixture/fixture.sh > "$(git rev-parse --path-format=absolute --git-common-dir)/wp8.01/fixture.log" 2>&1`.
