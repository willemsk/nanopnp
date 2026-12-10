# WP8.07 hand-off

## Step

implement, item 11: the digest is published and item 10 ticked; the marks are the main session's to read (`MARKS`).

## Done

- `d3c893d` docs: WP8.07 item 10's digest published, round 1
- `696ec47` docs: tick WP8.07 item 10

## Measured

- The published page: <https://claude.ai/artifact/Wq1xGJEjzVk82bSz8VbYVq>, round 1, `db` capability, with
  `index.html`, `digest.json`, 10 shots and 29 card images; `digest.json` holds 14 picks.

## Decided

- Two faults seen while choosing the cards and not carded, for item 11 to fix with the verdicts: Region's key lists
  Protein, Membrane, Electrolyte and Mesh's Electrolyte, Protein, Membrane (`plane.py:_mesh_layer` keys by
  `elements.materials`, against D10); Expose's empty choice reads "Select an item" (3.3.2's fix covered a held
  choice alone).
- The digest's *before* shots were made by `/tmp/claude-0/s/694594053402/scratchpad/bin/classic.py` (to
  `.git/wp8.07/classic/`); a re-render after a fix uses the kit (`/np-gui render`), not that script.

## Open

None.

## Next

The prompt gives the round's `verdicts` rows as JSON. Go on at `/np-gui collect` step 2
(`.claude/skills/np-gui/collect.md`): write `docs/design/reviews/2026-12-10-continuum.md` (or the day's date)
from the rows and `docs/design/continuum/round-1/digest.json`, act on each note and pin in the package (a wish
for WP8.16 a review item `REV-8.07-<k>`), fix the two faults under *Decided*, render again and look, then commit
with item 11. First command: `git log --oneline -5`.
