# WP7.01 hand-off, ship: windows self-test fault

## Step

Ship, section 5 (drive to green), PR 684, head f5074266. The review is recorded.

## Done

- f5074266 docs: WP7.01 review recorded (last commit; nothing committed in this step but this note).

## Measured

- Full run 46686647413 on f5074266: windows py3.13 failed at `uv run nanopnp gui --selftest`
  (job 142782468819); its pytest steps passed (1973 passed, 163 skipped; 20 passed, 6 skipped).
- Error: `[WinError 32] ... nanopnp-selftest-<id>\three-atoms.pdb` in use by another process.
- Other legs: changes, lint, docs, COMSOL green; macos py3.14 cancelled (no hosted runner, rerun once);
  seven legs in progress at 16:50Z.

## Decided

- The fault is code (Windows file locking in `exercise_payloads`, `src/nanopnp/gui/web/selftest.py`
  l.332 ff.): `tempfile.TemporaryDirectory` cleanup deletes `three-atoms.pdb` while a reader still holds
  it. Likely `MDAnalysis.Universe(str(structure))` (l.92), whose reader keeps the file open; `gemmi`
  (l.101) reads whole. So it goes to `np-builder` as WORKER, not fixed by the shipper (BF1).
- The author's word: iterate on the fastest runner first, then check the others, unless a failure
  depends on the Python version.

## Open

None.

## Next

After the builder's fix is landed: read CI of the new head (a push cancels running legs, so dispatch the
full run once, then rerun macos py3.14 once if its runner is missing). When all nine legs pass: tick
item 10 of `wp7.01-python-312-ci-and-dependencies.md`, set RUL-7.01-3's `holds` to `spent`, drop the
draft wording from `docs/plans/phase-7/current.md` and the PR's In brief, delete this note, lift the
draft (`gh api -X POST repos/willemsk/nanopnp/pulls/684/ccr/ready_for_review`), commit with
`land: yes`, and report per `.claude/skills/np-ship/wp.md` section 6 (tag v0.8.0-alpha.1). GraphQL is
blocked: use REST.
