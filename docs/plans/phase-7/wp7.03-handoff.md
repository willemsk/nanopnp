# WP7.03 hand-off

**Step.** Implement: items 1 to 6 done and ticked. Item 7, the views, is handed back as `WORKER` (general-purpose on
Sonnet at high effort). Item 8 follows it.

**Done.**

- `0f2c1f2` `feat: one catalogue of units by key suffix and of the solved fields (WP7.03 item 6)`:
  `src/nanopnp/core/quantities.py` and `tests/tier1/test_quantities.py`.
- `ca38b84` `docs: tick WP7.03 item 6`.
- `docs: WP7.03 hand-off, item 7 to a worker`: this note.

**Measured.**

- `tests/tier1/test_quantities.py`: 5 passed; with `tests/tier1/test_layering.py`, 34 passed.

**Decided.**

- `core/quantities.py` holds `Display` beside `DISPLAY`; `plot/data.py` still defines its own copy until item 7
  makes it the catalogue's.
- `Quantity(key, component, label, alias, domain, unit)`, `domain` a `Domain` literal `whole | fluid | run`. A solved
  field's key named without its component (`u_m_s`) takes its own name as label and its row's domain, `fluid`, not
  `run`.
- VER-90's test writes the SI unit of each display kind out itself (`SI_OF_KIND`), the third route for the factors,
  and checks each row's pint text converts to its symbol with factor 1, not only its dimension.
- Item 7's worker is told: `io.variables.SUFFIX_UNITS` stays the seven suffixes it held, read from `UNITS`, so no
  case field gains or loses a unit; `QOI_UNITS` is every unit's kind, as `qoi_rows` takes `shown(unit_of(key))`.

**Open.** None.

**Next.** When the worker's commit has landed: run its checks again,
`uv run pytest tests/tier1/test_quantities.py tests/tier1/test_variables.py tests/tier1/test_figures.py
tests/tier1/test_comsol_golden.py`; read its diff (`git show <sha> --stat`, then the five modules); tick item 7 in
its own commit. A failure: `git revert` the commit and hand back `WORKER` once more, to the next model. Then item
8 in this session (plan, *Implementation details*, item 8), done when `uv run just docs` passes; then `finish.md`.
