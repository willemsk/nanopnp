---
id: REV-7.14-1
title: VER-88 (e) does not read the keyword texts of the gate error classes
area: verification
severity: low
status: fixed
ruling: none; the plan's D4 fixes the reading sites, and a change extends them
---

# REV-7.14-1: VER-88 (e) does not read the keyword texts of the gate error classes

Found at WP7.14's review ([report](../../code_reviews/wp7.14.md), finding 2, the checker's part). The gate error
classes take their texts as keyword arguments (`criterion`, `measured`, `threshold`, `where`, `gate`, `quantity`,
`detail`, `location`), and `validation/errors.py:_raise_text` reads only positional argument 0. A break of the
semicolon, modal or code rule in such a text is not found. The review scanned every error raise's keyword texts once
and fixed the two texts and the one `quantity` it found (`geometry/region.py`, `geometry/shapes.py`,
`charge/stage.py`); a later text can break a rule unseen.

*Recommendation:* have `text_findings` read these keyword fields for the semicolon, modal and code rules only, because
they are fragments by design and the capital, full-stop and length rules do not fit them. That needs a rule subset per
reading site, its synthetic cases in `tests/tier1/test_error_base.py` and a sentence in D4's list of reading sites, so
it is more than a small edit and the author's call.

**Fixed** at WP7.14's ship, `fix: VER-88 (e) reads the gate error classes' keyword texts (REV-7.14-1)`: at a call of
one of the package's error classes, `text_findings` reads each keyword `criterion`, `measured`, `threshold`, `where`,
`gate`, `quantity`, `detail` and `location` for the semicolon, modal and code rules alone (`FRAGMENT_KEYWORDS`,
`FRAGMENT_RULES`). The synthetic package of `tests/tier1/test_error_base.py` finds one break of each at its line, and
a passing fragment by none. On `src/nanopnp` the extended check found nothing (VER-88 (e)).
