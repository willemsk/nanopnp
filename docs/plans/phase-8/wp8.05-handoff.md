# WP8.05 hand-off

## Step

Implement, finished: item 10 built and ticked, both Status lines and `docs/plans/phase-8/current.md` written, the
package's PR opened. The ship is next.

## Done

- `ea0423a` feat: the digest's answers: edges follow a dragged corner, icon strips, one pan mode (WP8.05 item 10).
- This note's commit, `docs: WP8.05 hand-off, implement done`.
- PR #787, `feat: WP8.05 — the shared views`, opened against `main` from `ccr-bfe4a044-auusoh` at `f1e12ac`; the
  land brings it to these commits.

## Measured

- K1 0 of 24 runs with a violation, K2 0 of 48 with a finding, K3 19 of 19 good in light and in dark, K11 and P1
  pass: `render_workbench.py --kit .git/wp8.05/kit3 --states .claude/scripts/gui/gallery/views.states.json`, after
  item 10.
- Clips shot again at item 10: `vertex-dragged` 23 frames, `map-panned` 39, 0 page errors (`.git/wp8.05/clips3`).
- Tests run at item 10, serially: `test_gui_views_map.py` 7 passed, `test_gui_views_others.py`,
  `test_gui_views_linked.py` and `test_gui_scenes.py` 12 passed. Under `-n 4` without `--dist loadfile`, the map
  file's module fixture `run_fields` failed once (the gallery's fields file written by another worker's server);
  serial and per-file it passes.

## Decided

- The author's answers, recorded in `docs/design/reviews/2026-12-08-views.md`: edges follow now, solver later
  (REV-8.05-2, deferred to WP8.07); Lucide's icons; a Pan mode where a click centres the map.
- The map's modes are none (the default, `tool` `"select"` in `probe()`), *Pan*, *Probe* and *Cut*. With none
  pressed a drag on the plane pans, one on a mark moves it, and a click picks or moves a chosen mark, as before. In
  *Pan* a drag pans wherever it starts and a click centres; Escape leaves a mode. The pan buttons' ids `pan-left`
  to `pan-down` are gone; `pan` is new.
- `Marks.vertices` gains `closed` (default true) and `layer` (`scenes.marks(..., closed=, outline=)`); the gallery
  passes `outline="edited"`. The scene's layer stays hidden after the release until the next scene draw, or at once
  where one was drawn after the write began; `probe().outline` says whether the marks draw it.
- The tooltip is one element on `document.body`, `aria-hidden`; each tool's name is its `aria-label`, its key its
  `aria-keyshortcuts`.
- REV-8.05-3, open: the frame's hand-drawn icons against WB-22's one set.

## Open

None.

## Next

Ship, step 4 done to the hunt: the hunt ran on none yet; `REVIEW` was handed back at head 3182eca, base a42e41a.
The helper that follows takes the reviewer's reply, applies `wp.md` §4 items 1 to 4 (delete this note, write
`docs: WP8.05 review recorded`), then hands back `WAIT` with `land: yes`. The PR body could not be edited by the
GitHub tool (403): write the Verification's reviewed SHAs and the review's record with `gh pr edit 787 --body-file`
if `gh` works, else report it.
