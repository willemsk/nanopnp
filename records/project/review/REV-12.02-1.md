---
id: REV-12.02-1
title: "A permittivity file in the working directory is read in place of the case's own"
area: software
severity: low
status: fixed
ruling: 'fixed in WP12.04; older code, left by the code review of WP12.02, 31 December 2026'
---

# REV-12.02-1: a permittivity file of the same name in the working directory is read

*Area:* software. *Severity:* low. *Found:* [the review of WP12.02's build](../../code_reviews/wp12.02-2.md), by reading.

`fitted_permittivity` (`pipeline/checks/unknowns.py`) looks up a relative correction file against the working directory,
while resolution finds it beside the case. Where a case asks for `analyte_force`, a file of the same name in the working
directory can refuse the case, or decide its ions' unknown. WP12.02 mended the same fault for the density's file.

*Recommendation:* take a relative path as holding a fit until resolution finds it, as `fitted_density` does (three
lines).

**Fixed** (WP12.04, 2 January 2027), as recommended; `tests/tier1/physics/test_switches.py` holds it beside the
density's.
