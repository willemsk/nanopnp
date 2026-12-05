# WP7.16 hand-off

**Step.** Ship, before the review. Preflight done (changelog note, knowledge-log note, specification and plan
records committed; `CHANGELOG.md` and `knowledge/log.md` untouched). PR #746's body now holds all three
`Measured (...)` lines and the reading line, and its Verification names the base.

**Done.** This note's commit only.

**Measured.** None this step.

**Decided.** The branch is 4 commits behind `main` (`d14348e`), so this hand-back carries `land: onto-main`: the
land rebases on `origin/main` and pushes with a lease. The review's head is the sha the land prints.

**Open.** None.

**Next.** The helper after the land writes the PR's head sha (the land's `land: pushed <sha>`) under
**Verification** (REST `PATCH repos/willemsk/nanopnp/pulls/746`; `gh pr view` fails on GraphQL), and the main
session has run the hunt on that head. Then follow `.claude/skills/np-ship/wp.md` §4 from the reviewer's reply:
the reply must show base `d14348e55b74925d2fca1f3b986e38ca833d3e71`, the head, its commits and the report's path;
a small finding goes back as `WORKER`; delete this note, tick the records, commit `docs: WP7.16 review recorded`
(the Outcome sums the plan's, implement's and ship's Measured lines), hand back `WAIT` for CI with `land: yes`.
