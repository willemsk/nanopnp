# WP8.26 hand-off, the ship's preflight

- **Step:** Ship, at `wp.md` §4, before the hunt. PR #935, base `e85e28e7`, head `cf4a47a9` (landed); the PR's
  **Verification** records this base and head. Preflight (§1) passed: `changelog.d/wp8.26.md` exists and
  `CHANGELOG.md` and `knowledge/log.md` are unchanged against `origin/main`; branch is not behind `main`.
- **Done:** No code commits. The PR body's **Verification** now names the reviewed base and head.
- **Measured:** None.
- **Decided:** The build's digest (published, marks collected, round 2 acted on) stands as the screen's
  `/np-gui review` and `publish`; no second digest is made.
- **Open:** None.
- **Next:** The main session runs the `/code-review` hunt on head `cf4a47a9` and starts `np-reviewer` with its
  findings (`wp.md` §4). The next shipper then continues at §4 steps 1 to 5: a small finding to `np-builder`, other
  findings as `REV-8.26-<k>` rows (REV-8.26-1 to -3 exist), delete this note, update `current.md` and both **Status**
  lines, commit `docs: WP8.26 review recorded` with `usage.py --summary`, and land.
