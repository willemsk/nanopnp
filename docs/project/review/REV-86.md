---
id: REV-86
title: ci.yml repeats the steps of the platforms job in the full-matrix job
area: process
severity: low
status: fixed
ruling: '[WP43](../../plans/phase-4/wp43-development-loop.md)'
---

# REV-86 — ci.yml repeats the steps of the platforms job in the full-matrix job

*Area:* process. *Severity:* low. *Found:* WP43 review (`/code-review xhigh`).

The `platforms` and `full-matrix` jobs share about 45 lines of near-identical steps, and
`full-matrix` sets `WALKS_ONLY: "false"` and keeps the `walks=(...)` branch that can therefore never
run there. A later change to one job's steps is easily missed in the other.

**Fixed.** The shared steps are the composite action `.github/actions/tier12`, which `platforms` and `full-matrix` both use; the dead `WALKS_ONLY` branch no longer exists in the full matrix (its `walks-only` input defaults to false).
