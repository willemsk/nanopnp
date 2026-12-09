# WP8.06 hand-off

## Step

implement, item 11: item 10 is ticked and its digest published; item 11 waits on the author's marks on the page.

## Done

- `e00b586` docs: tick WP8.06 item 10, the digest published
- `42f0265` chore: the main session of /np-carry publishes a helper's digest (RUL-8.06-4)
- this note's commit, `docs: WP8.06 hand-off, item 11 waits on the marks`, which also names `42f0265` in item 10's
  Outcome as a change the package's PR must name

## Measured

- `decisions.py --check`: exit 0 after RUL-8.06-4's row and holds line.

## Decided

- The digest: <https://claude.ai/artifact/9W55yjH71pksyD7mX3goLe>, topic `physics`, round 1, in
  `/home/user/nanopnp/.git/wp8.06/gallery/physics/url`. Its `digest.json` is
  `/home/user/nanopnp/.git/wp8.06/digest/out/digest.json`, its round committed under `docs/design/physics/round-1/`.
- Left to the verdicts (cards `corrections`, `exposed`, `refusal`): the corrections' model choice wraps over four
  lines in the 270 px pane; Exposed values' label wraps mid-word and its Name box is cut; a refused value shows the
  library's raw message (not ASD-STE100) in a narrow column. Today's *Modified only* box is not in the new form.
- The package has no PR yet; `finish.md` opens it after item 11, and its body names `42f0265` as outside the
  package's scope.

## Open

- A helper cannot read the page's `verdicts` collection either: `collect.md` step 1 needs `ArtifactData`, which
  `np-builder` lacks. RUL-8.06-4 covers the publish alone. Should the main session read the marks for a helper by
  default, as it publishes? Until the author rules, the main session reads them once for this package, as **Next**
  says.

## Next

1. The main session, once the author says the marks are in: read the `verdicts` collection of
   <https://claude.ai/artifact/9W55yjH71pksyD7mX3goLe> with `ArtifactData` (`list`), keep the rows whose `round` is
   1, and start a fresh `np-builder` with §3's prompt after a hand-back, the answer being those rows unchanged, as
   JSON.
2. That helper, at item 11 in `docs/plans/phase-8/wp8.06-physics.md`: `.claude/skills/np-gui/collect.md` steps 2
   to 5 on the rows given, with the card ids and shots from `/home/user/nanopnp/.git/wp8.06/digest/out/digest.json`:
   write `docs/design/reviews/2026-12-<dd>-physics.md`, fix each fault of the move, make each wish a review item for
   WP8.16, render again where a fix touches a shot, tick item 11. Then `.claude/skills/np-implement/finish.md`.
