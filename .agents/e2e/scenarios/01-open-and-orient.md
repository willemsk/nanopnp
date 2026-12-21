---
id: 01-open-and-orient
title: Start page, opening a project, and each suite drawing
status: planned # Becomes active once Comment Mode and the guard hook exist (docs/plans/sessions/dev-tooling-and-qa.md, D1 and D5)
states:
  - empty
  - uncharged
---

# Scenario 01: open and orient

## Goal

A scientist starting the workbench finds where to begin, opens a project, and can move through every suite without an
error, a blank view or a stuck state.

## Journey

1. Start a server on `empty` and open its ready address. Read the start page: what it offers, and whether a newcomer
   would know what to do next.
2. Stop it, start a server on `uncharged`, and open it. Wait for the page to be ready.
3. Visit each suite from the activity bar (Molecular, Meso, Continuum, Physics, Study, Analysis). In each, choose every
   tool row of the open item and let its views draw.
4. Open the changed-value count and the glossary once each (WB-28, WB-25).
5. File one whole-view capture of the frame as the scenario's baseline, and a capture for each finding.

## Rubric

- **Functional (`FAIL`):** the page becomes ready; every tool row draws its form and views; no console error, no page
  error, no 5xx; the event stream stays connected.
- **Physical sanity (`FAIL`):** every value shown carries a unit, and no value reads `NaN`, `undefined` or empty where a
  number belongs.
- **Look and use (`WARN`):** at 1440 × 900 no panel overflows or clips its labels; views fill their areas; the
  Comment Mode pill covers no control.
