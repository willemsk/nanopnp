# WP8.18 hand-off, checkpoint of item 3

- **Step:** Implement, part 1 of the stack. Items 1 to 3 are ticked; item 4 is next.
- **Done:** `docs: REV-8.18-1, typed equations for the project's re-plan (WP8.18)`, which the author asked for during the
  build; `feat: the rule for composing a model of its terms, and single terms (WP8.18 item 1)`; `feat: a case names its
  model's terms, and a package registers one alone (WP8.18 item 2)`; and this note's commit.
- **Measured:** Tests, with one thread for each linear-algebra library: 1,886 passed and 2 failed over the Tier 1
  folders `api`, `gui`, `io`, `physics` and `pipeline` with three single files; both failures were fixed, and the 14
  files that the later edits reach then passed (383). 91 component tests passed over the seven files that read the
  recorded answers changed here. The strict documentation build passed before the last wording edits of
  `docs/guide/case-files.md` and the plan. No Tier 2 test and no browser test was run: item 4 is the first to need one.
- **Decided:** All in the plan's two *Outcome* notes under *Implementation details*. No decision of the plan changed.
- **Open:** None.
- **Next:** Item 4 of `docs/plans/phase-8/wp8.18-the-composers-tool.md`. Read its *Implementation details* and VER-128
  (`uv run .claude/scripts/clause.py VER-128`), then write `tests/tier2/physics/test_composed_models.py` from
  `tests/tier2/physics/test_wall_surface_charge.py:_pore_case`. Four facts help:
  - Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` in every call that runs tests. Without them two
    tests of `tests/tier1/physics/test_model_interface.py` fail at rounding, which is no fault of the code.
  - A list for `pnp-ns` names *No corrections* where `epnp-ns` has *Corrections*, so build each list from
    `declaration(name).terms`, never by hand.
  - `tests/tier1/pipeline/test_case_terms.py` has `_text`, `_shown` and `_without`, which write such a case, and its last
    two tests read the deviation and the extension from a manifest.
  - To record one folder of answers in seconds, run `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -q
    tests/tier1/gui/test_gui_answers.py --record-answers <folder> -k <folder>`; it needs `uv run just web` once.
