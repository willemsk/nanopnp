---
id: REV-8.28-5
title: A run asking for an output only a sweep gives is refused after its solve
area: pipeline
severity: low
status: fixed
ruling: none; WP8.19's item 18, at the start of a run rather than where the case is resolved
---

# REV-8.28-5: a run asking for an output only a sweep gives is refused after its solve

*Area:* pipeline. *Severity:* low. *Found:* WP8.28's review of part 2
([the report](../../code_reviews/wp8.28-3.md)), by reading, in older code.

`outputs:` is checked for a word that one run cannot give, such as `mesh_error` or `rectification`, only by the
quantities' stage (`_check_selection`, `src/nanopnp/post/stage.py`). A run keys and builds each stage as it reaches it
(`src/nanopnp/pipeline/run.py`), so a case that asks for such a word is refused only after its solve, which may have
taken hours. *Before the run* refuses it in the workbench, as this review fixed, but `nanopnp run` and a queued run do
not ask it.

*Recommendation:* check `outputs:` where the case is resolved. Taken by the main session under the author's delegation of 22 December 2026.

*Fixed:* WP8.19's item 18. A run whose walk reaches the quantities refuses such a word before its first stage, by the
stage's own check. The case itself is not refused, since a sweep's base case holds these words.
