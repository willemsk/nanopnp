# WP8.27 hand-off

**Step.** Plan, reviewed: the main session's fresh-context review of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md) at `3a74bfa` found five faults, all fixed
([the report](../../code_reviews/wp8.27.md)); next is the author's merge of PR #942.

**Done.**

- `f09ba88` docs: WP8.27 plan draft; `d5a9bbf` docs: WP8.27 hand-off, plan draft; `55ec409` docs: WP8.27
  implementation plan; `6503906` docs: WP8.27 hand-off, the plan (all landed by `3a74bfa`).
- This step's commit, `docs: WP8.27 plan, review fixes`: the plan's D5, D7, D8, grounding, items 2, 4 and 8 and
  verification rows; VER-118 (f), (g) and (i); `docs/code_reviews/wp8.27.md`; `docs/plans/phase-8/current.md`.

**Measured.**

- The plan (`wc -w`): 5,531 words; Decisions 1,596, Grounding 1,497, Implementation details 818, Verification 671,
  Work items 347, In brief 271. Over the caps by RUL-8.27-1.
- `uv run pytest -m records`: 7 passed.
- At `3a74bfa`, every stage-5 and stage-6 criterion the gates raise (f-string placeholders as `x`) fullmatches a
  `CHECKS` pattern of its class, and each of those 15 entries matches one criterion.

**Decided.**

- The project's own sets are found by `materials.corrections.own_sets(folder)`, new, which both D6's choice and
  `History.tracked` read, so tracking follows RUL-8.27-2 and WB-130 exactly; no ruling changed.
- A correction's leaf is unread where its `model` is, in `PhysicsModel.unread`; `declaration("pnp-ns")` stays as
  it is, because the pipeline's checks read it.
- The REV-8.30-2 test checks that `CHECKS` matches each criterion (as `said` matches), not that `said` returns
  words, which needs each check's numbers.

**Open.** None.

**Next.** The main session lands this commit, updates PR #942's body from `np-pr.md` in the git common directory if
the helper's `gh api` update failed, ticks *Fresh-context review*, and puts the plan's merge to the author. After the
merge, `/np-implement wp 8.27` on Opus 5.5 at high, lanes serial, starting at item 1 of the plan.
