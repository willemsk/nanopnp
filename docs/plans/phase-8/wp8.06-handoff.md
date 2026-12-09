# WP8.06 hand-off

## Step

implement, item 11: item 10 is ticked and its digest published; item 11 waits on the author's marks on the page.

## Done

- `e00b586` docs: tick WP8.06 item 10, the digest published
- `42f0265` chore: the main session of /np-carry publishes a helper's digest (RUL-8.06-4)
- `4175015` chore: the main session of /np-carry reads a digest's marks for a helper (RUL-8.06-5)
- this note's commit, `docs: WP8.06 hand-off, item 11 waits on the marks`, which also names `4175015` by sha in
  item 10's Outcome beside `42f0265`, as changes the package's PR must name

## Measured

- `decisions.py --check`: exit 0 after RUL-8.06-5's row and holds line.

## Decided

- RUL-8.06-5 (the author, 9 December 2026, "Yes, by default (Recommended)"): under `/np-carry` a helper hands back
  `MARKS` at `collect.md` step 1, and the main session reads the round's rows once the author says the marks are
  in and passes them on unchanged, as JSON.
- The digest: <https://claude.ai/artifact/9W55yjH71pksyD7mX3goLe>, topic `physics`, round 1, in
  `/home/user/nanopnp/.git/wp8.06/gallery/physics/url`. Its `digest.json` is
  `/home/user/nanopnp/.git/wp8.06/digest/out/digest.json`, its round committed under `docs/design/physics/round-1/`.
- Left to the verdicts (cards `corrections`, `exposed`, `refusal`): the corrections' model choice wraps over four
  lines in the 270 px pane; Exposed values' label wraps mid-word and its Name box is cut; a refused value shows the
  library's raw message (not ASD-STE100) in a narrow column. Today's *Modified only* box is not in the new form.
- The package has no PR yet; `finish.md` opens it after item 11, and its body names `42f0265` and `4175015` as
  outside the package's scope.

## Open

- None.

## Next

1. The main session serves this note's `MARKS` hand-back (`.claude/skills/np-carry/SKILL.md` §4, RUL-8.06-5): once
   the author says the marks are in, it reads the `verdicts` collection of the page above, keeps the rows whose
   `round` is 1, and starts a fresh `np-builder` with §3's prompt, the answer being those rows unchanged, as JSON.
2. That helper, at item 11 in `docs/plans/phase-8/wp8.06-physics.md`, starts from the marks' JSON in its prompt:
   `.claude/skills/np-gui/collect.md` steps 2 to 5 on those rows, with the card ids and shots from
   `/home/user/nanopnp/.git/wp8.06/digest/out/digest.json`: write `docs/design/reviews/2026-12-<dd>-physics.md`,
   fix each fault of the move, make each wish a review item for WP8.16, render again where a fix touches a shot,
   tick item 11. Then `.claude/skills/np-implement/finish.md`.
