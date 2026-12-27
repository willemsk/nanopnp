---
id: REV-8.31-1
title: A moved project whose runs folder is linked elsewhere opens its runs against the old folder
area: provenance
severity: low
status: fixed
ruling: none; WP8.19's item 18, as recommended
---

# REV-8.31-1: a moved project whose runs folder is linked elsewhere opens its runs against the old folder

*Area:* provenance. *Severity:* low. *Found:* WP8.31's review
([the report](../../code_reviews/wp8.31-2.md), finding 12).

A project that is moved while its `runs/` is linked to another place is judged correctly for stale runs, since
`ProjectRuns` moves a recorded case's inputs itself. The other callers of `read_run`
(`src/nanopnp/pipeline/run.py:_moved_case`) do not: `open_run`, `Session.read`, `gui/render.py` and
`validation/runs.py` read such a run's inputs at the old folder. A probe confirmed that `open_run` then refuses, naming
the file missing there. From the code alone, where the old folder still stands (a project copied by hand), its files
are read with no warning.

One narrower case also remains in the stale check itself: with `store/` linked elsewhere as well as `runs/`, a moved
project's run whose models all stand outside the project still reads stale.

*Recommendation:* a chore that moves `ProjectRuns._earlier` beside `read_run`, which then takes the project's folder
from each caller that knows it. It changes `read_run`'s signature and its callers, so it is more than a small edit.

*Fixed:* WP8.19's item 18. The reader of a run takes the project's folder from a caller that knows it, and otherwise
finds the project above the path given for the run, before it follows a link. Every reader then takes the inputs from
the moved project, as the stale check does, and so does an export. With `store/` linked too, the folder where the
project stood is read from the case's own recorded path.
