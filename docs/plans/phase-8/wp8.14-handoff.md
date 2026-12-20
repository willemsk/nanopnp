# WP8.14 hand-off, implement items 8 and 9

- **Step:** Implement. Items 1 to 9 are built and ticked; item 10 is next. No package PR is open yet: `finish.md`
  opens it after item 23.
- **Done:** `80fd5e7` item 8, a new molecular model, its first structure and the files; `ac17229` its tick;
  `84b31fb` item 9, `pore-frames`, `EMPTY_PROJECT` and VER-116 (q); `afd7209` its tick; and this note.
- **Measured:** `test_gui_molecular_side.py` 15 passed in 11 s; with `test_gui_history.py` 65 in 14 s on 4 workers;
  `test_gui_molecular.py`, `test_gui_meso.py` and `test_gui_frame_robust.py` 44 passed in 125 s on 4 workers; the
  pore fixture of residues 100 to 130 builds in 18 s with `pore-frames`; its `residue_rmsf_nm` is 0.0085 to
  0.036 nm; `protein_chains` of `2wcd.cif.gz` 1.5 s, 24 chains.
- **Decided:**
  - An empty model is one whose file loads and names neither a structure nor a PQR file
    (`suites/molecular.py:_empty_model`, `_Form.empty`). Its build is held and refused with `NO_STRUCTURE` too; the
    note `pqr` and `PQR_BUILT` now show only for a PQR model; `look.find`, `look.representation` and `look.clip`
    are held with `NO_STRUCTURE` on an empty model.
  - The first file's point group is read before the copy (`_first_group`), so a file with no protein chain, or a
    `.gz` of no structure suffix (`_named`), leaves nothing in `inputs/`.
  - `gui/web/molecular.py` writes `STRUCTURE_SUFFIXES` and `TRAJECTORY_SUFFIXES` out, because `structure.read`
    imports MDAnalysis, an extra; `test_ver116_h_the_suffixes_written_out_are_the_readers` holds them equal.
  - The drop's scene field is `MoleculeScene.drop` (`scenes.MoleculeDrop`, `scenes.d.ts`); the view's probe gains
    `drop` and `drops`. Meso's empty molecule takes no drop and keeps the old sentence as `EMPTY_ELSEWHERE`.
  - `pore-frames` displaces each chain whole: a draw for each atom or residue made PDB2PQR rebuild or turn side
    chains, which the protonation refuses (the plan's item 9 Outcome).
  - `render_workbench.py` keys the built pore by `pore.py`'s digest and serves `{"project": "empty"}` by
    `.claude/scripts/gui/empty.py`. `molecular.states.json` gains `new-model` and `ensemble-frames`; neither is
    rendered yet. Each later item adds the state of its own screen to `molecular.states.json` or
    `meso.states.json` as it builds it (layers, a typed tilt, *Frames' RMSD*, Charge edit, *Net charge against
    pH*, the fetch, the dielectric), because a state's steps name field ids that do not exist before.
  - The browser host here has no Playwright 1255 shell: run browser tests with
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  - `/np-gui render` was not run on the changed screens; the digest (item 23) shows them.
- **Open:** none.
- **Next:** the main session lands these commits. The next helper, on Opus 5.5 at high, starts item 10 (the layers
  in Molecular and the view's kept files): it creates `src/nanopnp/gui/web/layers.py` (`components`, `named`,
  `section`), changes `molview.scene` to take `components` and `annotation` to take `variation`, replaces View's
  *Representation* in `suites/molecular.py:_Form._view` by the *Layers* section written through
  `project.models.set_layers`, and makes `web/plugins/views/molecule/view.ts` keep a map of address to blob. It
  reads `screens.md` first, and checks the item with `uv run pytest tests/tier1/gui/test_gui_molecular_side.py`,
  then, after `uv run just web`, `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load
  tests/gui/suites/test_gui_molecular.py`.
