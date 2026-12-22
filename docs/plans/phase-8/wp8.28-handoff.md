# WP8.28 hand-off

- **Step:** implement, in part 2 of 2 (D1), at the checkpoint of item 15. Items 1 to 15 are built and ticked. Part 1's
  pull request is 1016, a draft; part 2 has none yet.
- **Done:** `64c8ec83` item 12, `328eaa87` item 13, `f8a15326` item 14, and this note with item 15's tick.
- **Measured:**
  - On the state `solved`, `Project.studies.preflight` takes 22 ms, and the map of one study 105 ms at its first read
    after a value changed and 70 to 85 ms after that, with the Tier 1 tests running beside it on 4 cores.
  - `kit.cjs` K1, K2 and `cut` pass, light and dark, on `setup`, on the new state `before-run`, which sets a bias and
    focuses its link, and on `project-map`, new too. K3, K4 and K11 are not measured; item 16 does.
  - All of `test_gui_study.py`, `test_gui_tree.py`, `test_gui_library.py`, `test_gui_frame_robust.py`,
    `test_gui_plugins.py`, `test_gui_study_side.py` and the static Tier 1 files pass.
- **Decided:**
  - The outputs' field is labelled "Outputs of a run", as its section already says "Outputs". In two columns its boxes
    stand under the label, across the form.
  - `Preflight.timed` is None where nothing is left to build. `Preflight` holds no time for a run of part of the
    stages.
  - `MapScene` gains `unrun_held` besides the plan's `before` and `unrun`: why *Run all not run* starts none, so that
    the page works nothing out. A study stopped before its first run ended counts as not run.
  - *Before the run* names a stage by `STAGE_WORDS`, and a correction that is off by "off". A refusal leaves the
    verdict alone, whether the study's check or `preflight` raises it.
  - A study that asks for `mesh_error` passes the study's check and is refused by `preflight`: the test of a late
    refusal uses it in place of a replaced `preflight`.
  - A project that was copied builds its case, quantities and report again, since their keys hold the folder. So the
    browser tests compare with `preflight` and expect no "nothing to build".
  - `Opened.cleaned` also counts a store trimmed to its cap as a project opens.
- **Open:** none. For the digest (item 17), besides the two things part 1 left (the five tabs beside *Convergence* are
  cut at 1440 px, and the second run's column of *Differences* needs "More columns"): at 1440 by 900 *Before the run*
  starts at the view's lower edge, so it is seen only by scrolling, while the area right of the column is empty; and
  the pane is too narrow there for two columns of *Outputs*, which show at 2560 px.
- **Next:** land this on `claude/relaxed-ramanujan-8s7hcb-part2`. The next helper builds item 16: first
  `uv sync --all-extras --frozen`, `uv run just web` and `npm ci` in `.claude/scripts/gui`, then the marks with
  `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states .claude/scripts/gui/study.states.json`,
  a few `--state-ids` or one `--only` mark at a time in the background, each start taking about 90 s, with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium` set. The script has no `--help`: it takes the word as its output folder.
  Model the two audit files on `docs/design/audit/wp8.27.json` and `wp8.27-criteria.md`. Item 17 follows. The commit
  hook reads the tree before the command runs, so fix a lint finding in one call and commit in the next.
