# Nanopnp E2E Coarse-Mesh Fixtures & Reference Bounds

This directory holds lightweight, committed `nanopnp` case fixtures and their CLI-generated physical reference summaries used by `.agents/e2e/scenarios/*.md` and surfaced in the dev UI via `/api/dev/fixtures`.

## Design Rules
1. **Real Solver, Fast Runtime:** Fixtures must run the **real** NGSolve ePNPNS solver—never mocks—using coarse meshes calibrated so canonical solves complete in **under 8 seconds** on a standard developer laptop.
2. **Deterministic Cancellation Target:** Because fast coarse solves can finish faster than an LLM computer-use turn ($2\text{–}5\,\text{s}$), cancellation testing uses a dedicated bounded fixture (`cylindrical-cancel-test.json`) and/or the dev-only solver step delay (`dev-step-delay-ms`) rather than ad-hoc mesh coarsening/refinement.
3. **Anchored Physical Sanity:** Every solvable fixture is paired with a `<fixture>.ref.json` generated directly from the verified CLI solver (`nanopnp` core) so the `Physical Sanity` rubric tier grades UI readouts against concrete bounds rather than guesswork.
4. **Wide-Enough Tolerances:** Bounds are derived from actual CLI solver extrema with generous padding (e.g., $\pm 15\,\text{mV}$ on potential bounds, wide order-of-magnitude/factor bands on current) to catch genuine regressions (wrong sign, factor-of-10 unit error, NaN/Inf, broken BC) without flaking on minor mesher version differences.

---

## Electrokinetic Conventions (Recorded Explicitly in `*.ref.json`)

To prevent false-positive `physics` failures during QA reviews, every `.ref.json` explicitly declares:
* **Voltage & Current Sign Convention:**
  * Applied bias is defined as $\Delta V = V_{\text{cis}} - V_{\text{trans}}$.
  * Ionic current $I > 0$ corresponds to **net positive charge flowing from `cis` to `trans`** under $\Delta V > 0$.
  * Reversing $\Delta V$ to $-\Delta V$ must invert the sign of $I$.
* **Surface Charge Regime (`surface_charge_regime`):**
  * `"uncharged"` ($\sigma = 0\,\text{mC/m}^2$): Ohmic baseline where $\phi$ stays bounded near $[V_{\text{trans}}, V_{\text{cis}}]$ and transitions monotonically along the centerline.
  * `"charged"` ($\sigma \ne 0\,\text{mC/m}^2$): Electrical double layer (EDL) and Donnan potential wells allow $\phi$ near charged walls to extend significantly outside $[V_{\text{trans}}, V_{\text{cis}}]$ and may produce non-monotonic centerline potential profiles at pore entrances. Potential bounds in `.ref.json` are therefore always computed directly from the CLI solver's actual $(\phi_{\min}, \phi_{\max})$ with padding.

---

## Planned Fixture Inventory

| Fixture File | Reference File | Regime & Purpose | Target Runtime |
| :--- | :--- | :--- | :--- |
| `cylindrical-coarse.json` | `cylindrical-coarse.ref.json` | Canonical axisymmetric/3D cylindrical nanopore, uncharged ($\sigma = 0$) or weakly charged baseline (declared in `.ref.json`), $100\,\text{mM}$ KCl, $\Delta V = +100\,\text{mV}$. | $< 8\,\text{s}$ |
| `cylindrical-reverse-bias.json` | `cylindrical-reverse-bias.ref.json` | Same geometry and charge regime at $\Delta V = -100\,\text{mV}$ to verify ionic current sign inversion and reversed potential gradient. | $< 8\,\text{s}$ |
| `cylindrical-cancel-test.json` | *(none required)* | Slightly denser bounded mesh with a hard iteration cap calibrated to run $\sim 15\text{–}20\,\text{s}$ (preventing OOM/hangs) specifically for reliable mid-run cancellation in Scenario 04. | $15\text{–}20\,\text{s}$ |
| `invalid-schema-sample.json` | *(none)* | Deliberately malformed case (negative pore radius, non-positive bulk concentration, out-of-range voltage) to exercise backend `422` validation on case load in Scenario 02. | N/A |

---

## Reference Summary JSON Schema (`*.ref.json`)

```json
{
  "schema_version": "1.1",
  "fixture": "cylindrical-coarse.json",
  "generated_by": "python -m nanopnp.dev.generate_e2e_refs",
  "generated_at": "2026-12-21T00:00:00Z",
  "conventions": {
    "voltage_definition": "V_cis - V_trans",
    "positive_current_direction": "net positive charge from cis to trans"
  },
  "geometry": {
    "pore_radius_nm": 2.0,
    "membrane_thickness_nm": 10.0,
    "expected_mesh_nodes_min": 500,
    "expected_mesh_nodes_max": 15000
  },
  "physics": {
    "surface_charge_regime": "uncharged",
    "surface_charge_mC_m2": 0.0,
    "applied_voltage_mV": 100.0,
    "bulk_concentration_mM": 100.0,
    "expected_current_sign": "positive",
    "current_nA_range": [0.05, 5.0],
    "potential_mV_range": [-15.0, 115.0],
    "expect_monotonic_centerline_potential": true,
    "concentration_mM_min": 0.0,
    "concentration_mM_max": 2000.0,
    "require_finite_fields": true
  }
}
```

*(Note: For a charged-wall fixture where $\sigma \ne 0$, `generate_e2e_refs` computes `potential_mV_range` directly from $[\phi_{\min}^{\text{CLI}} - 15, \phi_{\max}^{\text{CLI}} + 15]\,\text{mV}$ and sets `expect_monotonic_centerline_potential: false` if Donnan entrance wells occur.)*

## Regenerating Reference Bounds
When intentional physics or discretization changes shift coarse-mesh outputs, regenerate reference summaries from the verified Python backend and commit the updated `.ref.json` alongside the solver change:

```bash
python -m nanopnp.dev.generate_e2e_refs .agents/e2e/fixtures/
```
