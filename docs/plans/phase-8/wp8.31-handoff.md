# WP8.31 hand-off, shipping, the reviewer's open finding

- **Step:** Ship: PR #960. The hunt and `np-reviewer` have run. One small finding, the report's 12, goes to
  `np-builder` (§8.2.58 BH1); its diff then gets a review at medium effort.
- **Done:** the reviewer's `f25a0c44` (fix: library of models), `fede0945` (fix: an offered update's source) and
  `ed229070` (docs: code review wp8.31-2), then this note.
- **Measured:** review base `8edea98c`, head `a9d02c09`. On `ed229070`: the browser suites of Meso and Study,
  46 passed in 192 s; `uv run just docs` passed.
- **Decided:**
  - Finding 12 gets no `REV` item: it is small, and its fix moves no ruling.
  - No screen changes, so there is no `/np-gui` digest.
- **Open:** none.
- **Next:** Where `np-builder` has committed the fix, hand back `REVIEW` with `effort: medium` on its diff alone
  (report `docs/code_reviews/wp8.31-2.md`, finding 12, whose *Disposition* the reviewer updates). After that review,
  carry out `np-ship/wp.md` §4's steps 2 to 5 (no `REV` item unless one is left; delete this note; the records,
  `docs: WP8.31 review recorded`; the PR's **Verification**: report, findings, SHAs, fix commits), then §5. If the
  builder reports that the fix is more than a small edit, record `REV-8.31-1` instead and go to those steps.
