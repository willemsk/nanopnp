---
id: REV-7.18-3
title: VER-93 and VER-47 require two tests of input refusals that the test scope rules out
area: process
severity: low
status: fixed
ruling: 'found by the review of pull request 700, [wp7.18](../../code_reviews/wp7.18.md), finding 11; §7.1''s NOTE on the test scope (N1); RUL-7.17-4: fixed in the close of Phase 7; fixed by WP7.17''s item 5'
---

# REV-7.18-3: VER-93 and VER-47 require two tests of input refusals that the test scope rules out

Found by the review of WP7.18 ([wp7.18](../../code_reviews/wp7.18.md), finding 11). VER-93 (c)'s two schema-refusal
cases (`tests/tier1/test_names.py:202`: `{phi: 1x}` and `{phi: V, p: V}`) and the VER-47 test that other identifiers
are refused (`tests/tier1/test_case_schema.py:383`) test input refusals, which §8.2.13 N1 rules out. The text of
VER-93 and of VER-47 names them, so they stay while the clauses say so.

*Recommendation:* keep them for now. At the next amendment of VER-93, drop "a value that is no name and two keys of
one value by the schema" from (c), together with those two cases.

**Fixed** at WP7.17's item 5 (RUL-7.17-4): `test_ver93_c_a_name_no_name_or_held_twice_is_refused_by_the_schema` and its
two cases are gone, and VER-93 (c) no longer names "a value that is no name and two keys of one value by the schema";
its other cases stay. VER-47's test of another identifier stays: it guards the case file's provenance, the schema
identifier a document is read and upgraded under (§5.3.1's NOTE on the schema's identifier), which is a core mechanism
in the test scope rather than an input refusal.
