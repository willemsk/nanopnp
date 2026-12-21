---
id: 05-results-and-physical-sanity
title: Results, fields, cuts and probes, and the bias comparison
status: planned # Becomes active once Comment Mode and the guard hook exist (docs/plans/sessions/dev-tooling-and-qa.md, D1 and D5)
states:
  - solved
---

# Scenario 05: results and physical sanity

## Goal

A scientist reads a solved run's quantities and fields, places cuts and probes, and compares two biases, and every
number on screen agrees with the record and with the specification's signs.

## Journey

1. Start a server on `solved` and open Analysis.
2. Read the run's quantities in the *Quantities* tab and compare each with its record under `runs/<study>/<run>/`.
3. Show the potential, each ion's concentration and the other fields offered, one at a time, on the field map. Change
   the colour scale and range.
4. Click the map to place the axial cut and a probe; type a position to move them; read the cut chart and the probe's
   row (the third live link of `docs/design/workbench.md`).
5. Open comparison `tube-bias` and read the two runs, at 0.05 V and −0.05 V, side by side.
6. Pin a point on the field map in Comment Mode as the checkpoint, and file each finding.

## Rubric

- **Functional (`FAIL`):** each field draws; the cut and the probe follow clicks and typed positions; the comparison
  opens both runs; no console error, page error or 5xx.
- **Physical sanity (`FAIL`):** every value is finite; concentrations are never negative; each quantity equals the
  record to the figures shown; the current changes sign between the two biases and `G = I/V_bias > 0` at both
  (NUM-24's NOTE, VER-17); the potential at the cis boundary is 0 and at the trans boundary `bias_V` (PHY-09).
- **Look and use (`WARN`):** colour bars, ticks and units are legible and do not collide; the colour map shows the
  gradient inside the pore; the cut chart's axes carry quantities and units.
