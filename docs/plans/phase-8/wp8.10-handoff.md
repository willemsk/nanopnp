# WP8.10 hand-off

**Step**: implement, item 9: the digest's round 1 collected (`collect.md` steps 2 to 4), the small fixes made and
the record written; two questions handed back as `ASK` for the `runs-table` and `case` notes.

**Done**

- `8494a33` fix: Study's values said in one line, a variable's unit as its symbol, a case's
  paths whole (WP8.10 item 9), with [the record](../../design/reviews/2026-12-12-study.md) and REV-8.10-2.

**Measured**

- K1 over `overview`, `whole`, `solver` and `variable` after the fixes: 0 of 8 runs failing
  (`render_workbench.py --kit <s>/item9/kit --states .claude/scripts/gui/study.states.json --only k1 --state-ids …
  --shots …`, with `NODE_PATH=$(npm root -g)` and `npm ci` in `.claude/scripts/gui/` first).
- `test_gui_study.py` 17 passed in 52 s, `test_gui_views_others.py` and `test_gui_physics.py` 28 in 33 s, with
  `NANOPNP_REQUIRE_BROWSER=1` and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
  (Playwright's own 1255 is absent here); `test_gui_study_side.py` and `test_study_runs.py` 12 in 33 s.

**Decided**

- Marks: 14 `keep`, `runs-table` `change`; five notes, one pin. `case`'s "OK" answers its question: paths whole.
  A `keep` on `convergence` and `log` keeps them as they are.
- A name cell of `views:table` takes `max(16em, 50cqi)` of its scrolling body, a container: every suite's tables.
- A field in a table's compact cell writes no "Default …" under its box; Study's Values row line says it.
- `io/variables.py:unit_symbol` writes a unit by pint's symbols with superscript powers, µ as the micro sign; a
  fractional power or an unknown unit stays as typed. The classic shell shows it too.
- No ruling or WB row yet: the next helper writes one ruling, RUL-8.10-5, for the digest's marks once the answers
  are in, with a WB row (WB-102) and WB-84's "cut with an ellipsis" amended to "past half the view".

**Open**

The two questions of the `ASK`, verbatim in its JSON: the runs' names (and the columns past the edge at 1440), and
the whole case's grouping.

**Next**

Read `.claude/skills/np-gui/collect.md` step 3 and this note. With the answers: for the runs' names, build the
chosen name in `gui/workbench/suites/study.py` (`RUN_COLUMNS`, `_runs`, the row builder near line 965) and the
queue's line, test with `tests/tier1/test_gui_study.py` (h) to (k) and `test_gui_study_side.py`, shoot `picked`,
`runs`, `runs-2560` and `runs-600`; for the grouping, build it or write REV-8.10-3 for WP8.16, as answered. Then
replace the two "see the hand-off" dispositions of `docs/design/reviews/2026-12-12-study.md`, add RUL-8.10-5 to
`specification/history/wp8.10-study-and-the-runs.md` and its WB row to `docs/design/workbench.md`, tick item 9 of
`docs/plans/phase-8/wp8.10-study-and-the-runs.md` with its Outcome, add a line to the knowledge concept *The Study
suite in the rebuilt workbench*, commit, and go on to the ship as `np-implement/wp.md` says.
