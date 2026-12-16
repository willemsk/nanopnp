---
id: REV-8.12-5
title: In an exported project, a sweep's members still name the original project's runs
area: provenance
severity: medium
status: fixed
ruling: 'RUL-8.12-12; found by the review of WP8.12 (finding 7), left to the author because §5.3.5 stated that an export copies each sweep''s records unchanged, so the fix moved a ruling; the behaviour predates WP8.12 (WP8.11''s runs_of); fixed at WP8.12''s item 20'
---

# REV-8.12-5: In an exported project, a sweep's members still name the original project's runs

*Area:* provenance. *Severity:* medium. *Found:* the review of WP8.12
([the report](../../code_reviews/wp8.12-2.md), finding 7, `src/nanopnp/api/project/transfer.py:272`).

A sweep's member records keep the absolute `directory` they were written with, and `export` copies the `sweeps/`
folder with `shutil.copytree`, unchanged. In the copy, a sweep therefore reads the original project's runs while the
original exists, and a point picked in Analysis is refused as a folder outside the project once it does not, or when
the copy is opened elsewhere (WB-61). The runs' own cases are already rewritten into the copy at export
(`_moved_case`, RUL-8.12-8); the sweep's members are not.

*Recommendation:* a chore that rewrites each member's directory into the copy at export, as `_moved_case` does for a
run's case, and reads an absolute member directory under the recorded project folder from the sweep's own project,
with §5.3.5's sentence on an export's sweep records amended in the same commit.

*Resolution (WP8.12's item 20; RUL-8.12-12):* `api/project/transfer.py:_moved_sweeps` names each member's run folder
at its place in the copy, in its member record and its sweep's `dataset.json`, where the copy holds that run.
`api/project/runs.py:ProjectRuns.member` reads an absolute member folder ending in `runs/<folder>/<run>` as the
project's own run of that place where it holds a run record, so a moved project's sweep reads its own runs too;
`ProjectResults.runs_of`, Analysis's points, its `global` plot and the run choices read through it. VER-112 (e)
exports a sweep and moves the copy, the first copy gone.
