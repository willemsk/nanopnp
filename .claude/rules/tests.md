---
paths:
  - "tests/**"
---

## Testing

A test's directory, `tests/tier{1,2,3,4}/`, decides its tier (§7.1).

| Tier | Content | Runtime | When |
|---|---|---|---|
| 1 | Unit and property tests (VER-01 … VER-11) | seconds | every push |
| 2 | Analytic benchmarks (VER-12 … VER-22) | minutes | every push |
| 3 | Cross-implementation comparison (VAL-01 … VAL-06, VAL-16, VAL-17) | hours | nightly, recorded not gated |
| 4 | Experimental reproduction (VAL-07 … VAL-14) | hours | before a tagged release |

- **The test scope** (§7.1; §8.2.13 N1): write a test only for physics and numerics, core
  mechanisms, and the licence and architecture guards (CON-10, CON-12, VER-61, VER-65, VER-79, no
  backend import). Each entry point keeps a thin smoke test. Test a refusal only where it is a
  numerical or physical gate.
- A new test's name or first line says which silent failure it catches, for example
  `test_ver03_ion_wall_function_check_values`.
- Name a requirement identifier in a test only where the requirement is physics, numerics or a core
  mechanism; review verifies the others (§7.1; N3).
- No tolerance is slackened and no kept test is weakened.
- Fix Tier 2 before you chase a Tier 3 discrepancy.
- Tests use no network and no COMSOL licence. Tier 3 reads archived reference data.
