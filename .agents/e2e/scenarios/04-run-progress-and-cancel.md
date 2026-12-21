---
id: 04-run-progress-and-cancel
title: A run through the queue, its progress, and a cancel
status: planned # Becomes active once Comment Mode and the guard hook exist (docs/plans/sessions/dev-tooling-and-qa.md, D1 and D5)
project:
  import: examples/01-quickstart/quickstart.case.yaml
  as: quickstart
---

# Scenario 04: run, progress and cancel

## Goal

A run starts from the study, shows its progress, ends with a result the record agrees with, can be cancelled mid-way,
and leaves the queue able to run again.

## Journey

1. Import the quickstart and start a server on it.
2. In Study, start the study's run. Watch the queue's status line and Study › Runs: the run's states, its progress in
   rungs (WB-23) and its convergence view (WB-45). The solve takes about 9 s.
3. When it ends, read its current and conductance in Analysis's *Quantities* and compare them with the run's record
   under `runs/<study>/<run>/`.
4. In Continuum › Mesh, lower the global size scale until a solve takes 20 to 40 s (the package that activates this
   scenario calibrates the value once and records it here), and start the run again.
5. While it shows as running, cancel it. Check that the queue marks it cancelled promptly and never leaves it running,
   then start a run of the original mesh and let it finish.
6. File each stalled state, flicker or mismatch in Comment Mode.

## Rubric

- **Functional (`FAIL`):** both full runs finish; progress updates without a dropped stream; the cancel ends the run
  and the queue says so; the run after the cancel starts and finishes; no console error, page error or 5xx.
- **Physical sanity (`FAIL`):** the current and conductance are finite and equal the record to the figures shown;
  `G = I/V_bias > 0` (NUM-24's NOTE, VER-17), with `bias_V` read as PHY-09 defines it.
- **Look and use (`WARN`):** the run and cancel controls show their state at once; a fresh result is never confused
  with a stale one after the mesh changes.
