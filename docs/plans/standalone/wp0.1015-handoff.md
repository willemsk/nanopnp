# WP0.1015 hand-off

- **Step:** Plan, reviewed and fixed. The build has not started.
- **Done:** `docs: WP0.1015 implementation plan, review fixes`, the commit that holds this note.
- **Measured:**
  - The browser suite on CI: 334 functions, 3,027 s; the 65 that stay 527 s, the 269 that move 2,500 s.
  - `fresh()` in the spike: 0.1 to 0.5 s a test, the tests in order and shuffled.
  - Seven states built twice: 568 of 570 reads agree by VER-122 (c)'s outline; `analysis/tree` of two states differs by its run ids.
- **Decided:** The ten findings were fixed with no new ruling; `docs/code_reviews/wp0.1015.md` holds each one's outcome.
  The component tests' estimate rose from about a minute to a minute and a half, which D3 and the In brief say.
- **Open:** None.
- **Next:** The main session lands this commit, ticks the *Fresh-context review* box of pull request 1015 and makes it
  ready. After the author merges it, and WP8.28 has merged, `/np-carry wp 0.1015` starts at item 1 of
  `docs/plans/standalone/wp0.1015-browser-tests-to-component-tests.md`.
