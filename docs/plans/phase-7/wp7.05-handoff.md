# WP7.05 hand-off

## Step

Implement, second helper (Opus 5.5 at high): items 4 to 6 are done and ticked; the implement step is finished and
the package's pull request is open. Next is the ship.

## Done

- `00cb439` `feat: each ion's current density sampled with a run's fields (WP7.05 item 4)`
- `ee4952f` `docs: tick WP7.05 item 4`
- `3354902` `feat: RunData reads a run's record, fields and definitions through api (WP7.05 item 5)`
- `7c668a4` `docs: tick WP7.05 item 5`
- `b94d3b2` `docs: the records of the definitions (WP7.05 item 6)`
- `af5120d` `docs: tick WP7.05 item 6`
- `docs: WP7.05 hand-off, implement item 6`: this note.

## Measured

- 1.64 × 10⁻⁴ (Na⁺) and 1.75 × 10⁻⁴ (Cl⁻): the sampled axial current density summed over `z = 0` of the walked test
  pore, 4,000 midpoints, against the recorded current, relative; stabilisation none.
- 5.2 s: `test_quantities.py`, `test_field_export.py`, `test_analysis.py`, `test_figures.py`, 44 tests, 4 workers.
- 43 s: `test_analysis.py`, `test_gui_render.py`, `test_layering.py`, `test_public_api.py`, `test_results.py`, 46 tests,
  4 workers; `test_results.py` alone, 4 tests, 1.2 s.
- 21 s: `uv run just docs`, strict, passed.

## Decided

- `RunData` keeps the record's numbers private, `_numbers()`; the plan's member table is otherwise as built.
- `AnalysisModel.fields` caches `RunData.fields()`'s result, `None` included, by path, modification time and the
  record's solve hash.
- `render_fields` imports `RunData` inside the function, as the module's other imports of the library are.
- `test_results.py` adds a test the plan's parts do not list: a fields file written without the current densities
  reads as not written and `fields(write=True)` writes it again (D9's sentence).

## Open

None.

## Next

The main session lands this hand-back with `just land <log>`. Then a fresh shipper runs `/np-ship wp 7.05` on the
package's pull request, #696 (`feat: WP7.05 — definitions over a solved run`), from `.claude/skills/np-ship/SKILL.md`; the
ship deletes this note in its commit after the review.
