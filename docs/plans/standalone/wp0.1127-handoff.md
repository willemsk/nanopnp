# WP0.1127 hand-off

**Step.** Ship, part 5 of 5: the preflight is done, and the review of #1138 is next. Parts 1 to 4 record their reviews.

**Done.** No fix before the review. This note is the only commit past the reviewed head `3e11261`.

**Measured.** At `3e11261`, against part 4's head `9c8b1054`: 43 files. A trial merge with `origin/main` at `97f2a0a`
(six commits ahead of the stack's base) has no conflict. `duplicates.py` names nothing.

**Decided.**

- The preflight holds over the whole stack: VER-130 to VER-133 each have their tests, the changelog note and the
  knowledge log lines are in their fragment files, and neither `CHANGELOG.md` nor `knowledge/log.md` differs from
  `main`.
- The update onto `main` waits for *Making the stack ready*, so that the SHAs under review do not move.
- Part 5 needs one narrow screen look. Part 4's digest showed the figures over trial data, with stand-in words around
  them. Not yet seen by a screen reviewer: the pages' own words, the section's front page and its place in the
  navigation, the label with the real mesh check, the static figures and tables without JavaScript, and the maps of the
  real run. The figures' design needs no second round.

**Still to do in the ship.**

- The review of part 5 (report `docs/code_reviews/wp0.1127-6.md`), then the screen look, recorded under Verification.
- Delete this note, and put `usage.py --summary` in the plan and in #1138's Measured.
- Commit `docs: WP0.1127 review recorded`, read the early run, then make the parts ready from the bottom up.
- When their texts are next updated: the titles of #1129, #1130, #1136 and #1137 end in a line break, and their chains
  still say that part 5 is being built.
- `docs/explainers/*.yaml` must not change (REV-0.1127-2).
- Expected tag at the top part's merge: `v0.10.0-alpha.1`, unless another package merges first.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`; `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` at 1 in every test call.

**Open.** Nothing for the author but the merge.

**Next.** The main session lands this commit and starts `np-reviewer` on #1138 with the hunt's findings. Then
`/np-ship wp 0.1127` resumes at `np-ship/SKILL.md` §4, step 1.
