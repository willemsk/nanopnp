---
id: REV-7.05-2
title: A definition's array evaluation can refuse an expression the check passed, where a computed float exponent differs by an ulp from its exact value
area: numerics
severity: low
status: fixed
ruling: 'pulled into WP7.05''s ship at the author''s word; fixed in `ab4bfa9`: `ArrayOps` carries each constant subexpression''s exact value, so evaluation takes its units from the check; reviewed in [wp7.05-2](../../code_reviews/wp7.05-2.md)'
---

# REV-7.05-2: A definition's array evaluation can refuse an expression the check passed

Left by [WP7.05's review](../../code_reviews/wp7.05.md), finding 8. §3.1's NOTE on a definition over a solved run
says that evaluation refuses nothing the check passed. The check (`CheckOps`) walks a constant subexpression exactly,
in fractions; the array walk (`ArrayOps`) computes it in floats. A unit exponent that is computed, whose denominator
is above 1000 and that differs from its exact value by an ulp, gives the two walks different units:
`a**(0.1111*3) + a**0.3333` passes the check, since both exponents are 3333/10000, and `evaluate` raises
"different dimensions", because `0.1111*3` is `0.33330000000000004` in floats. Confirmed at the review. The
float fallback `Fraction(repr(x))` of finding 2 closes the literal case, not this one.

A wider snap of a float to a fraction (denominators to 10^6 in place of 10^3) closes this case and opens another, a
decimal literal of large denominator that lies near a smaller fraction, so it is not a small edit. No shipped
definition and no test expression has such an exponent.

**Recommendation.** The array walk takes each node's unit from the check, not from its own float arithmetic: either
`ArrayOps` carries a constant subexpression's exact value, or `Definitions` records the checked unit of each entry
and `evaluate` skips the dimension test. Pin it with a VER-92 (b)-style test: every expression the check passes
evaluates without a refusal. Resolve it in Phase 8's tree, which evaluates on `Definitions.at`, or in WP7.11 if that
package touches `post/definitions.py` first; the author rules which.
