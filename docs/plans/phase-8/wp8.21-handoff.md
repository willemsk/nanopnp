# WP8.21 hand-off

**Step:** implement, finished: *Keeping the record straight* and *Finishing* of `.claude/skills/np-implement/finish.md`
done. The package is ready for `/np-ship` once the main session lands this commit and opens the PR from the files
below. VER-106 (m) still fails in a whole-file run (task 22), untouched by this step and named in the PR's *Deliberately
not done* for the review.

**Done:**
- This step's commit, `docs: WP8.21 hand-off, implement finished`: the plan's **Status** line `delivered, 14 December
  2026` and its delivered summary; the phase plan's **Status** line, WP8.21's section cut to its *Delivered* line with
  `Live:`, and an Outcome under criterion 16 (the camera keyed on `framing` and the document's `camera` node, not the
  files); `current.md` (In brief and Position); this note.
- The PR's title and body, written to `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md` for the main
  session to open after the land (title `feat: WP8.21 — the shared views' second pass`; In brief 275 words; its
  *Verification* says the review awaits `/np-ship`).

**Measured:**
- The package's test files with the browser required (`NANOPNP_REQUIRE_BROWSER=1`, `-n 4 --dist loadfile`):
  `test_gui_views_others.py`, `test_gui_views_map.py`, `test_gui_views_linked.py`, `test_gui_scenes.py`,
  `test_gui_continuum_side.py`, `test_gui_frame.py`: 151 of 151 passed in 134 s.
- `tests/tier1/test_gui_molecular.py` as a whole file, serial, the browser required: 13 passed and VER-106 (m) failed,
  `front["ahead"]` 7 atoms in front of the cut where 0 is asserted, in 138 s.
- `pytest -m records`: 3 of 3 passed.

**Decided:**
- `changelog.d/wp8.21.md` and `knowledge/log.d/2026-12-14-wp8.21.md` already held the package's entries (item 13,
  amended at item 14); neither `CHANGELOG.md` nor `knowledge/log.md` is touched.
- REV-8.21-1 and REV-8.21-2 are named in the delivered summary and the phase plan's `Live:` line, not in
  `current.md`'s list of merged packages' open items, since WP8.21 is not merged.
- Tag on merge: the next `v0.9.0-alpha.N` in merge order after WP8.20's; the repository assigns it.

**Open:** none.

**Next:** the main session lands this commit, opens the PR from `np-pr-title` and `np-pr.md` in the git common
directory against `main`, and starts `/np-ship wp 8.21` (Sonnet 5.5 at medium effort, §8.2.56 BF1) from the PR,
whose first action is the review (`np-ship/wp.md`). The review should look at VER-106 (m) in
`tests/tier1/test_gui_molecular.py` (task 22) before the merge.
