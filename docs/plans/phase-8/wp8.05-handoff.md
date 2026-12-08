# WP8.05 hand-off

## Step

Implement, item 9: the records are committed and the digest is built, not published. This helper has no artifact
tool. Item 9 stays unticked until the digest's URL exists; then item 10.

## Done

- `42ceac9`, `cc2e729`: the reviewer's two fixes for item 8 (the names layer kept out of `plane.js`'s key, the plan
  rewrapped). Its other findings needed no change, and it raised no REV item.
- `02f674b` feat: the clip of a view moved between panes (WP8.05 item 9)
- `682439e` docs: the records of WP8.05: renderers, changelog, knowledge, review items, digest (WP8.05 item 9)
- This note's commit, `docs: WP8.05 hand-off, item 9's digest to publish`.

## Measured

- `clips.py .git/wp8.05/clips2`, all five clips at the head: cut-dragged 49 frames, map-panned 39, probe-placed 31,
  vertex-dragged 38, view-moved 54. No clip had a page error.
- `digest.py build`: 10 cards cover 29 of 29 shots (4 feel, 6 detail).
- `uv run just docs` passes. `decisions.py --check` passes.

## Decided

- RUL-8.05-2 names a view moved between panes as the fourth moving picture, and item 8 had shot the probe instead.
  The clip `view-moved` is added, and the probe's clip stands under the map's card (the plan's Outcome of item 9).
- The ten cards are the four clips (feel), and stills of the map with marks, the plot along a cut, the mesh's
  material names (the author's ruling on REV-8.05-1), the molecule, the equations and the dark map (detail). Each
  detail card shows the view area, `[604, 44, 836, 825]`.
- The built page lies in the git dir, `/home/user/nanopnp/.git/wp8.05/digest/out/`, with `index.html`, `digest.json`,
  `shots/` and `cards/`. The picks are `/home/user/nanopnp/.git/wp8.05/digest/picks.json`, and the round's picks,
  digest and shots are committed in `docs/design/views/round-1/`.
- The package has no PR yet. `finish.md` opens it after item 10.

## Open

None.

## Next

The main session publishes `/home/user/nanopnp/.git/wp8.05/digest/out/index.html` with its `shots/` and `cards/`,
following `.claude/skills/np-gui/publish.md` steps 7 and 8 (topic `views`, round 1, a new page). It then gives the
URL to the author for marks. The next helper starts with the URL in its prompt:

1. Add the URL to item 9's Outcome in `docs/plans/phase-8/wp8.05-the-shared-views.md` and tick item 9 in its own
   commit.
2. Once the author's marks are collected (`.claude/skills/np-gui/collect.md`, from the `verdicts` collection),
   record each card's verdict and act on each `change` (item 10). Then follow
   `.claude/skills/np-implement/finish.md`: Status lines, `docs/plans/phase-8/current.md`, and the PR,
   `feat: WP8.05 — the shared views`, opened by `gh api repos/willemsk/nanopnp/pulls`.
