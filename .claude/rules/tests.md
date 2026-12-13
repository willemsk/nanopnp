---
paths:
  - "tests/**"
---

## Testing

A test's directory (`tests/tier{1,2,3,4}/`) determines its tier (§7.1).

| Tier | Content | Runtime | When |
|---|---|---|---|
| 1 | Unit and property tests (VER-01 … VER-11) | seconds | every push |
| 2 | Analytic benchmarks (VER-12 … VER-22) | minutes | every push |
| 3 | Cross-implementation comparison (VAL-01 … VAL-06, VAL-16, VAL-17) | hours | nightly, recorded not gated |
| 4 | Experimental reproduction (VAL-07 … VAL-14) | hours | before a tagged release |

- **Test scope (§7.1; §8.2.13 N1):** Write tests only for physics and numerics, core mechanisms,
  and licence/architecture guards (CON-10, CON-12, VER-61, VER-65, VER-79, and no forbidden backend
  imports). Keep a thin smoke test for each public entry point, and test refusals only when they
  enforce a numerical or physical gate.
- **Naming:** Make every new test's name (or first line) state the silent failure it catches—for
  example, `test_ver03_ion_wall_function_check_values`.
- **Identifiers:** Include a requirement identifier in a test name only when the requirement covers
  physics, numerics, or a core mechanism; code review verifies the remaining requirements (§7.1;
  N3).
- **Regression discipline:** Never relax an existing tolerance or weaken a kept test.
- **Debugging order:** Fix Tier 2 failures before investigating a Tier 3 discrepancy.
- **Offline execution:** Tests must require neither network access nor a COMSOL licence. Tier 3
  tests read archived reference data only.
