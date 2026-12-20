# WP8.14 hand-off, implement items 10 to 13

- **Step:** Implement. Items 1 to 13 are built and ticked; item 14 is next. No package PR is open yet: `finish.md`
  opens it after item 23.
- **Done:** `dfcad23` item 10, the layers in Molecular and the view's kept files; `4de267f` its tick; `073abb6`
  item 11, the layers in Meso; `ed2cfb5` its tick; `f60afb1` item 12, Prepare's view of its draft; `9fea25c` its
  tick; `118eaba` the checkpoint's tick (item 13); and this note.
- **Measured:** `test_gui_molecular_side.py` 23 passed in 17 s on 4 workers; `tests/tier1/gui` 348 passed in 73 s on
  4 workers; `test_gui_molecular.py` and `test_gui_meso.py` 34 passed in 136 s on 4 workers; the fast static
  Tier 1 checks 38 passed in 43 s.
- **Decided:**
  - `layers.components` takes no `cut`: `molview.scene` puts the cut under each layer's representation and narrows
    each selector to the chain Meso draws alone (the plan's Outcome under items 10 and 11). A cartoon, backbone or
    putty draws as spheres where no alpha carbon is. *Add layer* appends `Layer(draws="tool",
    style="ball_and_stick")`.
  - `molview.REPRESENTATIONS`, `Representation`, Molecular's `look.representation` and Meso's
    `_Held.representation` and `MesoLook.representation` are gone. `molview.COLOURINGS` stays the tool's three
    colourings; a layer and the `colours` file take `variation` too. `CHARGED_E = 0.5` is in `molview`.
  - Meso's annotation takes `changed` and `variation` from `meso.molecular_model(model)`; Meso's colour bar is
    the first layer's charge or variation bar (`MesoSide.bar`). Meso's *Layers* is held with *No atoms are built
    to draw yet.* where `molecular()` is None; its writes go to the molecular model's list.
  - Prepare's draft is drawn from Molecular's file read `what=source`, the raw source's text; its framing is that
    text's stamp, so a changed tilt keeps the camera. `gui/web/molecular.py:pore_atoms` keeps the last four
    `read_pore` results; `draft_placement` returns the source, the placement and the placed C-alphas' z.
  - The molecule's probe gains `representations` (Mol*'s count) and the measure `centroid`, read from the first
    layer's component, because a MolViewSpec `transform` moves the component's structure and not
    `structures[0]`.
  - `/np-gui render` was not run on the changed screens; the digest (item 23) shows them.
  - The browser host here has no Playwright 1255 shell: run browser tests with
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Open:** none.
- **Next:** the main session lands these commits; the author may compact. The next helper, on Opus 5.5 at high,
  resumes with `/np-implement wp 8.14` at item 14 (the faults and the wording, D12, the permittivity fix
  among them): it reads `screens.md` first, changes `suites/molecular.py` (`pane`, `set`, a new `shown` write,
  the strip's switch *Cut*), `web/plugins/molecular/index.ts` and `suites/physics.py:PhysicsSide._material`,
  amends VER-104 (b), and checks the item with `uv run pytest tests/tier1/gui/test_gui_molecular_side.py
  tests/tier1/gui/test_gui_physics_side.py`, then, after `uv run just web`, `NANOPNP_REQUIRE_BROWSER=1 uv run
  pytest -n auto --dist load tests/gui/suites/test_gui_physics.py tests/gui/suites/test_gui_molecular.py`.
