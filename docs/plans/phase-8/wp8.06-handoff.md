# WP8.06 hand-off

## Step

implement, item 11 done; the measures K1, K2, K3 and K11 over `physics.states.json` taken again after its fixes,
which change the form, the tables and the tree, then `finish.md`.

## Done

- `287753e` fix: Physics after the author's verdicts on WP8.06's digest (item 11 ticked, its record
  `docs/design/reviews/2026-12-09-physics.md`, WB-78 and WB-79, REV-8.06-1 to REV-8.06-3, the changelog)
- this note's commit, `docs: WP8.06 hand-off, item 11 done, the measures again`

## Measured

- 306 tests passed in 496 s: `test_gui_physics_side`, `_scenes`, `_viewmodels`, `_screens`, `_physics` (VER-104,
  C3's (e) among them), `_views_others`, `_plugins`, `_frame`, `_views_map`, `test_extensions`, `test_switches`,
  `test_study_runs`, `test_charge_fields`.
- Shots of each tool at 1440 by 900 and 2560 by 1440 on the charged tube, looked at before the commit: no page
  error but the refused value's own 422.

## Decided

- A fault of the move fixed, a wish a review item, per card, as the record's *Disposition* says. The three wishes for
  WP8.16: the library's messages in plain words (REV-8.06-1), a plot's zoom and pan (REV-8.06-2), a value in SI units
  beside its box (REV-8.06-3).
- Python's Playwright 1.65.2 wanted Chromium build 1255; this machine had 1243 alone, so `playwright install
  chromium chromium-headless-shell` put 1255 in `/opt/pw-browsers`. Without it the browser tests skip.
- The kit's C1 and C2 are not taken again: no change touches the map.

## Open

- None.

## Next

1. The main session serves this note's `RUN` hand-back: the kit over `physics.states.json`, its output in
   `/home/user/nanopnp/.git/wp8.06/kit11.json`, its log `/home/user/nanopnp/.git/wp8.06/kit11.err`, its shots in
   `/home/user/nanopnp/.git/wp8.06/kit11/shots/`.
2. The helper after it reads `kit11.json`. Where a mark fails, it fixes the fault (a CSS or markup fault of
   `web/src/frame/Form.tsx`, `FormTable.tsx`, `frame.css` or `Rail.tsx` most likely), rebuilds with `uv run just web`
   and measures the failing state alone (`--state-ids <ids>`, under 4 minutes). Then it writes the counts into
   `docs/design/audit/wp8.06.json`'s `marks` (K1, K2, K3, K11) and adds to its `about` that they were measured again
   after `287753e`, the digest's fixes, and commits it with item 11 (`docs: WP8.06 measures after the verdicts`).
3. Then `.claude/skills/np-implement/finish.md`: the PR, whose body names `42f0265` and `4175015` as changes outside
   the package's scope.
