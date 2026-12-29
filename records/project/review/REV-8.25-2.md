---
id: REV-8.25-2
title: A Marimo server outlives a workbench that is killed rather than shut down
area: interface
severity: medium
status: fixed
ruling: none; WP8.19's item 16, by the launcher that the item recommends
---

# REV-8.25-2: a Marimo server outlives a killed workbench

*Area:* interface. *Severity:* medium. *Found:* the review of WP8.25
([the report](../../code_reviews/wp8.25-2.md), finding 9).

`notebooks.py` starts `marimo edit` in a session of its own (`start_new_session=True`) and ends its group only in the
lifespan's stop. A workbench that is killed or crashes leaves the server and its kernels running on the loopback,
with their token. The console's process ends on its pipe's end of file, but Marimo has no such tie, and its standard
input is closed once the token is read.

*Recommendation:* record each server's process id and port per project in the project's `store/` and end a stale one
at the next start (checking that the id still names a Marimo), or start Marimo under a small launcher that ends it
when its parent's pipe closes. The second needs no state on disk and is the one to try first. Not a small edit, so
not done in the review.

*Fixed:* WP8.19's item 16. Marimo runs under a launcher of the package, which ends its tree and itself once its
standard input closes, as the system closes it with a workbench that was killed.
