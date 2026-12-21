---
id: 03-geometry-and-mesh-inspection
title: 2D/3D Geometry Preview and Mesh Inspection in Three.js
status: planned
fixtures:
  - .agents/e2e/fixtures/cylindrical-coarse.json
references:
  - .agents/e2e/fixtures/cylindrical-coarse.ref.json
---

# Scenario 03: 2D/3D Geometry Preview and Mesh Inspection

## Goal
Verify that the Three.js viewport accurately renders the nanopore geometry and generated NGSolve mesh, supports reliable camera navigation and presets, and exposes meaningful mesh diagnostics and 3D pin anchoring.

## User Journey
1. Load `cylindrical-coarse.json` via the dev fixture selector (`[data-testid="dev-fixture-select"]`).
2. Inspect the initial 2D/3D geometry rendering in the Three.js viewport.
3. Exercise deterministic camera presets and interactive controls:
   * Click `[data-testid="camera-preset-iso"]`, `[data-testid="camera-preset-throat"]`, and `[data-testid="camera-preset-axis"]` to confirm clean framing at each viewpoint.
   * Perform an interactive orbit/zoom drag and click `[data-testid="camera-reset"]` to verify smooth camera recovery.
4. Trigger mesh generation for the coarse fixture and wait for completion.
5. Toggle wireframe / mesh overlay and inspect element quality and node/element count readouts in the UI (and optionally cross-check via `window.__NANOPNP_DEV__.getSceneSummary()` when running in Chrome DevTools MCP).
6. Open Comment Mode (`qa-03-geometry-and-mesh-inspection`) from `[data-testid="camera-preset-throat"]` and place a **Point Pin** directly on the nanopore mesh inside the Three.js viewport to verify both visual mesh quality and 3D raycast anchoring (`hit_object_name`, `world_xyz`, and non-blank WebGL compositing in `captures/01-annotated.png`).

## 3-Tier Grading Rubric

### 1. Functional (`FAIL` on violation)
* Geometry and mesh render inside the WebGL canvas with zero WebGL context loss, shader compilation errors, or console errors.
* Camera presets, interactive orbit/zoom, and camera reset respond cleanly without locking up the page.
* Mesh generation completes cleanly and updates the viewport buffer.
* Comment Mode freeze capture renders the Three.js viewport cleanly (same-task `render()->drawImage`, never blank) and populates 3D raycast metadata on the viewport pin.

### 2. Physical Sanity (`FAIL` on violation)
* Visible geometry matches the cylindrical nanopore proportions (pore radius vs. membrane thickness, symmetric reservoirs, no inverted or detached membrane walls).
* Reported mesh node count falls within `[expected_mesh_nodes_min, expected_mesh_nodes_max]` from `cylindrical-coarse.ref.json`.
* Mesh shows sensible local refinement near the pore throat / charged surfaces without obvious degenerate spikes.

### 3. Visual / UX (`WARN` + Comment Mode capture)
* Default and preset camera framing centers the pore clearly with comfortable padding.
* Lighting, clipping planes, and wireframe contrast make the pore interior easy to inspect.
* No z-fighting, flickering overlays, or unreadable axis/scale indicators.
