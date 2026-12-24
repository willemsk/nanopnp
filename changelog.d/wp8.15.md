WP8.15: the performance package (FR-27, FR-31; IF-09; QR-13; VER-124, new; WB-23, WB-146, WB-147; the Phase 8 plan's
criteria 6, 7, 14 and 16; RUL-8.15-1 to RUL-8.15-4; REV-8.15-1, REV-8.28-3). In software every map meets its speed
lines. The speed on a graphics card is not measured: one attempt was refused, and REV-258 stays open for a later chore. The
[plan](../docs/plans/phase-8/wp8.15-the-performance-package.md) records the work, and
[the audit](../docs/design/audit/wp8.15.json) the measures.

- **Added**: to the store, the file `cleaned`, written by each clean-up that removes an entry. `nanopnp gui` reads it
  each second, so that *Before the run*, the project map and every suite's tools follow a store cleaned from a terminal
  or a second window.
- **Added**: in `nanopnp gui`, the setting *Notice files deleted from the store by hand*, off by default, which also looks
  through the store's folders every 5 s.
- **Added**: to the plugin interface, still version 0, `rest` and `wake` of a view's handle, by which a view that draws on
  a graphics context gives its memory up and takes it back, and the arrays held as an optional argument of
  `server.arrays`.
- **Changed**: in `nanopnp gui`, a map or a 3D view is sent only the arrays that changed: a probe on a mesh of
  108,052 triangles reads 1,159 bytes, where it read 2.3 MB.
- **Changed**: a map keeps the drawing of each layer that did not change and frees the memory of the others, and draws a
  density or a charge map as one image. A click on Meso's *Charge map* is typically drawn in 0.1 s without a graphics
  card, where it took 0.5 s.
- **Changed**: at most eight maps, 3D views and molecules keep their graphics memory. Past eight, the hidden one shown
  longest ago gives it up and is drawn again when shown, with its camera.
- **Changed**: *Points* and the form of *Sweep* show a large sweep's points at once, and say *not known yet* until what
  each builds is worked out. *Run sweep* and *Write cluster script* wait for it.
- **Changed**: a large project opens and answers sooner. With 1,000 solved points and 50 studies the page is ready within
  6 s, where it took 110 to 209 s, and a study selected on the project map is shown in 0.9 s, where it took 25 s.
- **Fixed**: a map, a 3D view or a molecule whose graphics memory the browser took stayed blank; it is drawn again.
- **Changed**: `nanopnp.api.case.CaseSource` is built from `(path, base, write)`, not `(text, path, base)`, and its
  `text` is written when first read.
