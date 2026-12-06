# WP7.17 hand-off

**Step.** Implement, items 1 to 6 done; item 7's two runs handed back as one `RUN` (Opus 5.5 at high). No pull
request exists yet; the branch was last pushed at `4e725624`.

**Done.**

- `4e725624 docs: the phase's review items placed and its holds closed (WP7.17 item 6)`: the worker's, on Sonnet 5.5.
- `c57d2a3e docs: Item 6: the review items placed and the holds closed, ticked (WP7.17 item 6)`.
- `docs: WP7.17 hand-off, item 6 done, item 7's runs`: this note.

**Measured.**

- Implement before this helper: 1 session, 3 sub-agents, 1.0 agent hours, 0 touches.
- Item 6's worker (Sonnet 5.5): about 0.5 agent hours.
- The close's runs (item 2's `RUN`): 5,951 machine seconds in all.
- `uv run .claude/scripts/decisions.py --check` on `4e725624`: no output, exit 0.

**Decided.**

- RUL-P7.1-7's `open: WP7.17, the close` is dropped with the others, as the worker did: the comparison is BC8's.
- The author, on seeing the comparison, in their words: "Given the differences in tech stack and mesh with COMSOL,
  I would say that ~1% difference is excellent!" Item 7 sets it in the *End-of-phase report*'s comparison line,
  quoted and attributed as the author's reading, beside the numbers; not a verdict and not a tolerance (the
  comparison gates nothing, BC8).
- The drift run's nine files, those that call the `number_stability` fixture or read its golden:
  `tests/tier1/test_idealised_pore.py` and `tests/tier2/test_examples_01_quickstart.py`, `_02_classical`,
  `_02_epnpns`, `_03_iv_sweep`, `_07_pdb_to_charged_run`, `test_exclusion_2wcd_walk.py`, `test_guard_numbers.py`,
  `test_pipeline_2wcd.py`. `test_number_stability_file.py` checks the file's form and is not one.
- The speed-up's legs write `$G/speed-up.json`, `G=<git dir>/wp7.17`, not `docs/project/speed-up.json`; the tube
  leg times the default variant `plain`, the "after"; the "before" is WP7.16's record.

**Open.** None handed back. REV-7.17-1 still waits for its ruling (the ship puts it to the author).

**Next.** Read the `RUN`'s logs: `$G/report-runs.log` (a status and wall time a step), `$G/drift.log` (pytest's
summary, each walk's largest relative drift), `$G/speedup-tube.log`, `$G/speedup-walks.log` and `$G/speed-up.json`.
A step with a non-zero status is classified before anything else. Then run, in the foreground, each under 4
minutes or handed back as a `RUN`: `uv run pytest tests/tier1/test_field_read.py -k ver91`;
`uv run just ledger`, committing `tests/data/ledger.json` if it moved; `uv run pytest
tests/tier2/test_reversal_potential.py -rP --log-level=INFO`. Then write the *End-of-phase report* of
`docs/plans/phase-7/phase-7-library-foundations.md` by the plan's *The report's numbers* table, the comparison's
27 rows from `$G/table.md` (or `uv run python -m nanopnp.validation.paper table ... --markdown`) with the
author's reading above, criteria 2 to 12 answered and the WP7.17 entry as delivered; tick item 7 and commit.
