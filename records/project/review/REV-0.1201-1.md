---
id: REV-0.1201-1
title: Prepare does not list which biological assemblies a databank entry has
area: interface
severity: low
status: deferred
ruling: 'none; the last part of REV-8.19-9''s sixth point, left out of WP0.1201 by its scope (RUL-0.1201-1). Owned by Phase 9, with REV-8.19-4'
---

# REV-0.1201-1: the assemblies of a databank entry are not listed

Owner: Phase 9, which holds the structure pipeline's loose ends and REV-8.19-4, on the source of a fetch.

*Biological assembly* in Molecular's Prepare takes a number (`src/nanopnp/gui/workbench/suites/molecular/form.py:fetch`), and
nothing says which numbers the entry has. A user who types one that it lacks learns so from the refusal of the fetch.
`src/nanopnp/structure/fetch.py` builds the file's address from the number and asks the databank for nothing else.

*Recommendation:* read the entry's assemblies from the databank as its identifier is typed, under the setting that allows a
fetch, or from the file once it is fetched, and offer them as a choice. The first asks another host for one thing more
(CON-15), so it is the round's to settle.
