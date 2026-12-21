---
id: 01-boot-and-case-load
title: App Boot, Schema Fetch, and Initial Case Load
status: planned # Flip to `active` once Phase 3 fixtures are committed
fixtures:
  - .agents/e2e/fixtures/cylindrical-coarse.json
references:
  - .agents/e2e/fixtures/cylindrical-coarse.ref.json
---

# Scenario 01: App Boot, Schema Fetch, and Initial Case Load

## Goal
Verify that the `nanopnp` web GUI boots cleanly, connects to the FastAPI backend and WebSocket stream, loads schema-driven controls, and opens a canonical fixture case without errors.

## User Journey
1. Navigate to `<target_url>/?author=nanopnp-qa` on a fresh `1440x900` viewport.
2. Observe initial load:
   * Confirm the main workspace shell, parameter panel, and Three.js viewport mount cleanly.
   * Confirm there is no stuck loading spinner, blank canvas, or error toast.
3. Inspect the default loaded case parameters (geometry, electrolyte, applied bias) to verify schema-driven inputs display readable labels and physical units.
4. Load `cylindrical-coarse.json` using the dev fixture picker (`[data-testid="dev-fixture-select"]` + `[data-testid="dev-fixture-load"]`)—avoiding native OS file dialogs.
5. Verify the UI updates to match the fixture's nominal parameters (pore radius, membrane thickness, bulk concentration, and applied voltage).
6. Open Comment Mode (`Ctrl+Shift+K` or `[data-testid="comment-mode-toggle"]`), verify `[data-testid="comment-author-badge"]` shows `nanopnp-qa`, start session `qa-01-boot-and-case-load`, and file one baseline **Capture View** (plus additional captures for any layout or functional defect encountered).

## 3-Tier Grading Rubric

### 1. Functional (`FAIL` on violation)
* Page renders with HTTP 200 and WebSocket `/ws/events` connects cleanly.
* Zero uncaught JavaScript errors, zero `console.error` entries, and zero HTTP 5xx responses.
* Loading `cylindrical-coarse.json` succeeds and populates all parameter sections accurately.

### 2. Physical Sanity (`FAIL` on violation)
* Displayed fixture values match `cylindrical-coarse.ref.json` (`pore_radius_nm`, `membrane_thickness_nm`, `applied_voltage_mV`, `bulk_concentration_mM`) with consistent units (no $\times 10^3$ unit mismatch between $\text{mV}$ and $\text{V}$ or $\text{nm}$ and $\text{m}$).
* No `NaN`, `undefined`, or impossible negative geometric dimensions appear in the loaded form.

### 3. Visual / UX (`WARN` + Comment Mode capture)
* Workspace panels align cleanly at `1440x900` with no horizontal overflow or clipped parameter labels.
* Three.js canvas occupies its full container with visible contrast and crisp controls.
* Comment Mode pill and dev strip are unobtrusive and do not cover primary action buttons.
