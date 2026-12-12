# WP8.10 hand-off

**Step**: implement, item 7: K4 walked by np-reviewer and recorded; its one fail, 2.4.6 (REV-8.10-1), put to the
author as `ASK`. Item 7 stays unticked until K4 is met or ruled.

**Done**

- `2f0f0f3` to `4c8ddea`: the walk's seven fixes (1.3.1, 1.4.10, 3.3.1, 3.3.1 and 3.3.3, 3.3.1, 1.4.4, 3.3.3), each
  its own commit; `9f4b8ce` docs: WP8.10's criteria walked (`docs/design/audit/wp8.10-criteria.md`,
  `docs/project/review/REV-8.10-1.md`)
- `699aff9` docs: WP8.10's K4 recorded, 2.4.6 put to the author: `K4` in `docs/design/audit/wp8.10.json`'s `marks`,
  `met: false`, `failing: ["2.4.6"]`, its `ruling` pending; the seven faults appended to `faults_fixed`

**Measured**

- The walk: 55 criteria, 39 pass, 1 fail, 15 not applicable; A 23/0/8, AA 16/1/7.
- After the fixes, the reviewer's runs with the browser required: `test_gui_study.py`, `test_gui_study_side.py`,
  `test_gui_frame.py`, `test_gui_views_others.py`, `test_gui_physics_side.py`, `test_study_runs.py` 92 passed;
  `test_project.py` and `test_gui_frame.py` 51 passed. Here, for the shared `Form.tsx` and `served.py` fixes:
  `test_gui_physics.py`, `test_gui_continuum.py`, `test_gui_molecular.py` 37 passed in 105 s (`-n 4 --dist load`).
- K1 to K3 and K11 were not measured again after the fixes; the walk says so.

**Decided**

Nothing new: the fail is the author's.

**Open**

The question put to the author (REV-8.10-1): how *More values* and *Values* label the eleven paths whose field's
label leans on another form's section ("Protein", "Wall", "Axis", "Model", …). Options: fix here with a map of
labels that name their section, amending D4 and VER-108 (c) (recommended); every label of the list followed by its
section; or leave it to WP8.16 with K4 unmet.

Seen by the walk, not counted as fails, for item 9 or WP8.16: the Rungs table announces its row count at every
rung while a run is followed (19 polite announcements in a 7 s run; WP8.05's shared table); the shared views log
"the view failed to open: there is no open view" as a console error when a tool's views close during a read.

**Next**

With the author's answer:

1. Add it as RUL-8.10-4 to `specification/history/wp8.10-study-and-the-runs.md` and its `.holds.yaml`, in
   RUL-8.09-4's form (`specification/history/wp8.09-meso.md`): the question asked, the options, the answer quoted.
2. Where the answer is a fix: in `src/nanopnp/gui/workbench/suites/study.py`, a map of the eleven paths
   REV-8.10-1 lists to labels naming their section, read by `_more_offered` (about line 879) and `_values` (about
   line 1174); amend D4 in `docs/plans/phase-8/wp8.10-study-and-the-runs.md` and VER-108 (c)
   (`specification/07-verification/02-tier-1.md`) in the same commit; update the `label_of` check in
   `tests/tier1/test_gui_study.py`; check the strings by `.claude/skills/np-implement/screens.md`; run
   `uv run just web`, then with `PATH=/opt/node22/bin:$PATH NANOPNP_REQUIRE_BROWSER=1
   NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_CHROMIUM_ARGS="--enable-unsafe-swiftshader
   --use-gl=angle --use-angle=swiftshader"`, `uv run pytest -n 4 --dist load tests/tier1/test_gui_study.py
   tests/tier1/test_gui_study_side.py`; set REV-8.10-1's `status: fixed`; commit; hand back `REVIEW`
   (`agent: np-reviewer`, `effort: medium`) to walk 2.4.6 again, as WP8.09's item 10b was walked again.
   With the row a pass, set `K4` `met: true` and its `ruling`.
3. Where the answer defers: REV-8.10-1 keeps `status: open` with the ruling; `K4` takes the ruling, `met: false`.
4. Then add item 7's Outcome to the plan, tick it in its own commit, and go on at item 8.
