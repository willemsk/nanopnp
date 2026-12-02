# WP7.04 hand-off

## Step

Implement, done: items 1 to 7 are built, ticked and committed; PR #692 is open against `main`. Next is the ship.

## Done

- `7ef80b5` `feat: a run's fields file is written by the library under nanopnp/solved-fields/v0.8 (WP7.04 item 5)`
- `78152d2` `test: example 01's fields read between nodes equal the solver's own values (WP7.04 item 6)`
- `698ee3d` `docs: WP7.04's changelog note, the read's concept and the records (WP7.04 item 7)`
- `docs: WP7.04 hand-off, implement done`: this note.

Items 1 to 4: `3b789f6`, `01153aa`, `875bbd0`, `fa1ed22`.

## Measured

- Item 5's checks, 62 tests in 14 s on 4 workers: `test_field_read.py`, `test_analysis.py`, `test_gui_render.py`,
  `test_figures.py`, `test_source_conventions.py`, `test_field_export.py`.
- Item 6: the Tier 2 test in 9 s on a cached run; misses φ 6.9 × 10⁻¹⁶, c 1.8 × 10⁻¹⁵, p 1.7 × 10⁻¹⁶ of the
  field's largest nodal magnitude.
- Largest read miss on VER-91's mesh: 5.0 × 10⁻¹⁵ (order 2), 5.5 × 10⁻¹⁵ (logarithmic), 9.5 × 10⁻¹⁵ and
  1.1 × 10⁻¹⁴ (order 3, both branches). 10⁶ points located and read: 1.2 s, one thread.
- `uv run just docs`: green, 23 s.

## Decided

- The header's per-field model is `FieldEntry(domain, order, logarithmic)`, beside `FieldsHeader`; both public in
  `post/fields.py`. The reader also refuses arrays its header does not name, or lacks.
- `SolutionFields` now refuses a field held by both node sets, as the header keys a field once.
- `RenderedFields` keeps only `path`: nothing read its `solve` or `quantities`. `render_fields` keeps its deferred
  imports, as its neighbours do.
- Item 5 touched `gui/` without changing a screen (the worker's file path alone), so no `/np-gui render` ran.
- The plan's summary, the phase plan's row and `current.md` are written as delivered; the ship brings them up to
  date with its review.

## Open

None.

## Next

`/np-ship wp 7.04` on PR #692 (`.claude/skills/np-ship/SKILL.md`), Sonnet 5.5 at medium effort; the review runs
the `/code-review` hunt in the main session.
