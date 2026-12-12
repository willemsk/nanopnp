# WP8.10 hand-off

**Step**: implement, item 7: the author's answer to 2.4.6 (REV-8.10-1) built and recorded; `REVIEW` handed back
for np-reviewer to walk 2.4.6 again. Item 7 stays unticked until that walk reads it pass.

**Done**

- `88adb69` fix: Study labels eleven settings shown alone by what they are (WP8.10 item 7):
  `suites/study.py`'s `SAID_ALONE` and `study_label`, read by `_more_offered` and `_values`; RUL-8.10-4 in
  `specification/history/wp8.10-study-and-the-runs.md` and its `.holds.yaml`; WB-101 and the Study setup row in
  `docs/design/workbench.md`; VER-108 (c) and D4 amended; REV-8.10-1 `status: fixed`; `K4`'s `ruling` set in
  `docs/design/audit/wp8.10.json`, `met: false` until the walk; the side test
  `test_study_side_a_mesh_size_set_alone_is_named_by_its_part_in_more_values_and_its_row`.

**Measured**

- `test_gui_study.py` and `test_gui_study_side.py` with the browser required, after `uv run just web`: 26 passed in
  69 s (`-n 4 --dist load`).

**Decided**

- The author's answer, recorded as RUL-8.10-4: "Fix here, name the section (Recommended)": "Only these eleven
  settings get a label that says what they are, such as 'Mesh size at the protein' or 'Symmetry axis'. The other 78
  keep their short labels, in the list and in the rows alike."
- The eleven labels: Symmetry axis; Global mesh size; Mesh size at the protein, in the electrolyte, at the outer
  boundary, on the axis in the pore, at the wall; Mesh boundary layer; Equations solved (`physics.model`); Wall
  distance measured from; Cap on the wall distance.
- No `/np-gui render`: no rendered state draws one of the eleven, which stand only in the closed *More values* list
  and in a row once chosen; the reviewer's walk reads them in Chromium.

**Open**

None.

**Next**

1. With the reviewer's walk of 2.4.6 a pass: in `docs/design/audit/wp8.10.json` set `K4` `met: true`, `pass` 40,
   `fail` 0, `failing` [], `level_AA` 17/0/7, and add the walk again to its `about`, as `wp8.09.json` does for item
   10b; amend `docs/design/audit/wp8.10-criteria.md`'s 2.4.6 row; commit as `docs: WP8.10's K4 met (WP8.10 item 7)`.
   With a fault found, fix it first (the reviewer may have).
2. Add item 7's Outcome to `docs/plans/phase-8/wp8.10-study-and-the-runs.md`, tick item 7 in its own commit, and go
   on at item 8.
