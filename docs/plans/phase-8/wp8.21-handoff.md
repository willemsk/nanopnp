# WP8.21 hand-off

**Step:** implement is finished, and VER-106 (m)'s whole-file failure (task 22) is fixed at the author's word "fix the
VER-106 (m) clip test before shipping". The package is ready for `/np-ship` once the main session lands this step's
commits and opens the PR from the files in the git common directory.

**Done:**
- `f9fb8f37` fix: the molecule's front probe reads the scene last drawn (VER-106 (m)). `molecule/view.ts`'s `front`
  takes its cut from `drawnScene`, which `show()` sets once it has finished, instead of from `scene`, which is set
  before the load starts. `frontNow`'s cache is keyed on that scene as well as the draw count. The same commit adds a
  knowledge-note bullet and a `log.d` line, the plan's item 13 Outcome, and `current.md`'s line.
- This commit, `docs: WP8.21 hand-off, VER-106 (m) fixed`: this note.
- `$(git rev-parse --git-common-dir)/np-pr.md` now records the fix in *In brief*, *What this delivers* and *Measured*.
  Its *Deliberately not done* no longer names VER-106 (m). `np-pr-title` is unchanged.

**Measured:**
- The cause, from a show/load trace in the failing run: after (e), (f) or (h), test (m)'s page mounts six molecule
  views from the restored dock. The clipped scene took 2.2 s from `show` to its draw (1.1 s reading the file, 1.1 s in
  `loadMvsData`), against `still`'s 1 s without a draw. At the probe, the tested view was `busy: true`: its Mol*
  objects had no clip (`dClipObjectCount` 0) and its camera was still the top view at z = 226.7 Å, yet `front.cut` was
  true.
- `tests/tier1/test_gui_molecular.py` as a whole file, with the browser required: before the fix, 13 passed and (m)
  failed (7 ahead). After it, 14 of 14 passed in each of 3 runs in a row (139 s, 144 s, 143 s).
- The package's view files (`test_gui_views_others.py`, `_map`, `_linked`, `test_gui_scenes.py`,
  `test_gui_continuum_side.py`, `test_gui_frame.py`), `-n 4 --dist loadfile`, with the browser required: 151 of 151
  passed in 136 s. `pytest -m records`: 3 of 3 passed.

**Decided:**
- The fault was in the oracle, not the product. Mol* drew and picked the old scene consistently while the new one
  loaded. The leading guess, a pick pass compiled without the clip, is refuted. The test itself is unchanged.
- `show()`'s `once(canvas3d.didDraw, …)` resolves at once, because `didDraw` is a `BehaviorSubject`. It is left as it
  is, recorded in the knowledge note, and not needed by the fix.

**Open:** none.

**Next:** the main session lands this step's commits and opens the PR from `np-pr-title` and `np-pr.md` in the git
common directory against `main`. It then starts `/np-ship wp 8.21` (Sonnet 5.5 at medium effort, §8.2.56 BF1) from
the PR. The ship's first action is the review (`np-ship/wp.md`).
