# WP7.01 hand-off

**Step.** Ship, at §4: preflight and PR reuse done, the review pass is next.

**Done.**

- Preflight (§1): PR [#684](https://github.com/willemsk/nanopnp/pull/684) found open, head `ccr-3f423304-8mjwu2`;
  `changelog.d/wp7.01.md` and `knowledge/log.d/2026-12-01-wp7.01.md` exist; `CHANGELOG.md` and
  `knowledge/log.md` are unchanged against `origin/main`.
- The branch is 5 commits behind `origin/main` (`f361f51`), 25 ahead: this commit's hand-back carries
  `land: onto-main`, so the head changes at the land.
- This commit, `docs: WP7.01 hand-off, ship`.

**Measured.** Nothing new.

**Decided.** Nothing new.

**Open.** None.

**Next.** After the land (`land: pushed <sha>`), the main session runs the hunt on that head and starts
`np-reviewer`. The helper that follows the review: records base (`origin/main`) and head SHAs under PR #684's
**Verification** with `gh api` (REST only), then does §4 steps 1 to 4 of
`.claude/skills/np-ship/wp.md` (small findings to `np-builder` as `WORKER`, review items as
`docs/project/review/REV-7.01-<k>.md`, delete this note, the plan's Outcome with the measured cost, the stream's
`docs/plans/phase-7/current.md`, commit `docs: WP7.01 review recorded`), then `WAIT` (§5). Item 10 (RUL-7.01-3,
D9): after the review, dispatch `ci.yml` with `full: true` on the head
(`gh api repos/willemsk/nanopnp/actions/workflows/ci.yml/dispatches -f ref=ccr-3f423304-8mjwu2 -f 'inputs[full]=true'`,
or per the plan), and lift the draft only when all nine legs pass.
