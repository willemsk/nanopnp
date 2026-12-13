---
id: REV-6.17-2
title: Three of the program's own terms state no analytic case and read unverified
area: verification
severity: medium
status: fixed
ruling: 'RUL-6.17-2: ruled, every term states its case; deferred by WP6.17''s plan (D6) to Phase 7''s ledger package, WP7.12 (FR-45; §8.2.53 BC9), which writes a case for each; no shipped term reads unverified at Phase 7''s close (its criterion 8)'
---

# REV-6.17-2: Three of the program's own terms state no analytic case and read unverified

Left by [WP6.17's plan](../../plans/phase-6/wp6.17-the-installed-packages.md), D6. The author ruled that every
term states the case that verifies it (RUL-6.17-2). The plan took as a term's case a test whose reference is a
closed form, a manufactured solution or a published value, which assembles the term's own function and fails if
the term is left out. By that rule three of the 18 records of the shipped models state none.

- **Variable density** (NUM-04), in force in `epnp-ns` by default. VER-18's manufactured solution holds every
  coefficient constant (`validation/mms.py:constant_coefficients` refuses one that varies), so its density does
  not vary along the flow. VER-80's `guard-constant-density` is a stored number, not a reference.
- **Dielectric decrement** and **Dielectric-gradient force** (PHY-23), off by default. VER-82 checks their
  composition in Tier 1 and VER-80's `guard-dielectric` stores a number; no test with a reference sets
  `physics.dielectric_gradient_forces`.

From WP6.17 a default run's manifest therefore lists `Variable density` as `unverified`, and a run with PHY-23's
switch lists its two terms so. The mark refuses nothing (FR-45).

Two cases the plan did give are close calls. `Corrections` (PHY-10) states VER-03, which checks the law's values
against the published ones; no closed form checks a solve whose coefficients vary in space. `No corrections`
states VER-17, the classical closed form at 1 M.

*Recommendation:* Phase 7's ledger package writes a manufactured solution with a density that varies with the
concentration, and one with PHY-23's switch on and a permittivity that varies, and names them in the three
records; it decides there whether `Corrections` needs a solve of its own.

**Fixed** by WP7.12 ([plan](../../plans/phase-7/wp7.12-the-verification-ledger.md), D4 to D6). `Variable density`
states VER-18, whose second manufactured solution varies the density with the concentration. `Dielectric
decrement` and `Dielectric-gradient force` state VER-98, a manufactured solution with PHY-23's switch on and the
permittivity's fit varying, its concentrations held to second order (RUL-7.12-2). `Corrections` states VER-99, a
solve with the five fits of `willems2020_nacl` and the wall distance, in `epnp-ns` and `pnp` (RUL-7.12-3). No
shipped term reads unverified.
