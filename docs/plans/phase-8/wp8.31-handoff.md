# WP8.31 hand-off, shipping, the open finding's fix under review

- **Step:** Ship: PR #960. The hunt and `np-reviewer` have run. `np-builder` fixed the report's finding 12; its diff
  is now under review at medium effort (§8.2.58 BH1).
- **Done:** `cb2e6725` fix: read a moved project's linked runs against its own inputs, then this note.
- **Measured:** `np-builder`: 173 tests passed, the eight test files that touch the code; no browser suite.
- **Decided:**
  - Finding 12 gets no `REV` item for staleness: it is small, and its fix moves no ruling.
  - No screen changes, so there is no `/np-gui` digest.
  - `np-builder` fixed staleness in `api/project/runs.py`, not in `read_run` as the report recommends. It reports two
    cases as not covered, neither tested: a moved project whose runs read only shared models outside it and were
    solved with `runs/` already linked; and `read_run`'s other callers (`open_run`, `Session.read`, `gui/render.py`,
    `validation/runs.py`), which keep the old inputs' place for a moved and linked project.
- **Open:** none.
- **Next:** With the reviewer's reply, carry out `np-ship/wp.md` §4's steps 2 to 5: record `REV-8.31-1` only where
  the reply leaves a finding to the author, and list it under **Deliberately not done**; delete this note; update the
  records; commit `docs: WP8.31 review recorded`; write the PR's **Verification** (report, findings, SHAs, fix
  commits: the review's base `8edea98c` and head `a9d02c09`, then `cb2e6725`); hand back `DONE` or, after a commit,
  `WAIT` as `helper.md` directs, then §5.
