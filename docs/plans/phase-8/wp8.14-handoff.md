# WP8.14 hand-off, implement item 14

- **Step:** Implement. Items 1 to 14 are built and ticked; item 15 is next. No package PR is open yet: `finish.md`
  opens it after item 23.
- **Done:** `a648518` item 14, the faults and the wording; `0a4f863` its tick; and this note.
- **Measured:** `test_gui_molecular_side.py` and `test_gui_physics_side.py` 33 passed in 22 s on 4 workers;
  `tests/tier1/gui` 360 passed in 62 s on 4 workers; `test_gui_physics.py` and `test_gui_molecular.py` 28 passed in
  89 s on 4 workers; the fast static Tier 1 checks 38 passed in 25 s.
- **Decided:**
  - Molecular's `shown` and Meso's take `entry` and ignore it: `served.ts` sends it where a queue's line showed the
    tool, and the dispatcher refused a write that could not take it. `PQR_GROUPS` becomes *No titratable groups.*,
    so a PQR model says its reason only in its note. Item 14's Outcome in the plan records both.
  - Molecular's `switch(context, root, model, id, on)` takes `cut` alone. `look.clip` is no longer a value of
    `set`. The scene always carries the switch, *Orientation*'s too.
  - VER-104 (b) calls `gui_server.quiet(page)` before typing `-2`. Typed sooner, while the reads the `4` set off
    were in flight, the refusal vanished in seven runs of eight. REV-8.14-2 holds it; the row kept its `useId`, so
    `FieldRow`'s or `TypedControl`'s effect reset it.
  - `/np-gui render` was not run on the changed screens; the digest (item 23) shows them.
  - The browser host has no Playwright 1255 shell: run browser tests with
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Open:** none.
- **Next:** the main session lands these commits. The next helper, on Opus 5.5 at high, resumes with
  `/np-implement wp 8.14` at item 15 (Ensemble's slider and *Frames' RMSD*, D8). It reads `screens.md` first, then
  the plan's *Items 15 to 17* details. It changes `suites/molecular.py` (`_Form._ensemble`'s slider, a read `rmsd`, a
  write `frame`) and adds Ensemble's plot view to `web/plugins/molecular/index.ts`. It checks the item with
  `uv run pytest tests/tier1/gui/test_gui_molecular_side.py`, then runs `uv run just web` and
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load tests/gui/suites/test_gui_molecular.py`.
