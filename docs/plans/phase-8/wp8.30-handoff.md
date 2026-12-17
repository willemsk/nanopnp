# WP8.30 hand-off, implement item 3

- **Step:** Implement. Items 2 and 3 are ticked; item 3's compaction checkpoint ends this stretch. Item 4 is next.
- **Done:** `81218e1 chore: the before measure, median 931 s (WP8.30 item 2)`; `e557d28 docs: tick WP8.30 item 2`;
  `3550ec9 docs: tick WP8.30 item 3, compaction checkpoint`.
- **Measured:** Item 2's Outcome in the plan holds every number: CI run 50072258545 on `db800ee`, `tests (tier1)`
  913, 1224 and 931 s (median 931 s), the Playwright install step 38, 31 and 52 s (median 38 s), and attempt 1's 30
  slowest tests. `tests/tier1/test_error_base.py`, `test_layering.py` and `test_public_api.py`: 38 passed in 30 s.
- **Decided:** Pushing is allowed again: item 2's three attempts have ended, so this land may cancel nothing that
  matters. Item 17 measures five fresh attempts of its own head, so run 50072258545 is not read again.
- **Open:** None.
- **Next:** Start item 4 from the plan's *Implementation details*, *Item 4, the hook*: edit
  `web/src/platform/server.ts` (a pending counter around `listing`, `read`, `arrays`, `send` and `upload`, read by
  `server.pending()`) and `web/src/main.tsx` (`saveArmed`, and `pending` in `nanopnp.state()`), cite RUL-8.30-1 with
  `uv run .claude/scripts/clause.py RUL-8.30-1`, then run `uv run just web` and
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_states_charged.py`. The next stretch runs on Opus 5.5
  at high.
