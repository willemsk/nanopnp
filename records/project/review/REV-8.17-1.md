---
id: REV-8.17-1
title: A project made by another program in a used folder shows what the server held for the earlier one
area: interface
severity: medium
status: fixed
ruling: none; WP8.19's item 13, as recommended
---

# REV-8.17-1: a project made by another program in a used folder shows what the server held for the earlier one

*Area:* interface. *Severity:* medium. *Found:* WP8.17's review of part 3 ([the report](../../code_reviews/wp8.17-4.md),
finding 6), in `src/nanopnp/gui/workbench/frame.py`, `open_project`. The code is older than the package, and the finding
was read, not run.

A project made in the folder by another program, then opened in the workbench, still shows what the server held for the
earlier project there. §5.3.5 covers only a project that the workbench makes (RUL-8.17-7).

*Recommendation:* write an identity into the project file when a project is made, and compare it at each opening.

*Fixed:* WP8.19's item 13. A project's file holds an identity, written as the project is made and anew in an export; a
project opened where the server held one of another identity is opened only once the earlier one's solves have ended
and all held for the folder is forgotten. A file without the key opens as before.
