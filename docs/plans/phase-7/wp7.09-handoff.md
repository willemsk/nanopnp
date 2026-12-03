# WP7.09 hand-off

## Step

Ship, before the review. PR #714 (base `e0979121eedf0fbd8e3b3585f1ac9a0314d231b9`, head `5ae9c14c` at the review's
start, plus this note's commit). Preflight done: the changelog note `changelog.d/wp7.09.md` and the knowledge-log
note `knowledge/log.d/2026-12-03-wp7.09.md` exist; `CHANGELOG.md` and `knowledge/log.md` are untouched; the branch is
up to date with `main`. The PR body holds all Measured lines (items 1 to 10) and the review's base and head under
**Verification**.

## Done

- This note, `docs: WP7.09 hand-off, ship before review`.

## Measured

- Nothing new.

## Decided

- Item 7 folded `2wcd-shell`'s walk with `--update`, not the plan's `--replace`, dropping its three other meshes, so
  that it holds one mesh and no mesh-moved tolerance; the main session asks the reviewer to judge that departure.

## Open

None.

## Next

Start the reviewer's reply handling at `np-ship/wp.md` §4, after the review: check the reply's evidence (base, head,
commits, report path, each finding with its outcome); leave a small finding to `np-builder` (`WORKER`); open
`REV-7.09-<k>` for each other finding; delete this note; update `docs/plans/phase-7/current.md` and the plans'
Status lines; commit `docs: WP7.09 review recorded` with the Outcome's summed cost; then `WAIT` on PR #714 with
`land: yes`.
