# WP8.10 hand-off

**Step**: ship, preflight and PR done; the hunt and the review next (`np-ship/wp.md` section 4).

**Done**

- Preflight: `changelog.d/wp8.10.md` and `knowledge/log.d/2026-12-12-wp8.10.md` present; `CHANGELOG.md` and
  `knowledge/log.md` unchanged against `origin/main`; branch not behind `main`; the screen's `/np-gui` review and
  digest were done in the implement step (the study digest record, round 1 collected).
- PR #835's **Verification** records the review's base `2e6c797` and head `3d356e5`.
- The commit with this note: docs: WP8.10 hand-off, ship preflight.

**Measured**

None.

**Decided**

Nothing new.

**Open**

None.

**Next**

The main session lands, runs the `/code-review` hunt on `claude/dazzling-bohr-ri9asq`, then starts `np-reviewer` with
the prompt of the REVIEW hand-back (the head is the landed head, not `3d356e5`, if only this note is after it: the
review covers `3d356e5`). Then a ship helper goes on at section 4, items 1 to 5: small findings to `np-builder`,
review items as `REV-8.10-<k>` from 3, delete this note, bring the records to their merged state
(`phase-8/current.md`, Status lines), commit `docs: WP8.10 review recorded`.
