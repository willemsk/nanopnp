---
id: REV-8.11-1
title: A following entry of the results file can resolve to a run that stopped before its solve
area: interface
severity: medium
status: open
ruling: 'found by the review of WP8.11 (finding 4), left to the author because which runs an entry may follow is D6 and a sentence of §5.3.5; the reviewer recommends following the newest run that reached its quantities'
---

# REV-8.11-1: A following entry resolves to a run that stopped before its solve

*Area:* interface. *Severity:* medium. *Found:* the review of WP8.11
([the report](../../code_reviews/wp8.11.md), finding 4, `src/nanopnp/api/project/results.py:290`).

`ProjectRuns.newest_first` lists each run with a record, including a walk that stopped before its solve. A run entry
that follows its study then resolves to that run, `ProjectResults.values` raises the `fields(write=True)` error raw,
and `problems` says nothing. VER-109 (a) names the followed run as "the run solved last".

*Recommendation:* follow the newest run that reached its quantities, as `StudyModel.runs` filters, and amend the
sentence of §5.3.5 that names `ProjectRuns.newest_first`. Failing that, report an unsolved run as a problem of
`problems` and raise its error as `ProjectError`.
