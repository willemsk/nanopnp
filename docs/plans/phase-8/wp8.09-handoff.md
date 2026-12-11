# WP8.09 hand-off

**Step**: implement, item 10b built and committed, unticked; its walk by `np-reviewer` handed back as `WORKER`.

**Done**

- `087b431` fix: Meso's three WCAG 2.2 fails fixed, as the author chose (WP8.09 item 10b): RUL-8.09-4 recorded
  (`specification/history/wp8.09-meso.md` and its `.holds.yaml`), WB-96 and WB-93's narrow case, VER-102 (o),
  VER-103 (p), VER-107 (h) and (j), REV-8.09-2 and REV-8.09-3 `fixed`, K4's `ruling` in `wp8.09.json`, item 10b and
  its Outcome in the plan.

**Measured**

- Browser required: `test_gui_frame.py` with `test_gui_plugins.py` 38 pass in 99 s; `test_gui_views_map.py` 16 pass
  in 52 s in each of four runs (`test_ver103_e` failed once in three runs before, the walk's known flake);
  `test_gui_meso.py` (a), (h), (j) 4 pass in 46 s. The whole of `test_gui_meso.py` was not run (over 4 minutes).
- VER-102 (o) and VER-103 (p) fail on the base: the long end passed the column by 7 px, the row's by 61 px.

**Decided**

- The author's answer to the ASK: "Fix all three here (Recommended)", RUL-8.09-4.
- The narrow rule is the frame's, not Meso's: a tool's `beside` views open as tabs where the view area is under
  640 CSS px (`commands.ts:BESIDE_MIN_PX`, `workspace.width()`), Molecular's *Titratable groups* as Meso's; it acts
  when the views open, not on a later resize.
- The pane's status says the notes a form read again adds or changes, keyed by section and note id, joined; the
  first draw of a tool and item says nothing. A sentence's `$` signs are dropped.
- The bar's sign is held to its number by U+202F, the number breaks only as a last resort, the unit never; under
  a narrow map the high end stands under the low where both do not fit.
- `test_ver102_n_a_tools_shown_write_hears_its_row_selected` failed alone at the base (it needed Study's suite
  shown by an earlier test); it now shows the suite first.

**Open**

None put to the author.

**Next**

When the walk's reply is in the prompt: read its verdicts. If 1.4.10, 1.4.12 and 4.1.3 read pass and K4 is
`met: true` in `docs/design/audit/wp8.09.json`, tick item 10b in `docs/plans/phase-8/wp8.09-meso.md` in its own
commit (`docs: WP8.09 item 10b ticked`), hand back with `land: yes`, then go on at item 11
(`.claude/skills/np-implement/finish.md`, *Keeping the record straight*, then `/np-gui publish`). Where a row still
fails, fix it as item 10b's code and walk that row again.
