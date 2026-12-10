# WP8.07 hand-off

## Step

implement, item 10: the records are committed and the digest built and committed; its publish is the main session's
(`PUBLISH`). Item 10 is not ticked.

## Done

- `bae6409` docs: K4 and the walk's re-measure in WP8.07's audit, item 9's Outcome (WP8.07 item 9)
- `41cc5d9` docs: tick WP8.07 item 9
- `4036799` docs: the records of WP8.07: Continuum rows, QR-16's NOTE, guide, changelog, knowledge, glossary,
  review items (WP8.07 item 10)
- `f4740cd` docs: the digest of WP8.07, round 1 (WP8.07 item 10)

## Measured

- After the walk's fixes (`57afd91`): K3's six regions in 34 presses of Tab and 33 of Shift+Tab; P2 again, median
  31.1 ms, p95 31.5 ms, 0 of 27 missed (`docs/design/audit/wp8.07.json`).
- At `4036799`, the digest's render: K1 0 of 22 runs failing, no page error; the kit took 2 min.
- `test_gui_frame.py` and `test_gui_continuum_side.py`: 26 passed in 59 s, with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` (without it the browser tests skip).

## Decided

- The digest's *before* is today's Continuum on the charged tube, shot by `render_shell.py`'s own code with
  `STATES` and `SCREENS` narrowed (`/tmp/claude-0/s/694594053402/scratchpad/bin/classic.py`, to
  `.git/wp8.07/classic/`); `--only states` would shoot 264 shots.
- The crops were checked by eye in this session, not by Haiku describers (a helper has no agent tool).
- Two faults seen and not carded, for item 11 to fix: Region's key lists Protein, Membrane, Electrolyte and
  Mesh's Electrolyte, Protein, Membrane (`plane.py:_mesh_layer` keys by `elements.materials`, against D10);
  Expose's empty choice reads "Select an item" (3.3.2's fix covered a held choice alone).

## Open

None.

## Next

The prompt gives the published page's URL. Add it to item 10's Outcome in
`docs/plans/phase-8/wp8.07-continuum.md` as WP8.06's item 10 does ("The main session published it as a new page,
round 1 with the `db` capability, at <url>."), tick item 10 in its own commit, then start item 11 by handing back
`MARKS` with `url:` that URL, `topic: continuum`, `round: 1`, `digest: docs/design/continuum/round-1/digest.json`.
First command: `git log --oneline -5`.
