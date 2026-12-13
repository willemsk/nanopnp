---
id: REV-8.11-2
title: Project.results.problems is silent for a run entry whose study has no run or does not exist
area: interface
severity: low
status: fixed
ruling: 'found by the review of WP8.11 (finding 6), left to the author because problems lists only what §5.3.5 and D6 name; the reviewer recommends a problem for an unindexed study only; the author pulled it in after the review and it is fixed as recommended, with §5.3.5 and VER-109 (a) amended'
---

# REV-8.11-2: A run entry naming a study with no run, or no study, gives no problem

*Area:* interface. *Severity:* low. *Found:* the review of WP8.11
([the report](../../code_reviews/wp8.11.md), finding 6, `src/nanopnp/api/project/results.py:271`).

For a run entry whose study has no run, or that the project does not index, `ProjectResults.problems` reports
nothing, and `values` then says the entry "reads no run yet". A study not yet run is a normal state of a results
file; a study the project does not index is a mistake the author would want named.

*Recommendation:* report a problem for an entry naming a study the project does not index, none for a study not yet
run, and amend §5.3.5's sentence on the results' own problems.

*Fixed* as recommended, on the author's pull-in. `ProjectResults.problems` lists a run entry naming a study the
project does not index as one problem, naming the study, and gives none for a run entry following a study not yet
run. §5.3.5's sentence on the results' own problems and VER-109 (a) say so, and two Tier 1 tests of
`tests/tier1/test_project_results.py` check both cases.
