---
id: REV-8.12-6
title: A comparison named shown blocks the tree's shown run
area: interface
severity: low
status: open
ruling: 'none; found by the review of WP8.12 (finding 3, the part left after eca5571), left to the author because reserving the id moves §5.3.5''s rule that a comparison takes its file''s stem'
---

# REV-8.12-6: A comparison named shown blocks the tree's shown run

*Area:* interface. *Severity:* low. *Found:* the review of WP8.12
([the report](../../code_reviews/wp8.12-2.md), finding 3, `src/nanopnp/api/project/results.py:345`).

A comparison takes its file's stem as its id (§5.3.5), so a project holding `comparisons/shown.yaml` reads into the
results file an entry `shown` that is no run. Since `eca5571`, the tree reads and its defaults are logged and left
unwritten, rather than the tree refused on every read. What remains: the tree has no shown run, and setting one
(the Analysis suite's `show`, from the tree or from Study) refuses in words, because the comparison holds the id the
shown run takes.

*Recommendation:* reserve `shown` as an id, renaming such a comparison at its first read (for example to
`shown-comparison`) with a message, and amend §5.3.5's rule on a comparison's id in the same commit; or leave it, as
a project would have to name a comparison `shown` by hand.
