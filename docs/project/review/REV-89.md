---
id: REV-89
title: The shard partition test ignores collection errors and recollects the tree on every commit
area: verification
severity: low
status: fixed
ruling: '[WP44](../../plans/phase-4/wp44-simplify-the-loop.md)'
---

# REV-89 — The shard partition test ignores collection errors and recollects the tree on every commit

*Area:* verification. *Severity:* low. *Found:* WP44 review (`/code-review xhigh`).

`tests/tier1/test_pull_request_shards.py` collects the whole `tests/` tree three times in subprocesses on every commit-hook run (about 8 s wall) and ignores each return code, so a collection error shrinks the compared sets and the test still passes; `tier1 | tier2 == (tier1 or tier2)` is close to a tautology of marker algebra.

**Fixed.** The author's ruling, taken on the recommendation: `test_l3_the_marker_shards_partition_the_selection_with_no_overlap` now collects twice, in parallel, instead of three times: the selection must collect with return code 0 and hold both tiers, and `tier1 and tier2` must collect nothing (exit code 5). A collection error fails the test instead of shrinking the sets.
