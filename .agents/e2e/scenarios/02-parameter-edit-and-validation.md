---
id: 02-parameter-edit-and-validation
title: Parameter Editing, Validation Errors, and Dirty State
status: planned # Flip to `active` once Phase 3 fixtures are committed
fixtures:
  - .agents/e2e/fixtures/cylindrical-coarse.json
  - .agents/e2e/fixtures/invalid-schema-sample.json
references:
  - .agents/e2e/fixtures/cylindrical-coarse.ref.json
---

# Scenario 02: Parameter Editing, Validation Errors, and Dirty State

## Goal
Verify that interactive parameter editing updates the live case model, rejects unphysical manual edits and malformed fixture payloads gracefully with clear inline validation messages, and recovers cleanly when valid values are restored.

## User Journey
1. Boot the app and load `cylindrical-coarse.json` via the dev fixture selector.
2. Edit a valid geometric parameter (e.g., change pore radius from $2.0\,\text{nm}$ to $3.0\,\text{nm}$) and a valid bias voltage (e.g., change $+100\,\text{mV}$ to $+150\,\text{mV}$).
3. Observe whether the UI reflects modified/unsaved state and updates any live preview (geometry or summary badges).
4. **Interactive invalid inputs:** Deliberately enter unphysical inputs one at a time:
   * Set pore radius to `-1.0` (negative radius).
   * Set bulk electrolyte concentration to `0` or `-50`.
   * Clear a required numeric field or enter non-numeric text (`abc`) if the input allows it.
5. Attempt to trigger a mesh build or solve while an invalid input is active; confirm the UI blocks execution or displays a clear validation error without crashing.
6. **Malformed case load check:** Attempt to load `invalid-schema-sample.json` via the dev fixture selector (which routes through Pydantic v2 validation and returns HTTP `422`). Confirm the UI surfaces structured field-level validation errors without crashing or blanking the workspace.
7. Reload `cylindrical-coarse.json` (or restore valid values manually) and confirm all validation warnings clear and actions re-enable.
8. Capture any confusing validation message, broken focus state, or silent failure in Comment Mode under session `qa-02-parameter-edit-and-validation`.

## 3-Tier Grading Rubric

### 1. Functional (`FAIL` on violation)
* Valid edits persist in UI state without resetting unexpectedly while typing.
* Both manual invalid inputs and loading `invalid-schema-sample.json` are rejected cleanly (client validation or structured backend `422` handled gracefully—never an unhandled `500` or blank crash screen).
* Restoring valid values clears error states and restores run eligibility.

### 2. Physical Sanity (`FAIL` on violation)
* Unphysical inputs (negative pore radius, non-positive concentration) are never silently accepted or passed to the solver as valid geometry/physics.
* Parameter units remain consistent before and after edits.

### 3. Visual / UX (`WARN` + Comment Mode capture)
* Validation error messages clearly identify *which* field failed and *why* (including valid bounds).
* Error banners or inline hints do not shift layout destructively or obscure the offending input box.
