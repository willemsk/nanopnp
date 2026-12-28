# WP0.1127 hand-off

**Step.** Implement, part 5 of 5, the top of the stack: built. Items 23 and 24 are ticked. The ship is next.

**Done,** on `85cb304`:

- docs: the explainers' computed data, from the workflow's run (item 23);
- docs: close part 5 (item 24): the plan's status and summary, its In brief, and this note.

**Measured.** The plan holds the numbers under *Measured in the computation*. Checks run on the last tree:
`tests/tier1/validation/test_explainers.py` 51 passed with its `ci` test, `web/tests/explainers/` 43 passed, the static
Tier 1 checks 38 passed, and `just docs-build` passed. 26 renders with the real maps, light and dark at 1440 and 390 px:
no error of the pages' own and no sideways scroll; without a script both pages show their figure, label and table.

**Decided,** under the delegation, all in the plan (*As built (item 23)*):

- The label's bound is rounded up, in `label.mjs` and `explainer_pages.py` alike.
- The confirmed version is not written into the indexes; a phase's close does that. So each build prints the notice
  "not confirmed since", which fails nothing.

**Left to the author,** in the pull request's text: `CLAUDE.md`, *Rules by path*, lists the pages that `user-docs.md`
governs and lacks `docs/explore/**`. The rule file and its checker have it.

**For the ship:**

- `main` is six commits ahead of the stack's base (the limit on source archives, #1132). A trial merge has no conflict,
  and the merged tree's zip is 11.8 MB against the limit of 15.
- After the rebase the solver's digest may move again. The notice only informs, and nothing on `main` since the base
  touches the solver.
- `docs/explainers/*.yaml` must not change (REV-0.1127-2).
- The titles of #1129, #1130, #1136 and #1137 end in a line break. Remove it when their texts are next updated.
- The chain in those four descriptions still says that part 5 is being built.
- Expected tag at the merge of the top part: `v0.10.0-alpha.1`, unless another package merges first.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: the trial's stores, indexes, maps and
screens. Nothing reads them any more.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`; `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` at 1 in every test call.

**Open.** Nothing for the author but the merge.

**Next.** The main session lands these commits, opens the pull request from `np-pr-title`, `np-pr.md` and `np-pr-base`
in the common git directory, links it to the stack, updates the chains, and starts `/np-ship wp 0.1127` on part 5.
