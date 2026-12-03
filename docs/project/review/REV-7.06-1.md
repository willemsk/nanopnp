---
id: REV-7.06-1
title: No screen asks for the 3D scene of the deployed charge or of chi, which a test of VER-60 alone draws
area: interface
severity: low
status: deferred
ruling: 'deferred by WP7.06''s plan (D9) to WP7.07''s sweep of dead code (R10); RUL-7.06-1 moves the scene''s data into the library, and VER-60 names the files the render child writes'
---

# REV-7.06-1: No screen asks for the 3D scene of the deployed charge or of chi, which a test of VER-60 alone draws

Left by [WP7.06's plan](../../plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md), D9. Found while the
plan grounded the move of the 3D scenes (RUL-7.06-1), on the code at `078128e`:

- `gui/render.py:_worker` calls `render_charge` for a `ChargeRequest` whose `elements` is false. The workbench
  sends one request of that kind, `ChargeRequest(run=..., elements=True)` in `gui/web/meso_tools.py`, which
  `render_charge_elements` serves: the meso suite draws the deployed charge on its (r, z) canvas, element by
  element.
- So `render_charge`, its `RenderedCharge` and the files `viewer/charge.*` and `viewer/chi.*` are reached by
  `tests/tier1/test_gui_render.py` alone. VER-60 names them: "The render child draws the coefficient the solve
  assembles, to `viewer/charge.*` and `viewer/chi.*`".

WP7.06 moves the scene's data into the library as `post.scenes.coefficient_scene`, as ruled, and keeps
`render_charge` and its test.

**Deferred** to WP7.07, whose sweep of dead code (R10) decides, with the author where VER-60's sentence moves:
the shell's `render_charge` and its request without `elements` go, the library's scene staying for a notebook and
for Phase 8's views, or they stay until Phase 8's rebuild gives the scene a screen.
