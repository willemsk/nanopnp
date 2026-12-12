# WP8.09 hand-off

**Step**: ship, preflight and review start done.

**Done**

- Preflight met: VER-107 and the other identifiers' tests exist; `changelog.d/wp8.09.md`, two `knowledge/log.d/` lines, the audit
  record and REV-8.09-1 to -3 are committed; `CHANGELOG.md` and `knowledge/log.md` are untouched.
- PR #829's body: **Verification** now names the reviewed range, base `473212814f61`, head `37c5aba89c07`.
- The screen's `/np-gui review` and `publish` were done in implement items 11 and 12; no new run.

**Measured**

None.

**Decided**

Nothing new.

**Open**

None.

**Next**

The main session runs the `/code-review` hunt on head `37c5aba8` and starts `np-reviewer` (ship `wp.md` §4) with the hunt's
findings; then the shipper resumes at §4 step 1 with the reviewer's reply. First command: `git log --oneline -5`.
