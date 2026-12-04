WP7.12: the verification ledger (FR-45; PHY-10; PHY-23; NUM-04; VER-18; VER-98; VER-99; RUL-7.12-1 to RUL-7.12-3;
REV-6.17-2). The [plan](../docs/plans/phase-7/wp7.12-the-verification-ledger.md) records the work.

- **Added** (documentation): the reference page *Terms, their cases and the verification ledger* lists each
  registered model's terms with their clause and case, each shipped correction's fitted properties and each steric
  form with theirs, and each case with its test, what it measures, the error or order measured and the limit it
  must stay within, with the commit and the platform it was recorded on. A term or correction with no case reads
  *unverified*.
- **Added** (verification): `tests/data/ledger.json` holds each measuring test's error or order and its limit. On
  Linux each such test compares its value with the stored one within a tenth, and a measurement the file lacks
  fails everywhere; `uv run just ledger` records the file again, and is refused under CI.
- **Added** (verification): VER-98 proves PHY-23's dielectric decrement and dielectric-gradient force on a
  manufactured solution with the permittivity's fit varying. The potential and the flow converge at third order,
  the concentrations at second, as the decrement's drift takes the potential's second derivatives (PHY-23's
  NOTE). VER-99 proves the five corrections of `willems2020_nacl` and the wall distance in a solve, at third
  order.
- **Changed** (provenance): `Variable density` states VER-18, the dielectric terms VER-98, and `Corrections` VER-99
  in `epnp-ns` and `pnp`. No shipped term reads `unverified` in a run's manifest. No stored key or result moves.
