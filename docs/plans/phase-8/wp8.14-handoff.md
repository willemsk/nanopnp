# WP8.14 hand-off, implement items 15 and 16

- **Step:** Implement. Items 1 to 16 are built and ticked; item 17 is next. No package PR is open yet: `finish.md`
  opens it after item 23.
- **Done:** `d73564b` item 15, Ensemble's slider and *Frames' RMSD*; `0776629` its tick; `7f85f45` item 16, Charge
  edit's search and the net charge's change; `9c53a53` its tick; and this note.
- **Measured:** `test_gui_molecular_side.py` 29 passed in 20 s on 4 workers; `tests/tier1/gui` 363 passed in 57 s on
  4 workers; `test_gui_molecular.py` 18 passed in 85 s on 4 workers; the fast static Tier 1 checks 38 passed in 31 s.
  The stage's recorded RMSD and the aligned frames' C-alphas against frame 1 agree within 1e-5 nm on `pore-frames`.
- **Decided:**
  - The plan's Outcome under *Items 15 to 17* records the number box held for one frame, the time shown only where
    the model names a trajectory, and each edit counted after the ones listed before it (`molview.net_changes`).
  - *Frames' RMSD* is the read `molecular/rmsd`; its points pick through the write `molecular/frame`, `{root, model,
    key}`, which answers `{said: "Frame shown: <n>."}`.
  - `FormField.search` is drawn by `Form.tsx:SearchControl` (React Aria `ComboBox`, `menuTrigger="input"`).
    Browser tests type into it with `gui_molecular.find(page, selector, typed, key)`, and the kit's `residue` steps
    focus the box's `input`, type, then press ArrowDown and Enter. Context7 was unreachable, so the ComboBox props
    were read from the installed `react-aria-components` 1.23.0 type files.
  - `/np-gui render` was not run on the changed screens; the digest (item 23) shows them.
  - The browser host has no Playwright 1255 shell: run browser tests with
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Open:** none.
- **Next:** the main session lands these commits. The next helper, on Opus 5.5 at high, resumes with
  `/np-implement wp 8.14` at item 17 (Protonation's frames and *Net charge against pH*, D10). It reads `screens.md`
  first, then the plan's *Items 15 to 17* details. It changes `suites/molecular.py` (`groups` through
  `ProtonationView.build(table, summary).frame(look["frame"])` with each group's lowest and highest pKa, a read
  `titration` drawing `averaged_net_charge` and `titrated_groups`, *Built*'s chains' differences and record lines,
  and the link *Edit in Charge edit*), then adds `{kind: "views:plot", read: "titration", title: "Net charge against
  pH", beside: "down"}` to Protonation in `web/plugins/molecular/index.ts` and amends the design document's
  Protonation row. It checks the item with `uv run pytest tests/tier1/gui/test_gui_molecular_side.py`, then runs
  `uv run just web` and `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load
  tests/gui/suites/test_gui_molecular.py`. That file also holds VER-116 (s)'s test of the curve's marker and the
  link.
