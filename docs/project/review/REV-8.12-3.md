---
id: REV-8.12-3
title: Every write of the results tree is one undo step named "Change of the results"
area: interface
severity: low
status: open
ruling: 'none; found by WP8.12''s K4 walk, failing no criterion; the author chose not to pull it into WP8.12 and asked that it be filed (RUL-8.12-11)'
---

# REV-8.12-3: Every write of the results tree is one undo step named "Change of the results"

*Area:* interface. *Severity:* low. *Found:* WP8.12's item 12, the K4 walk over Analysis
(`docs/design/audit/wp8.12-criteria.md`).

Each write of Analysis's tree that changes `results.yaml` is one step of the history, as RUL-8.12-3 rules, but every
such step carries one name. The *Edit* menu and the undo's notice say "Undo: Change of the results" for a probe
placed as for a plot group deleted, because `src/nanopnp/gui/workbench/history.py` names a step by the files it
changed and calls `results.yaml` "the results", so
a user who undoes several edits cannot tell which one Ctrl+Z takes back next. No WCAG 2.2 criterion fails: the step
is undone as named, and the map, the tree and the tables show what changed.

*Recommendation:* a suite's write names its step, such as "Probe p1 placed" or "Plot group potential deleted", and
the history uses that name in place of the file's. The author did not pull this into WP8.12 (RUL-8.12-11); it waits
for a package that touches the history's names, or the author's call.
