# WP0.1127 hand-off

**Step.** Ship, part 5 of 5 (#1138), review closed. The author's marks on round 2 of the design digest are acted on, and
two limits of a study are changed by the author's rulings.

**Done.**

- `b18cf21` fix: fail a screenshot that shows the wrong theme
- `9f86604` feat: write a study's voltages with every digit they have (RUL-0.1127-23)
- `f169cc6` fix: act on the author's marks on the explainers' second round
- `cfb268e` feat: let a study with switches have up to six points (RUL-0.1127-24)
- The commit of this note: the review record, the design text, VER-132 (j) and (r), the as-built notes, REV-0.1127-2.

**Measured.** The render of the real pages, `<git dir>/wp0.1127/screens/part5-round-3/`, 38 shots with `index.json`:

- The 16 dark shots have a mean brightness of 28 to 37 of 255, the 22 light ones 239 to 250. No page error, and no fault
  of the figures' own in contrast, focus or target size.
- No label collides and no page scrolls sideways at 1440 or 390 px.

**Decided.** In the [review record](../../design/reviews/2026-12-28-explainers.md) and the plan's as-built notes. No close
call.

**Still to do in the ship.**

- The bodies of #1137 and #1138: their claims about light and dark, and #1138's line on VER-132 (q). The main session
  has the texts from this stretch's hand-back.
- `usage.py --summary` in the plan and in #1138's Measured; delete this note; commit `docs: WP0.1127 review recorded`;
  read the early run; make the parts ready from the bottom up.
- The titles of #1129, #1130, #1136 and #1137 end in a line break, and their chains still say that part 5 is being
  built.
- The update onto `main` (six commits ahead at `97f2a0a`) waits for *Making the stack ready*.
- `docs/explainers/*.yaml` and `*.json` must not change (REV-0.1127-2).
- Name in the closing report the follow-up chore that folds the axis rules into the general figure style.
- Expected tag at the top part's merge: `v0.10.0-alpha.1`, unless another package merges first.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`, `NODE_PATH` at the global modules; `OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` at 1 in every test call. `docs/scripts/generate.py` empties
`docs/_generated/`, so run `uv run docs/scripts/explainers.py fetch` after it and before `mkdocs build`, or the pages
have no maps.

**Open.** Nothing for the author but the merge.

**Next.** The main session lands these commits and starts the `gui-reviewer` on
`<git dir>/wp0.1127/screens/part5-round-3/` (`.claude/skills/np-gui/review.md`). A builder then fixes what it finds and
builds round 3 of the digest `explainers` at the same address. After that, `/np-ship wp 0.1127` resumes at
`np-ship/SKILL.md` §4, step 1.
