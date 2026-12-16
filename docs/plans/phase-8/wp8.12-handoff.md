# WP8.12 hand-off

- **Step:** implement. Items 20 to 23 are built and ticked, and the checkpoint (item 24) is ticked; items 25 and 26
  are open. PR 876 stays open; its CI reflects the head before these commits.
- **Done:** `7c8b090` fix: an exported or moved project's sweep reads its own runs (item 20); `1a1a4c5` fix: the id
  shown is reserved for the shown run (item 21); `3b288ca` feat: each write of the results tree names its undo step
  (item 22); `9458838` feat: the true minus, raised powers of ten and raised ion charges (item 23); each with its tick
  commit; this commit, the checkpoint's tick.
- **Measured:** the non-`ci` Tier 1 suite on 4 workers, 2,238 passed in 178.6 s. Under `NANOPNP_REQUIRE_BROWSER=1`,
  with `--dist load` on 4 workers after item 23: `test_gui_screens.py` 153 passed in 171.7 s; `test_gui_frame.py` 76
  passed in 84.7 s; `test_gui_molecular.py`, `test_gui_physics.py` and `test_gui_views_others.py` 72 passed in 147.7 s;
  `test_gui_study.py`, `test_gui_plugins.py` and `test_gui_views_linked.py` 28 passed in 78.8 s;
  `test_gui_continuum.py` 12 passed in 34.1 s; `test_gui_views_map.py`, `test_gui_analysis.py`, `test_gui_meso.py`,
  `test_gui_analysis_side.py` and `test_gui_scenes.py` all passed, three tests of the meso file after the fix below.
- **Decided:** these choices were settled during the build, beyond the plan's text:
  - A quantity's step names it with `recorded_name`, the catalogue's label else the key's words (`Quantity
    conductance moved up`), because `quantity_name` gives a record key back raw. The plan's item 22 detail says so.
    *Quantities*' "already at that end" refusal reads the same name.
  - A probe's or a cut's label set is `<Probe|Cut> <id> changed`, since D21's table names only moves.
  - Any entry `shown` that is no run is renamed, whatever its kind, and the log names its kind.
  - `ion_label` raises one digit at most and the trailing signs, so `SO42-` reads `SO4²⁻`. A name with no trailing
    sign is unchanged.
  - The number style puts thin spaces (U+2009) around ×, as `science` did. A mantissa of one is the power alone
    (`10⁹`), and the powers style keeps `× 10⁰`.
  - Only a number box sends U+2212 as U+002D. A text box sends what was typed.
  - The browser tests that read a number box as a number (`test_gui_meso.py:_agree`, `test_gui_continuum.py`,
    `test_gui_molecular.py`) now read U+2212 as a minus. Three meso tests failed on it before.
  - `/np-gui render` was not run, because a helper has no skill runner. Each changed screen's browser file passed with
    no page error.
- **Open:** none.
- **Next:** the main session lands these commits. The next helper builds item 25 of
  `docs/plans/phase-8/wp8.12-the-tree-of-results.md`, which covers `changelog.d/wp8.12.md`, `docs/guide/workbench.md`,
  REV-8.12-4's point 2 fixed in part (`docs/project/review/REV-8.12-4.md`), Appendix A
  (`specification/a-traceability-matrix.md`) and the history record's *Clause changed* cells for RUL-8.12-12 to
  RUL-8.12-15. REV-8.12-3, REV-8.12-5 and REV-8.12-6 are already `fixed`. It then hands back `REVIEW` for item 26
  (`np-reviewer` at medium over `fd0b1aa..f4108ae`, report `docs/code_reviews/wp8.12-4.md`).
