# WP7.05 hand-off

## Step

Implement, first helper (Opus 5.5 at high): items 1 to 3 are done and ticked; item 3, the compaction checkpoint,
ends this helper. The branch was restarted from `origin/main` at `1e35866`; this hand-back lands with the lease of
the plan's last push, `d1108a7`.

## Done

- `bc8d30b` `refactor: one walk over an expression's tree, its arithmetic in ops (WP7.05 item 1)`
- `f2acbb2` `docs: tick WP7.05 item 1`
- `01c9e2d` `feat: definitions over a solved run, checked once and read on arrays (WP7.05 item 2)`
- `0c44ef6` `docs: tick WP7.05 item 2`
- `f00515b` `docs: tick WP7.05 item 3, the compaction checkpoint`
- `docs: WP7.05 hand-off, implement item 3`: this note.

## Measured

- 2.2 s: `tests/tier1/test_definitions.py`, parts (a) to (d), 4 tests.
- 101 s: `tests/tier1/test_variables.py`, `test_models.py` and `test_error_base.py`, 34 tests, on item 1.

## Decided

- `io/expressions.py`'s signatures differ from the plan's sketch, not its decisions: `parse(text, site)` returns an
  `Expression` (text, tree, names); `walk(expression, env, ops, site)`; `Site.unknown(name)` returns the
  sentence, which the walk raises through `Fault.problem`, so VER-88 (c) reads every raise; `order(uses, site)`
  raises `site.cycle(names)`. `Value(magnitude, unit)` holds root units; `root`, `in_unit`, `quantity`,
  `registry`, `units_read`, `EXACT` are public there. `io.variables` re-exports its old names through `__all__`.
- A unit's exponent is a fraction in the walk (`_exponent`): a float within 10⁻¹² of a fraction of denominator at
  most 1000 is taken as it. Without it `(c*a**3)**(1/3)` had no dimension that `mol**(1/3)` declares, as pint
  parses that exponent as a `Fraction`. Case variables gain this too; no resolved number moves.
- `Definitions` is a frozen dataclass; `check` and `for_fields` build it through `_checked`, which takes the
  hidden names, the binding of a symbol to `(key, component)` and the sentences. A constant entry is evaluated
  from its exact value, not by the array walk.
- The library's `j_<symbol>` entries are made in item 2 from any `(n, 2)` key `j_<species>_A_m2`. Until item 4
  adds `Unit("_A_m2", …)` to `core/quantities.py:UNITS`, such a key reads as dimensionless and the entry's check
  refuses: item 4 must add the row before any fields file holds the key.
- `post/definitions.py:_DENSITY_SENTENCE`'s comment names
  `knowledge/06-numerics-fem/the-sampled-current-density-at-a-wall.md`: item 6 writes the concept at that path.

## Open

None.

## Next

The main session lands this hand-back with `just land <log> --lease d1108a7c460bef43a8e52a30dafea851922c97e8`.
Then a fresh builder runs `/np-implement wp 7.05` and starts item 4: the `_A_m2` row of
`src/nanopnp/core/quantities.py:UNITS`, `current_densities` in `src/nanopnp/post/qoi.py` and its sampling in
`src/nanopnp/post/export.py:fields_of`, checked with

```bash
uv run pytest tests/tier1/test_quantities.py tests/tier1/test_field_export.py tests/tier1/test_analysis.py tests/tier1/test_figures.py
```

No pull request is open for the package; item 6's helper opens it after the last item, by `finish.md`.
