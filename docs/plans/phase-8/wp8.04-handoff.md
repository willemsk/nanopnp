# WP8.04 hand-off

**Step.** Ship: preflight done, PR #772 body brought to the tree, review about to start (the hunt, then `np-reviewer`).

**Done.**

- Preflight: branch up to date with `origin/main` (4a301f7e, no commits behind); `next_tag.sh HEAD` prints `v0.9.0-alpha.2`, which `README.md`, `docs/getting-started.md` and `docs/guide/workbench.md` already name; `changelog.d/wp8.04.md` exists; no `CHANGELOG.md` or `knowledge/log.md` diff to check beyond that.
- PR #772's body: item 14's Measured line and the main session's lines added, the final digest linked, base and head under Verification.
- This note's commit, `docs: WP8.04 hand-off, ship review`.

**Measured.** Nothing new.

**Decided.** Nothing new. The reviewed head is this note's commit; the land adds none.

**Open.** None.

**Next.** On the reply with the hunt's findings, check that the reply shows base 4a301f7e and the recorded head (or a head whose later commits are the land's own), then: fix each small finding through `WORKER` for `np-builder`; give each other finding a `REV-8.04-<k>` row; delete this note; bring the position page `docs/plans/phase-8/current.md`, the plan's and the phase plan's Status to merged; commit `docs: WP8.04 review recorded`; add the review's lines to the PR's Verification; hand back `WAIT` with `land: yes`.
