# WP8.04 hand-off

**Step.** Plan, finished: the plan, `docs/plans/phase-8/wp8.04-the-frame.md`, is committed with RUL-8.04-1 to
RUL-8.04-3 and its amendments, and its pull request, #768 `docs: plan WP8.04: The frame`, waits for the author's
merge.

**Done.**

- `e221e0e` docs: WP8.04 plan draft
- `8546fa0` docs: WP8.04 implementation plan

**Measured.**

- The plan's words (`wc -w`): 3,248 whole (cap 3,850); 1,650 outside *Grounding* and *Implementation details*
  (cap 1,650); *Implementation details* 660 (cap 1,100); the In brief 259 (cap 275).
- The stream's page: 376 words (cap 500), its In brief 151 (cap 250).
- Highest identifier on the branch: VER-102.

**Decided.**

- The author's answers: "Three whole frames, live (Recommended)" (RUL-8.04-2, D2); "Both routes, the release's
  package first (Recommended)" (RUL-8.04-3, D9). Nothing else moved.
- D9's version: the install command names the frame's own release, the tag `.github/scripts/next_tag.sh HEAD`
  prints once `changelog.d/wp8.04.md` is committed; the ship runs it again after its last rebase.
- The self-check corrected D9's grounding: the install is written in `docs/getting-started.md`, not
  `docs/index.md`.

**Open.** None.

**Next.** After the author merges #768: `/np-implement wp 8.04` from `main`, its package branch and pull request
as `.claude/workflow/core.md`'s *The package's PR and branch* says; start at the plan's item 1.
