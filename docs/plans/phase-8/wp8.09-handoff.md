# WP8.09 hand-off

**Step**: implement, item 12: its marks asked for (`MARKS`). Item 11 is ticked.

**Done**

- `f6631ff2` docs: WP8.09 item 11 ticked

**Measured**

Nothing this step.

**Decided**

- The digest is published: topic `meso`, round 1, with the `db` capability, the marks saving to its `verdicts`
  collection, at <https://claude.ai/artifact/EftxXFLz5j4YLxEZmUNyku> (slug `6eb515ec-bc10-4458-a6a1-fd47c1df30ca`).
  Its build is `<s>/gallery/meso/` (`<s>` = `/tmp/claude-0/s/575269441776/scratchpad`), its cards
  `docs/design/meso/round-1/digest.json`.
- Seen and not fixed, for item 12 (a small finding each, fixed by the package): while the deployed charge draws, the
  map says "The deployed charge is read from the charge's run record. Build the charge map to write one." though the
  record exists (`plane.py:NO_DEPLOYED`; `meso.py` passes `deployed=model.elements()` alone), and that note runs
  across the colour bar's column; the molecule opens small in its view, where today's fills its column (card
  `molecule`).

**Open**

None put to the author. The author has the URL to mark.

**Next**

The prompt gives round 1's rows as JSON. Go on at `.claude/skills/np-gui/collect.md` step 2: write
`docs/design/reviews/<yyyy-mm-dd>-meso.md` (the date the rows arrive) from the rows and
`docs/design/meso/round-1/digest.json`, act on each note and pin (the two findings above among them), and finish
item 12 of `docs/plans/phase-8/wp8.09-meso.md`. First command: `git log --oneline -5`.
