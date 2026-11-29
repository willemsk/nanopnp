---
id: REV-78
title: The threads flag re-lists the thread variables and writes the environment for good
area: interface
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-78 — The threads flag re-lists the thread variables and writes the environment for good

*Area:* interface. *Severity:* low. *Found:* PR #91 (WP42 review pass).

**Measured.** `cli/__init__.py` names the three variables that `sweep/run.py` defines as `THREAD_VARIABLES`, sets them permanently, works only before NumPy or NGSolve is imported, and `nanopnp -vv run c.yaml -v` collapses verbosity to 1.

**Fixed.** The author ruled both fixes (WP42): the `--threads` branch imports `THREAD_VARIABLES` from `sweep/run.py` inside the branch (a top-level import would load the sweep on every invocation), and the subcommand's `-v` has its own destination, summed with the top-level count, so `-vv env -v` is three levels (`test_cr4_verbosity_given_before_and_after_the_subcommand_adds_up`). The item's remedy was already in place (the subparser defaulted to SUPPRESS); the collapse was the shared `dest`. The environment is still written for the life of the process, which is the CLI's own.
