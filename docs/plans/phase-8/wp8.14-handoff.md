# WP8.14 hand-off, implement to the first checkpoint

- **Step:** Implement. Items 1 to 6 are built and ticked, and item 7, the first compaction checkpoint, is ticked.
  The branch restarted from `origin/main`; its first land takes `--lease 92cc315249594d71c8c40e24ec17ba0233cbf877`.
  No package PR is open yet: `finish.md` opens it after item 23.
- **Done:** `bb48ac4` item 1, `read_pore` and `placement` under `orient_pore`; `8d41aaa` item 2,
  `AlignedEnsemble.residue_rmsf_nm`; `b7dc6e7` item 3, `charge/titration.py` (`averaged_net_charge`,
  `titrated_groups`) and `charge/edits.py:net_charge_change`; `ce08448` item 4, `structure/fetch.py`,
  `ProjectInputs.fetch`, `nanopnp project fetch`, `structure_server()` in `nanopnp --env`; `b55e803` item 5,
  `ProjectModels.set_values`; `29dbee3` item 6, `io/project.py:Layer`, `ProjectFile.layers`,
  `ProjectModels.layers` and `set_layers`; `7902bbc` the fetch's messages fixed for VER-88; each item's tick
  commit; `c1db6f4` item 7's tick; and this note.
- **Measured:** `test_structure_axis.py` 93 passed in 30 s; the item-3 tests 46 passed in 11 s; `test_models.py`
  17 in 46 s; `test_project.py` with `test_gui_history.py` 66 in 38 s on 4 workers; the static Tier 1 checks
  38 in 41 s; `tests/tier1/architecture` and `tests/tier1/structure` 219 in 52 s on 4 workers.
- **Decided:**
  - VER-116 (a)'s tolerance is amended with its derivation in item 1's commit: 5 × 10⁻⁴ Å, the print's half unit,
    plus two float32 spacings of the largest coordinate. A value on the half unit is rounded once more by the
    float32 the coordinate is stored in as written and as read, and was measured 5.0154 × 10⁻⁴ Å off on the ring.
    The plan's Verification row follows.
  - `placement` returns `Placement` (`rotation`, `shift_a`, the record's fields, and `record(source)` giving the
    `PreparationRecord`). `PoreAtoms` holds read-only float64 arrays (`positions_a`, `calpha_a`, `calpha_resids`,
    `heavy_a`), `chains`, `chain_key`, `source` and the MDAnalysis `group`. `orient_pore` puts the group's
    positions back after writing, so a cached `read_pore` (item 12) stays as read.
  - `estimate` now calls `placement` and writes no temporary file.
  - The fetch says an unreachable server as *The databank did not answer: <reason>. Check the connection, or
    add the file by hand.*, and an HTTP status other than 404 as *The databank refused the download: …*,
    because VER-88 refuses *could*. The plan's item 4 is corrected.
  - `FetchError` exits 3, as `ProjectError` does.
  - The stand-in databank is `tests/tier1/structure/test_structure_fetch.py:databank(monkeypatch)`, a context
    manager that also sets `no_proxy` for the loopback. `test_cli.py` reuses it, and item 18's tests can too.
  - `ProjectModels.set_value` is now `set_values` of one path; the refusals are unchanged.
  - `set_layers` refuses a list outside 1 to 8 with `InvalidValueError`; `Layer` is frozen.
  - VER-116 (g)'s undo is in `test_gui_history.py`'s `MOLECULAR` edits, *layers set* and *layers reset*,
    written through `project.models.set_layers` until item 10 adds the side's write.
- **Open:** none.
- **Next:** the main session lands these commits with `--lease 92cc315249594d71c8c40e24ec17ba0233cbf877`. The
  next helper, on Opus 5.5 at high, starts item 8 (a new molecular model, its first structure and the files) in
  `src/nanopnp/gui/workbench/suites/__init__.py` (`OWN`'s molecular kind takes `add="app:new-model"`), then
  `suites/molecular.py` (`_Form.held`, `_unlinked`, `_source`, `_take`, `_write`) and `gui/web/molecular.py`
  (`STRUCTURE_SUFFIXES`, `structure_text`). It reads `screens.md` first, and checks the item with
  `uv run pytest tests/tier1/gui/test_gui_molecular_side.py`, then, after `uv run just web`,
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load tests/gui/suites/test_gui_molecular.py`.
