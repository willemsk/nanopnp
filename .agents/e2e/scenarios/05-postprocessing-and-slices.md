---
id: 05-postprocessing-and-slices
title: Post-Processing Field Visualization, Colorbars, and 1D/2D Plots
status: planned
fixtures:
  - .agents/e2e/fixtures/cylindrical-coarse.json
references:
  - .agents/e2e/fixtures/cylindrical-coarse.ref.json
---

# Scenario 05: Post-Processing Field Visualization, Colorbars, and 1D/2D Plots

## Goal
Verify that binary `ArrayBuffer` field data streams cleanly from FastAPI to Three.js and plotting components, allowing a scientist to inspect electrostatic potential $\phi$, ion concentrations $c_i$, and line/slice profiles accurately.

## User Journey
1. Load `cylindrical-coarse.json` via the dev fixture selector and run the solver to completion.
2. Switch to the post-processing / results view.
3. Cycle through available field quantities:
   * Electrostatic potential ($\phi$).
   * Cation and anion concentrations ($c_+$, $c_-$).
   * Electric field / velocity or flux magnitude (if exposed).
4. Adjust visualization controls (e.g., colormap selection, slice plane position or axisymmetric cut, auto-scale vs. manual min/max range).
5. Inspect any 1D centerline profile plots (e.g., $\phi(z)$ or $c_i(z)$ along the pore axis) and verify axis titles, units, and hover tooltips.
6. Open Comment Mode (`qa-05-postprocessing-and-slices`) and file a **Point Pin** on the rendered field visualization confirming colormap readability and noting any rendering/label issues.

## 3-Tier Grading Rubric

### 1. Functional (`FAIL` on violation)
* Binary field fetches succeed with zero decoding errors, `ArrayBuffer` length mismatches, or WebGL texture/attribute errors.
* Switching between fields and moving slice planes updates the viewport smoothly without crashing or leaking errors.

### 2. Physical Sanity (`FAIL` on violation)
* Displayed electrostatic potential bounds fall within `potential_mV_range` from `cylindrical-coarse.ref.json` (which accounts for the fixture's `surface_charge_regime`) and vary smoothly between the two biased reservoirs across the pore.
* Ion concentrations are strictly non-negative ($\ge 0$) and stay within `[concentration_mM_min, concentration_mM_max]` without `NaN` holes or black unmapped artifacts.
* If `expect_monotonic_centerline_potential` is `true` in `cylindrical-coarse.ref.json` (uncharged ohmic baseline), the centerline $\phi(z)$ transitions monotonically across the membrane; if `false` (charged wall with Donnan entrance wells), $\phi(z)$ remains smooth, finite, and physically consistent with wall polarity.

### 3. Visual / UX (`WARN` + Comment Mode capture)
* Colorbar ticks, scientific notation, and physical units are sharp, readable, and do not collide.
* Colormap contrast clearly reveals gradients inside the pore throat rather than washing out into a single flat color.
* 1D plot legends, axes, and tooltips remain legible and stay within their containers.
