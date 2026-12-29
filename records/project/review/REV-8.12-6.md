---
id: REV-8.12-6
title: A comparison named shown blocks the tree's shown run
area: interface
severity: low
status: fixed
ruling: 'RUL-8.12-13; found by the review of WP8.12 (finding 3, the part left after eca5571), left to the author because reserving the id moved §5.3.5''s rule that a comparison takes its file''s stem; fixed at WP8.12''s item 21'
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

*Resolution (WP8.12's item 21; RUL-8.12-13):* `api/project/results.py:_taken` reads a comparison file `shown.yaml` in
as `shown-comparison` (then `-2`, `-3`), and `ProjectResults.read` renames a held entry `shown` that is no run so,
with its map group and each group naming it; each rename is a warning in the log. Analysis never makes an entry
`shown` from a run's or a sweep's folder. VER-112 (b) reads both in, and the defaults then write the shown run.
