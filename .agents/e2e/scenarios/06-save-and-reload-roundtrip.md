---
id: 06-save-and-reload-roundtrip
title: Case Save, Browser Reload, and Dev-Server Recovery Round-Trip
status: planned
fixtures:
  - .agents/e2e/fixtures/cylindrical-coarse.json
references:
  - .agents/e2e/fixtures/cylindrical-coarse.ref.json
---

# Scenario 06: Case Save, Browser Reload, and Dev-Server Recovery Round-Trip

## Goal
Verify that user modifications survive saving/exporting and re-importing without silent data loss or schema corruption, and that reloading the browser cleanly restores the workspace without relying on OS file dialogs.

## User Journey
1. Load `cylindrical-coarse.json` via the dev fixture selector.
2. Make a distinct, easily verifiable set of valid edits (e.g., rename the case title/description, set pore radius to $2.5\,\text{nm}$, and set applied voltage to $+75\,\text{mV}$).
3. Open the **Export Case JSON** modal (`[data-testid="case-export-json-open"]`) and capture the exported JSON payload from `[data-testid="case-export-json-output"]` (or copy it via `[data-testid="case-export-json-copy"]`).
4. Reset the backend via `[data-testid="dev-reset-backend"]` and perform a full browser reload so the workspace returns to the clean default case.
5. Open the **Import Case JSON** modal (`[data-testid="case-import-json-open"]`), paste the exported JSON into `[data-testid="case-import-json-input"]`, and click `[data-testid="case-import-json-apply"]`.
6. Verify every edited field—and untouched nested fields like electrolyte species, surface charge, and solver tolerances—round-tripped identically.
7. *(Optional manual check when testing hot reload directly against `nanopnp dev`):* Touch a backend Python file to trigger `uvicorn --reload` and confirm the `"Backend restarted"` toast appears and unsaved frontend edits re-sync cleanly without data loss.
8. File any discrepancies or UX rough edges in Comment Mode under `qa-06-save-and-reload-roundtrip`.

## 3-Tier Grading Rubric

### 1. Functional (`FAIL` on violation)
* Export produces valid JSON conforming to the `nanopnp` Pydantic v2 case schema.
* Re-importing the exported case after a full reset + browser reload succeeds with zero validation errors, console errors, or HTTP 4xx/5xx responses.

### 2. Physical Sanity (`FAIL` on violation)
* Every modified numerical value ($2.5\,\text{nm}$, $+75\,\text{mV}$) and all untouched nested physical parameters match the pre-export values exactly (no rounding loss, unit conversion drift, or dropped species).

### 3. Visual / UX (`WARN` + Comment Mode capture)
* Export/Import confirmation and dirty/clean indicators accurately reflect whether unsaved edits remain.
* Re-importing a saved case resets or clearly marks prior simulation results as stale so old plots are never confused with the newly loaded case.
