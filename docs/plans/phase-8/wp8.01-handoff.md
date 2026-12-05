# WP8.01 hand-off

## Step

Implement, item 10: the criteria's walk (D10). Item 9 is ticked, its Outcome written. This helper hands back
a `WORKER` of `np-reviewer` for `docs/design/trial/criteria.md`; item 10 is not ticked.

## Done

- `8a9912f docs: the trial's Colab run on the T4 and its results (WP8.01 item 9)`: `results/t4.json`, item 9's
  Outcome and tick, D8's brief corrected to the session commands.
- `docs: WP8.01 hand-off, implement item 10 worker`: this note.

## Measured

None beyond item 9's Outcome.

## Decided

- Item 11's report reads C2 on the T4 from item 9's Outcome: a miss on each route at 33 ms and at 100 ms; the
  `heatmap` drag alone meets 33 ms (28.2 and 29.5 ms); the wheel's slow tail on `heatmap` repeats item 8's
  `REDRAWDELAY` pattern on the card, so it is Plotly's, not the renderer's.
- The worker's prompt asks for a Markdown table of 55 rows, each starting `| <criterion number>`, so that
  `grep -c '^| [0-9]' docs/design/trial/criteria.md` checks the done-criterion.

## Open

None.

## Next

The `WORKER`'s reply is in the prompt. Check its commit: `git show --stat <sha>` touches
`docs/design/trial/criteria.md` alone, and `grep -c '^| [0-9]' docs/design/trial/criteria.md` prints 55, each
row reading `pass`, `fail` or `not applicable` with its evidence, and the file says no person with a screen
reader tried the view. If it fails, revert the commit and hand back the same `WORKER` once more (wp.md,
*Sub-agent items*). Then tick item 10 in `docs/plans/phase-8/wp8.01-the-kits-trial.md`, with an Outcome
counting the lines by result and naming each `fail` (K4 passes where none fails), commit
`docs: tick WP8.01 item 10`, and go on to item 11.
