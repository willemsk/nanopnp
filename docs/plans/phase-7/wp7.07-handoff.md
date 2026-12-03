# WP7.07 hand-off

## Step

Implement, first helper (Opus 5.5 at high): items 1 to 5 of
[the plan](wp7.07-the-librarys-shape.md) are done and ticked; the compaction checkpoint, item 5, ends this helper.
Items 6 to 9 remain.

## Done

- `003b8d1` refactor: no stage builds its upstream (item 1).
- `afee689` feat: one registry shape, `core.registry.Registry` (item 2).
- `eddec34` refactor: the seven registries with a door on one shape (item 3).
- `ca718de` refactor: the charge forms, correction forms and stages on one shape (item 4).
- A tick commit after each, and `ed6fdb6` for item 5.

## Measured

- Each item's done-criterion test files pass in the foreground; each commit passed the commit hook's Tier 1.
- 7 refusal cases and 2 key cases added to `tests/tier1/test_stage_conformance.py`; 17 tests in the new
  `tests/tier1/test_registry.py`; 8 added to `tests/tier1/test_extensions.py` (D5's guard and one per door).

## Decided

- `Registry` has `remove` and `items` beside D4's members: `scoped()` restores a removed entry, and the outputs,
  the stages and the correction forms iterate their entries.
- `pipeline.checks.selected_values(document, registry)` reads each path's value, a list's one by one;
  `check_document` and `pipeline.case._extensions` share it.
- `check_document`'s refusal is one text for every registry, so the stabilisation's FR-25 sentence and the
  outputs' "not selectable" wording are gone; the solver's NUM-21 reason stays.
- The solve stage requires `charge` where the case supplies `inputs.charge` or `inputs.eps_r`: it built one
  there before, and the walk always selects `charge` for such a case.
- `core.stages.walk_order()` stays, returning `STAGES.order()`; `registered_stages()` is now
  `core.stages.descriptions()`. `STAGES.register(name, StageEntry(description, target, ...))` is the stage
  call, which `validation.modularity._stage_registrations` and `docs/scripts/architecture.py` read.
- The correction forms' row of `EXTENSION_POINTS` is now a `registry` read by `call:register`; the `assign`
  mode of `_members` is gone.
- `Registrar.API_VERSION` is unchanged: every door keeps its signature and the records it takes.
- `docs/project/modularity.md` still names `register_model` (line 258) and `registered_stabilisations()`
  (line 468): item 9 edits that page.

## Open

None.

## Next

Start item 6: read *Item 6, `api/project/`* of `docs/plans/phase-7/wp7.07-the-librarys-shape.md`, then
`src/nanopnp/api/project.py`, and build `src/nanopnp/api/project/` as `.claude/skills/np-implement/wp.md` says.
