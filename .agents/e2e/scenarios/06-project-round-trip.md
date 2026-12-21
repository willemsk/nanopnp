---
id: 06-project-round-trip
title: Quit, reopen, and a run's resolved case reproduced by the CLI
status: planned # Becomes active once Comment Mode and the guard hook exist (docs/plans/sessions/dev-tooling-and-qa.md, D1 and D5)
project:
  import: examples/01-quickstart/quickstart.case.yaml
  as: round-trip
---

# Scenario 06: project round trip

## Goal

A project's edits, layout and runs survive quitting and reopening, and a run's resolved case file reproduces its
quantities from the command line (FR-25, WB-11).

## Journey

1. Import the quickstart as `round-trip` and start a server on it.
2. Change a few values (a concentration in Physics › Electrolyte, the bias in Study › Study setup), resize or fold a
   panel, and run the study to its end.
3. Quit from the workbench and check that the server exits. Start a server on the same folder again.
4. Check that every changed value, its indicator, the count, the layout (WB-13) and the finished run are as they were.
5. Run the finished run's resolved case file from `runs/<study>/<run>/` with `uv run nanopnp run`, with
   `NANOPNP_STORE` set to a folder inside the run folder, and compare its current and conductance with the recorded ones.
6. File each value, layout or result that did not survive, in Comment Mode.

## Rubric

- **Functional (`FAIL`):** the project reopens without a refusal; the CLI runs the resolved case without one; no
  console error, page error or 5xx.
- **Physical sanity (`FAIL`):** every changed value is restored exactly, with no unit drift; the CLI's quantities equal
  the recorded ones.
- **Look and use (`WARN`):** the changed-value indicators and the run's result read the same after reopening; nothing
  suggests a stale result is fresh.
