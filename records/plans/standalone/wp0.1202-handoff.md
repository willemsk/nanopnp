# WP0.1202 — hand-off note

**Step:** Ship. Preflight (`np-ship` §1) is done, and the review (§4) is handed back.

**Done:** `docs: WP0.1202 hand-off, ship review`, which holds this note.

**Measured:** 29 commits, the number by which the branch was behind `origin/main` (767e7476f); a trial merge showed no conflict.

**Decided:**

- The draft pull request is #1215, opened from the plain land at `cd99735d`, so it refers to `3f5481ae` and `b6d427c`, the two
  commits that the report names. The rebase onto `main` that follows this note renames both in the branch.
- The package changes no screen and no test, so no gallery and no test drop apply.
- The base and head that the review read are not yet under the pull request's **Verification**, because the land that rebases
  the branch fixes them. Write them there from the reviewer's reply.

**Open:** Nothing for the author but the merge.

**Next:** Take the reviewer's reply and continue at `.claude/skills/np-ship/SKILL.md` §4, step 1 of the list after the review:
record the base, head, report and findings in #1215's body, open any `REV` rows, delete this note, set the plan's records,
and put `uv run .claude/scripts/usage.py --summary` in the plan's Outcome and the body's **Measured**. The stream has no
position page, so only the plan's **Status** line applies. Then hand back `land: ready`.
