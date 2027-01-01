---
title: Run, progress and cancel
case: examples/01-quickstart/quickstart.case.yaml
---
# Run, progress and cancel

A run starts from the study, shows its progress, and ends with a result that agrees with its record. A second one is cancelled half-way, and the queue can run again.

## Walk

1. `serve` it. In Study, *Overview*, press *Run study*, and show the bottom panel. The solve takes 2 to 10 s: read the queue's row while it runs, and wait for `'role=row[name=/^Done 1/]'`.
2. In Study, *Runs*, look at the run and at its convergence.
3. In Analysis, open the bottom panel's *Quantities* tab, and hold each value to `record`.
4. In Continuum, *Mesh*, set *Size scale* to `0.12`, which makes the solve last about 30 s. Before you run, look in Study and in Analysis for how the first result, now of an older model, is told apart.
5. In Study, press *Run study* again. Wait for `'role=row[name=/^Running.*solve/]'`, read the row's stage and continuation step, then press its stop button, `'role=button[name=/^Stop Run/]'`. The row should leave *Running* within a few seconds and read *Dropped*.
6. Set *Size scale* back to `1`, and run once more to the end.

## Hold it to

- **Functional:** both full runs end *Done*; the progress moves; the stopped run leaves the queue's running state within 10 s and never comes back to it; the run after it starts and ends.
- **Physical:** the current, the conductance and each ion's current equal the record to the figures shown; the conductance is positive; the last run records the same current as the first.
- **Look:** the run and stop controls answer at once, and an old result is never shown as if it were the new model's.
