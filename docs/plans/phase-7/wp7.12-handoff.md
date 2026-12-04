# WP7.12 hand-off

**Step.** Ship, preflight done, PR #727 reused. The hunt and the review are next.

**Done.** Preflight: the branch is level with `origin/main`'s base (`d450fd1`, zero commits behind), the changelog note
`changelog.d/wp7.12.md` and the log note `knowledge/log.d/2026-12-04-wp7.12.md` exist, and `CHANGELOG.md` and
`knowledge/log.md` are untouched. The PR's Measured lines are replaced with the main session's; its Verification
records base `d450fd1dea0e14af6c4cd1d2b52fdda4ab0c194b` and head `14de32a879dbd1cf45ed5b0380d598e121fa226a`. This note's
commit is the only commit after that head.

**Measured.** None this step.

**Decided.** Nothing new. The PR's gate and docs boxes stay unticked until CI is green.

**Open.** None.

**Next.** The reviewer runs on the hunt's findings (`np-reviewer`, prompt in the hand-back). Then the next ship
helper checks the reply, fixes small findings by `WORKER` for `np-builder`, writes the `REV` rows, deletes this note,
brings the records to their merged state, commits `docs: WP7.12 review recorded` and hands back `WAIT`
(`.claude/skills/np-ship/wp.md` §4 steps 1 to 4).
