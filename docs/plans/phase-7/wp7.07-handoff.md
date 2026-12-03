# WP7.07 hand-off

## Step

Ship, before the review. PR [#707](https://github.com/willemsk/nanopnp/pull/707), branch `ccr-e5177109-xnba3l`, base
`a050c548` (`origin/main`, the branch is up to date with it). Preflight passed: `changelog.d/wp7.07.md` holds the
entry; `CHANGELOG.md` and `knowledge/log.md` are untouched. The PR body's Verification records base and head.

## Done

- `docs: WP7.07 hand-off, ship before the review` (this step): the three leftovers of item 10 judged.
  - `field_names` in `gui/web/physics_tools.py` stays without `numbers=`: it reads names resolution already
    checked, so no new rule reaches it. No change.
  - `docs/design/kernel.md` gains one sentence that the version is 0 since WP7.07 (RUL-7.07-3); its WP6.17 text stays.
  - The four `.holds.yaml` lines of RUL-7.07-1 to -4 lose `open: WP7.07`, as the delivered WP7.05 and WP7.06 lines do.

## Measured

None.

## Decided

The three judgments above.

## Open

None.

## Next

Start the review's second half: the main session runs the hunt on head `8d978113` plus this step's commit (the
land's own), and a fresh ship helper goes on at `.claude/skills/np-ship/wp.md` §4, *The review* reply: records the
rows, deletes this note in `docs: WP7.07 review recorded`, updates `docs/plans/phase-7/current.md` and the plan's
Status, and hands back `WAIT`.
