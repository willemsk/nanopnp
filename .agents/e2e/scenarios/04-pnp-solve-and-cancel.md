---
id: 04-pnp-solve-and-cancel
title: Real ePNPNS Solve, Live Progress Streaming, and Cancellation
status: planned
fixtures:
  - .agents/e2e/fixtures/cylindrical-coarse.json
  - .agents/e2e/fixtures/cylindrical-reverse-bias.json
  - .agents/e2e/fixtures/cylindrical-cancel-test.json
references:
  - .agents/e2e/fixtures/cylindrical-coarse.ref.json
  - .agents/e2e/fixtures/cylindrical-reverse-bias.ref.json
---

# Scenario 04: Real ePNPNS Solve, Live Progress Streaming, and Cancellation

## Goal
Exercise the full real NGSolve solver pipeline end-to-end—verifying responsive process-isolated execution, live WebSocket progress telemetry, clean completion on a coarse-mesh fixture, physical sanity and polarity reversal of ionic current, and deterministic mid-run cancellation.

## User Journey
1. Load `cylindrical-coarse.json` via the dev fixture selector and click **Run Simulation** (or equivalent primary solve action).
2. Observe live execution telemetry:
   * Confirm solver status transitions (`idle` -> `running` -> `completed`).
   * Confirm progress indicators, iteration residuals, or live log lines stream over `/ws/events` without freezing the UI or dropping the WebSocket connection.
3. Upon completion (expected in $< 10\,\text{s}$), inspect the reported scalar summary metrics (ionic current, convergence residual, DOF count, runtime) against `cylindrical-coarse.ref.json`.
4. **Sign-inversion sanity check:**
   * Load `cylindrical-reverse-bias.json` via the dev fixture selector, run the solver to completion, and compare ionic current polarity and magnitude band against `cylindrical-reverse-bias.ref.json`.
5. **Deterministic cancellation check (process-isolated solver):**
   * Load `cylindrical-cancel-test.json` (calibrated for $15\text{–}20\,\text{s}$ bounded runtime), and if needed set `[data-testid="dev-step-delay-ms"]` to `500` so solver steps stay cleanly interruptible.
   * Click **Run Simulation**, wait until solver status displays `running`, then click **Cancel**.
   * Confirm the backend terminates the isolated solver subprocess promptly, status transitions cleanly to `cancelled` (never stuck in `running`), and reset `[data-testid="dev-step-delay-ms"]` to `0`.
   * Load `cylindrical-coarse.json` and launch one short follow-up solve to prove new solver worker processes spawn cleanly after cancellation.
6. Capture any stalled UI state, residual formatting issue, or metric mismatch via Comment Mode under `qa-04-pnp-solve-and-cancel`.

## 3-Tier Grading Rubric

### 1. Functional (`FAIL` on violation)
* Forward and reverse solves launch, stream WebSocket updates without dropping the connection, and reach `completed` cleanly with zero HTTP 5xx or console errors.
* Clicking **Cancel** terminates the active `cylindrical-cancel-test.json` worker subprocess cleanly without leaving the UI stuck in `running` or breaking subsequent solves.

### 2. Physical Sanity (`FAIL` on violation)
* Both forward and reverse solves converge with finite residuals (no `NaN` or `Infinity`).
* Reported ionic current obeys the sign convention documented in `cylindrical-coarse.ref.json` (`expected_current_sign`) and falls within `current_nA_range`.
* Reversing voltage bias (`cylindrical-reverse-bias.json`) inverts ionic current polarity cleanly and falls within `cylindrical-reverse-bias.ref.json`'s `current_nA_range`.

### 3. Visual / UX (`WARN` + Comment Mode capture)
* Run/Cancel button states and progress indicators are immediately legible and never flicker or overlap.
* Completion feedback clearly distinguishes stale results from fresh results after switching fixtures or editing parameters.
