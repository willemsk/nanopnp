# WP8.06 hand-off

## Step

implement, item 10: the records are committed and the digest is built, not published. This helper has no artifact
tool. Item 10 stays unticked until the digest's URL exists; then item 11.

## Done

- `159b4e4`, `dc0b51d`: the K4 walk's fixes and its criteria file (np-reviewer).
- `fba07a9` docs: K4 met, the walk's counts recorded (WP8.06 item 9)
- `07795e0` docs: tick WP8.06 item 9
- `b63e825` docs: the records of WP8.06: Physics rows, guide, changelog, knowledge, review items (WP8.06 item 10)
- `8e81207` fix: key a series drawn in two panels once (WP8.06 item 10)
- `ddcb561` docs: the digest of WP8.06, round 1 (WP8.06 item 10)
- this note's commit, `docs: WP8.06 hand-off, item 10's digest to publish`

## Measured

- K4: 55 criteria, 40 pass, 15 not applicable, 0 fail (A 23/8, AA 17/7); 11 faults fixed at `159b4e4`.
- After `159b4e4` (`.git/wp8.06/kit-walk.json`): K1 0 of 22 failing, K2 0 of 44, K3 20 of 20 each theme, 31 Tabs
  each way, K11 met, 0 page errors. C3's test passes after it.
- `render_shell.py --only physics .git/wp8.06/classic`: 32 shots, 0 page errors, 82 s.
- The digest state `electrolyte-corrected`, after the key fix: K1 0 of 2 failing, 0 page errors.
- `test_gui_views_others.py`, `test_gui_physics.py`, `-n 4`: 17 passed in 28 s. `uv run just docs` passes;
  `decisions.py --check` passes.
- `digest.py build`: 13 cards (2 feel, 11 detail) cover 12 of 24 shots, the 12 dark unjudged.

## Decided

- C1 and C2 not measured again: the walk's map fixes change its readout, hint and keys, not its drawing.
- The digest's states, `.git/wp8.06/digest/states.json`, are `physics.states.json` plus `electrolyte-corrected`;
  its shots are in `.git/wp8.06/digest/kit/shots/`. The *before* render is `.git/wp8.06/classic/index.json`.
- The built page is `/home/user/nanopnp/.git/wp8.06/digest/out/` (`index.html`, `digest.json`, `shots/`,
  `cards/`); the picks `/home/user/nanopnp/.git/wp8.06/digest/picks.json`; the round committed under
  `docs/design/physics/round-1/`.
- Left to the verdicts (cards `corrections`, `exposed`, `refusal`): the corrections' model choice wraps over four
  lines in the 270 px pane; Exposed values' label wraps mid-word and its Name box is cut; a refused value shows the
  library's raw message (not ASD-STE100) in a narrow column. Today's *Modified only* box is not in the new form.
- The package has no PR yet; `finish.md` opens it after item 11.

## Open

None.

## Next

The main session publishes `/home/user/nanopnp/.git/wp8.06/digest/out/index.html` with its `shots/` and `cards/`,
following `.claude/skills/np-gui/publish.md` steps 7 and 8 (topic `physics`, round 1, a new page; the URL into
`/home/user/nanopnp/.git/wp8.06/gallery/physics/url`), and gives the URL to the author for marks. The next helper
starts with the URL in its prompt:

1. Add the URL to item 10's Outcome in `docs/plans/phase-8/wp8.06-physics.md` and tick item 10 in its own commit.
2. Once the marks are collected (`.claude/skills/np-gui/collect.md`, the `verdicts` collection), item 11: record
   each card's verdict, fix a fault of the move, make each wish a review item for WP8.16. Then
   `.claude/skills/np-implement/finish.md`.
