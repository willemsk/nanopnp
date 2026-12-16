# WP8.12 hand-off, CI red on ef8e638: a browser test fails on a shared chunk

- **Step:** Ship, `np-ship/wp.md` CI step. Item 19 (the author's round-2 verdicts) is still open; steps 3 to 5 of §4
  (this note deleted, the records brought to their merged state, `docs: WP8.12 review recorded`) wait for it.
- **Done:** Nothing committed beyond this note. The earlier note's content (review recorded, REV-8.12-5 and -6 filed,
  PR #876's body updated) stands in the records and the PR.
- **Measured:** CI run 49698923933 at `ef8e638`: `tests (tier1)` 1 failed, 2595 passed in 1005 s; lint, tier2, docs,
  changes and protected paths passed.
- **Decided:** The failure is neither a formatting nor a lint issue nor a flaky runner, so it goes to `np-builder`
  (§8.2.56 BF1). Failing test: `tests/tier1/test_gui_views_map.py::test_ver103_a_before_a_view_opens_the_page_asks_only_the_plugins_module_and_styles`
  (line 107): before the map opens, the page asked `plugins/views/assets-C1oxcqFM.js`, which is outside the allowed
  set `index.js, plugin.json, views.css, map/map.css, plot/plot.css` plus at most three chunks matching
  `(view|sentence|source)-[\w-]+\.js`. `assets` is the shared chunk of `web/plugins/views/molecule/assets.ts`, imported
  by `table/view.ts`, `equations/view.ts`, `molecule/view.ts` and (new in this PR) `revolved/view.ts`; with a fourth
  importer the bundler now emits it as its own chunk rather than folding it into a `view-*` chunk.
- **Open:** Whether to keep `assets` a separate shared chunk (then the test's chunk pattern and its three-chunk bound
  need `assets` and the comment's account of what Study loads) or to change the imports/build so it folds into the
  `view-*` chunk as before. The builder decides; the VER-103 intent (no map-view code before the map opens) must hold.
- **Next:** After the builder's fix is landed and CI reruns on the new head, resume at `np-ship/wp.md` CI step: read
  the run's `tests (tier1)` result (the failing test, plus the other `test_gui_*` browser tests, run with
  `NANOPNP_REQUIRE_BROWSER=1` after `uv run just web`), then continue to item 19.
