---
id: REV-8.12-5
title: In an exported project, a sweep's members still name the original project's runs
area: provenance
severity: medium
status: open
ruling: 'none; found by the review of WP8.12 (finding 7), left to the author because §5.3.5 states that an export copies each sweep''s records unchanged, so the fix moves a ruling; the behaviour predates WP8.12 (WP8.11''s runs_of)'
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
