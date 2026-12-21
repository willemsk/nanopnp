# WP8.31 hand-off, items 1 to 8 built

- **Step:** Implement, at the second checkpoint: items 1 to 8 are ticked, items 9 and 10 remain. No pull request is
  open for the package yet; item 10's finish writes `np-pr-title` and `np-pr.md` for the main session to open.
- **Done:** `66634cf6` test: the residuals are read where the currents do not cancel; `d71021c9` feat: out-of-date
  runs and an edit's impact (item 5); `755fa4ad` feat: a fork sends its values back to its source (item 6);
  `b77dd5ec` feat: the three sources of models, the shipped ones and an offered update (item 7); this commit, the
  checkpoint's tick.
- **Measured:** 305 passed and 1 skipped, `tests/tier1/api`, `architecture`, `cli`, `test_error_base.py` and
  `test_gui_history.py`, 119 s on 4 workers; 50 passed, `test_gui_molecular.py`, `test_gui_analysis.py` and
  `test_gui_frame_undo.py` with their browser required, 158 s; `uv run just docs` builds, 31 s; 2.7 s, the setup of
  `test_project_stale.py`'s eight runs.
- **Decided:** The plan's Outcomes under items 5 and 7 hold what the build settled. Beside them:
  - `impact` leaves out a run already stale before the edit (D3), and reads the runs of every study, also one that has
    since named another model.
  - `ProjectLibrary.save` refuses a taken name with "Your library already holds a … model named …"; `take` and `save`
    refuse a project that is itself the user's library. A refused first save leaves no library folder.
  - A taken fork's source is copied with it, and each of the two records its own origin.
  - `ProjectLibrary`, `ModelUsers`, `BuiltOn`, `Impact`, `SentBack`, `Staleness`, `LibraryModel`, `Update` and `Origin`
    are public names of `nanopnp`; `changelog.d/wp8.31.md` is to list them.
  - `scripts.notebook` lost its `studies` argument: `ProjectRuns._listed_by` finds a run's study.
  - Two tests that passed without testing their claim, or by luck, are corrected: VER-119 (j)'s switched-on block named
    7.0 as the pH's default, which is 7.5; VER-114 (f)'s residuals compared rounding noise and failed in 3 of 6 runs
    with unpinned threads. The PR's body names both, and the moves of `_study`'s walk and of `Project.create`'s and
    `open`'s folder work into `runs.py` and `folder.py`.
  - A browser test here needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`, the host's wrapper.
- **Open:** The package's PR body names RUL-8.31-4 among its specification changes, because `main` does not hold it
  yet.
- **Next:** Item 9 of `docs/plans/phase-8/wp8.31-the-library-of-models.md`: write `src/nanopnp/cli/models.py` from its
  *Item 9, the commands* table, on the pattern of `src/nanopnp/cli/workbench.py:_register_project`, and register it in
  `src/nanopnp/cli/parser.py`; read `.claude/skills/np-implement/screens.md` first for its messages. Then item 10, whose
  guide section says that the starter pore is a toy geometry and that a study over `pnp-nacl` sets
  `numerics.continuation: none`.
