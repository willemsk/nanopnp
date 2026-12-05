# WP7.14 hand-off

**Step.** Ship, preflight done (§0 to §2 of `np-ship/wp.md`); the review is next.

**Done.** Preflight on PR #735 (head `ccr-eaffef40-wifvcn`, base `main`): the changelog note `changelog.d/wp7.14.md`
exists, the diff to `CHANGELOG.md` and `knowledge/log.md` is empty, the plan's tests and records are committed. The branch is
12 commits behind `origin/main` (`b249432`), so the hand-back carries `land: onto-main`.

**Measured.** Branch behind `origin/main` by 12 commits at `7606876`.

**Decided.** The reviewer's prompt below names no head sha: the land rebases the branch, so the head is the sha of
the land's last line `land: pushed <sha>`, and the base is `origin/main` after it.

**Open.** None.

**Next.** The helper after the review reads the reviewer's reply and the hunt's findings, writes the pushed head and
`origin/main`'s base under the PR's **Verification** (REST: `gh api repos/willemsk/nanopnp/pulls/735 -X PATCH`),
then goes on at §4 item 1 of `.claude/skills/np-ship/wp.md`. The PR's Verification still reads "The review waits for
`/np-ship`".
