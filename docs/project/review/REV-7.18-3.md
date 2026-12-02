---
id: REV-7.18-3
title: VER-93 and VER-47 require two tests of input refusals that the test scope rules out
area: process
severity: low
status: open
ruling: found by the review of pull request 700, [wp7.18](../../code_reviews/wp7.18.md), finding 11; §7.1's NOTE on the test scope (N1)
---

# REV-7.18-3: VER-93 and VER-47 require two tests of input refusals that the test scope rules out

Found by the review of WP7.18 ([wp7.18](../../code_reviews/wp7.18.md), finding 11). VER-93 (c)'s two schema-refusal
cases (`tests/tier1/test_names.py:202`: `{phi: 1x}` and `{phi: V, p: V}`) and the VER-47 test that other identifiers
are refused (`tests/tier1/test_case_schema.py:383`) test input refusals, which §8.2.13 N1 rules out. The text of
VER-93 and of VER-47 names them, so they stay while the clauses say so.

*Recommendation:* keep them for now. At the next amendment of VER-93, drop "a value that is no name and two keys of
one value by the schema" from (c), together with those two cases.
