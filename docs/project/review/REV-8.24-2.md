---
id: REV-8.24-2
title: Analysis's table titles are worded as phrases where a plain noun would do
area: interface
severity: low
status: open
ruling: 'none; the author''s note on WP8.24''s round 3, the card differences: worded plainly in a language polishing package, not yet planned'
---

# REV-8.24-2: table titles worded as phrases where a plain noun would do

*Area:* interface. *Severity:* low. *Found:* WP8.24's digest, round 3, the card `differences`
([the record](../../design/reviews/2026-12-18-analysis.md)).

The author kept the card and wrote: "The subtitles have the typical Claude phrasing again: For example, \"How they
differ\" --> \"Differences\", or something simple. We will tackle these later in a language polishing package." As
built in WP8.24's item 10, a comparison's form titles its two tables *How they differ* and *How their numbers differ*
(`gui/workbench/suites/analysis.py`, the `ComparisonNode` branch), and the digest's card title read "How two runs'
numbers differ". The word "again" makes it a rule beyond this screen: a title in the workbench names its contents
with a plain noun or a short noun phrase (*Differences*, *Quantities*), not a clause.

WP8.14's digest, round 3, extends the rule to legends and names
([the record](../../design/reviews/2026-12-20-molecular.md)). On the card `frames` the author pinned the key of *Net
charge against pH*: "Legends are too verbose (again a general remarknon how you name things, features, and titles)".
WP8.14 shortened that key (*Frames*, *Mean*, *Range*, *At the case's pH*, *Groups' pKa*); the rest of the workbench's
legends, the names of its features and its titles are this item's, under the same rule: a key's entry, a feature's
name and a title each say what they name in the fewest plain words.

*Recommendation:* a language polishing package, added by `/np-plan amend 8` once the author asks for it, that walks
every suite's section and table titles, the plots' keys, the glossary and the digests' card titles against that
rule, renames them, and then folds the rule into `docs/design/workbench.md` and the GUI reviewer's checklist
(RUL-p801-5).
