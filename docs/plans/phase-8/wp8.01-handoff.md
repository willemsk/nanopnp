# WP8.01 hand-off

## Step

Implement, item 9: the Colab run (D8). Item 8 is ticked. Item 9 has not started: `NANOPNP_COLAB_ADC` is not in
this container's environment. The author saved it after this session started, and a helper inherits the main
session's environment. This helper hands back `BLOCKED`.

## Done

- `e66f636 docs: the trial's second measured run and its results (WP8.01 item 8)`: the second run's Outcome,
  `docs/design/trial/results/container.json` and item 8's tick.
- This note: `docs: WP8.01 hand-off, implement item 9 blocked`.

## Measured

- The second run (`kit.sh`, exit 0): in item 8's second Outcome and the results file.
- C2 on `heatmap`, wheel steps: 18 of 37 timed at about 44 ms and 19 at 121 to 213 ms. On `contour`: 13 at
  42 to 53 ms and 24 at 198 to 328 ms. Measured alone before the run: about 45 ms each.

## Decided

- The slow wheel steps are plotly.js 4.3.1's own redraw, 50 ms after a wheel step (`REDRAWDELAY`, a constant
  in the minified bundle that no option sets). They are not a fault of the trial's own, so they stay as
  measured (RUL-P8.1-8). Item 11's report puts them to the author beside the drag's `MINDRAG` step.
- `colab_t4.py` and `colab.sh` are not written yet. The plan's *Grounding* gives the CLI's facts, but the
  wheel's sha256 is shortened there (`ea7cb8a6…d0b29e`): read the full value from PyPI's JSON for
  `google-colab-cli` 0.8.1 before you pin it.

## Open

None.

## Next

Run `env | grep -c NANOPNP_COLAB_ADC`. If it prints 1, build item 9 in
`docs/plans/phase-8/wp8.01-the-kits-trial.md`: write `.claude/scripts/gui/colab_t4.py` and `colab.sh` as its
*Implementation details* say, freeze the static build, and hand back a `RUN` of `colab.sh` with its log under
`<git dir>`. If it prints 0, and the author does not start a session that holds the secret, item 9 ends as D8
says: the software mark gates alone, and the report names the step at which the route stopped. Then go on to
item 10, the criteria's walk, a `WORKER` of `np-reviewer`.
